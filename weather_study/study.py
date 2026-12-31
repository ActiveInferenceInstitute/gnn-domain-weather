"""Reproducible exploratory pilot for Study 15 (adaptive weather observation)."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import statistics
import tempfile
from collections import defaultdict
from pathlib import Path
from typing import Any

from .core import (
    BUDGET,
    CELLS,
    DAYS_PER_YEAR,
    DEV_YEAR,
    EVAL_YEARS,
    GRID,
    LENGTH_SCALE,
    NUGGET_FRACTION,
    POLICIES,
    SEED_BASE,
    VOLATILITY_WINDOW,
    YEARS,
    forecast_with_observation,
    generate_year,
    persistence_score,
    select_cells,
)

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE_DIR = ROOT / "evidence"


def json_bytes(value: Any) -> bytes:
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(json_bytes(value))


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def collect_protocol() -> dict[str, Any]:
    return {
        "schema": "weather-observation-pilot-protocol/v1",
        "study": "GNN Research Study 15: Weather and adaptive observation",
        "date": "2026-12-22",
        "release_boundary": "Local exploratory synthetic field overlay only. No remote writes, publication, merge or deposit. No physical station deployment or WeatherBench claim.",
        "synthetic_field": {
            "grid": f"{GRID}x{GRID}",
            "cells": CELLS,
            "years": list(YEARS),
            "development_year": DEV_YEAR,
            "held_out_years": list(EVAL_YEARS),
            "days_per_year": DAYS_PER_YEAR,
            "seed_base": SEED_BASE,
            "evolution": "0.58*current + 0.27*upwind + 0.15*climatology + seeded Gaussian noise; storm-day noise multiplier on deterministic day pattern",
            "note": "Synthetic reanalysis-like fields; WeatherBench 2 files were not downloaded.",
        },
        "forecast_model": {
            "prior_mean": "persistence of previous-day field",
            "prior_covariance": "diagonal volatility scale times Gaussian kernel exp(-dist^2/(2*ell^2))",
            "length_scale_cells": LENGTH_SCALE,
            "nugget_fraction": NUGGET_FRACTION,
            "volatility": "max(0.2, 0.25 + mean absolute field change over prior %d days)" % VOLATILITY_WINDOW,
            "observation_update": "exact multivariate Gaussian conditioning on selected cells with zero observation noise plus nugget; predictive log score per cell averaged over grid",
            "rare_regime": "top decile of daily mean absolute field change from previous day, computed per year",
        },
        "observation_policies": {
            "budget_cells_per_day": BUDGET,
            "uniform": "uniform random distinct cells (seeded by year/day)",
            "max_variance": "top cells by forecast error scale squared",
            "ensemble_sensitivity": "top cells by integrated covariance row sum over all grid cells",
            "persistence": "no observations; previous-day field baseline",
        },
        "limitations": [
            "Synthetic spatial field generator, not WeatherBench 2 reanalysis or real stations.",
            "Gaussian stationary kernel and known volatility proxy; not a calibrated weather forecast model.",
            "Three synthetic years with dev year excluded from evaluation; rare regime is a synthetic high-change decile.",
            "No sensor placement or physical deployment claim.",
        ],
    }


def run_all() -> list[dict[str, Any]]:
    rows = []
    for year in YEARS:
        weather = generate_year(year)
        for day in range(DAYS_PER_YEAR):
            baseline = weather.baseline_fields[day]
            truth = weather.truth_fields[day]
            scales = list(weather.volatility[day])
            pers_log, pers_mse = persistence_score(baseline, truth, scales)
            rows.append(
                {
                    "year": year,
                    "day": day,
                    "policy": "persistence",
                    "observed_cells": [],
                    "log_score": round(pers_log, 9),
                    "mse": round(pers_mse, 9),
                    "max_posterior_variance": None,
                    "rare": int(weather.rare[day]),
                    "budget": 0,
                }
            )
            for policy in POLICIES:
                observed = select_cells(policy, day, year, scales)
                log_score, mse, max_var = forecast_with_observation(
                    baseline, truth, scales, observed
                )
                rows.append(
                    {
                        "year": year,
                        "day": day,
                        "policy": policy,
                        "observed_cells": observed,
                        "log_score": round(log_score, 9),
                        "mse": round(mse, 9),
                        "max_posterior_variance": round(max_var, 9),
                        "rare": int(weather.rare[day]),
                        "budget": len(observed),
                    }
                )
    return rows


def summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    policies = {}
    lookup = defaultdict(dict)
    for row in rows:
        lookup[row["policy"]][(row["year"], row["day"])] = row
    for policy in (*POLICIES, "persistence"):
        selected_eval = [row for row in rows if row["policy"] == policy and row["year"] in EVAL_YEARS]
        selected_dev = [row for row in rows if row["policy"] == policy and row["year"] == DEV_YEAR]
        rare_eval = [row for row in selected_eval if row["rare"] == 1]
        policies[policy] = {
            "mean_eval_log_score": round(statistics.fmean(row["log_score"] for row in selected_eval), 9),
            "mean_eval_mse": round(statistics.fmean(row["mse"] for row in selected_eval), 9),
            "mean_eval_rare_log_score": round(statistics.fmean(row["log_score"] for row in rare_eval), 9)
            if rare_eval
            else None,
            "mean_eval_rare_mse": round(statistics.fmean(row["mse"] for row in rare_eval), 9)
            if rare_eval
            else None,
            "mean_dev_log_score": round(statistics.fmean(row["log_score"] for row in selected_dev), 9),
            "mean_dev_mse": round(statistics.fmean(row["mse"] for row in selected_dev), 9),
            "by_year": {
                str(year): {
                    "mean_log_score": round(
                        statistics.fmean(
                            row["log_score"]
                            for row in rows
                            if row["policy"] == policy and row["year"] == year
                        ),
                        9,
                    ),
                    "mean_mse": round(
                        statistics.fmean(
                            row["mse"]
                            for row in rows
                            if row["policy"] == policy and row["year"] == year
                        ),
                        9,
                    ),
                }
                for year in YEARS
            },
            "budget_values": sorted({row["budget"] for row in rows if row["policy"] == policy}),
            "rare_eval_days": len(rare_eval),
        }
    pairs = {}
    for left, right in (
        ("max_variance", "uniform"),
        ("ensemble_sensitivity", "uniform"),
        ("ensemble_sensitivity", "max_variance"),
        ("uniform", "persistence"),
        ("ensemble_sensitivity", "persistence"),
    ):
        for metric in ("log_score", "mse"):
            diffs = []
            rare_diffs = []
            for key, left_row in lookup[left].items():
                if key[0] not in EVAL_YEARS:
                    continue
                right_row = lookup[right][key]
                diff = left_row[metric] - right_row[metric]
                diffs.append(diff)
                if left_row["rare"] == 1:
                    rare_diffs.append(diff)
            pairs[f"{left}_minus_{right}_{metric}"] = {
                "mean_difference_eval": round(statistics.fmean(diffs), 9),
                "mean_difference_rare_eval": round(statistics.fmean(rare_diffs), 9)
                if rare_diffs
                else None,
                "days_left_lower": sum(value < -1e-9 for value in diffs),
                "days_left_higher": sum(value > 1e-9 for value in diffs),
                "days_tied": sum(abs(value) <= 1e-9 for value in diffs),
            }
    gate = {
        "years_disjoint_dev_eval": DEV_YEAR not in EVAL_YEARS and set(EVAL_YEARS) <= set(YEARS),
        "eval_years": list(EVAL_YEARS),
        "dev_year": DEV_YEAR,
        "uniform_budget": policies["uniform"]["budget_values"],
        "all_observation_policies_same_budget": policies["uniform"]["budget_values"] == [BUDGET]
        and policies["max_variance"]["budget_values"] == [BUDGET]
        and policies["ensemble_sensitivity"]["budget_values"] == [BUDGET],
        "persistence_baseline_present": policies["persistence"]["budget_values"] == [0],
        "all_forecasts_finite": all(
            math.isfinite(row["log_score"]) and math.isfinite(row["mse"]) for row in rows
        ),
        "rare_eval_days_present": policies["uniform"]["rare_eval_days"] > 0,
        "daily_rows": len(rows),
    }
    gate["pilot_gate_satisfied"] = (
        len(rows) == len(YEARS) * DAYS_PER_YEAR * (len(POLICIES) + 1)
        and gate["all_forecasts_finite"]
        and gate["all_observation_policies_same_budget"]
        and gate["persistence_baseline_present"]
        and gate["rare_eval_days_present"]
        and gate["years_disjoint_dev_eval"]
    )
    return {
        "schema": "weather-observation-pilot-analysis/v1",
        "unit_of_analysis": "synthetic day within held-out year (730 eval days) and rare-regime subset",
        "policies": policies,
        "pairwise": pairs,
        "gate_checks": gate,
    }


def sample_trace() -> dict[str, Any]:
    year = EVAL_YEARS[0]
    weather = generate_year(year)
    day = 0
    baseline = weather.baseline_fields[day]
    truth = weather.truth_fields[day]
    scales = list(weather.volatility[day])
    out = {
        "schema": "weather-observation-sample-trace/v1",
        "year": year,
        "day": day,
        "grid": GRID,
        "rare": weather.rare[day],
        "policies": {},
    }
    pers_log, pers_mse = persistence_score(baseline, truth, scales)
    out["policies"]["persistence"] = {
        "observed_cells": [],
        "log_score": round(pers_log, 9),
        "mse": round(pers_mse, 9),
    }
    for policy in POLICIES:
        observed = select_cells(policy, day, year, scales)
        log_score, mse, max_var = forecast_with_observation(baseline, truth, scales, observed)
        out["policies"][policy] = {
            "observed_cells": observed,
            "prior_values": [round(baseline[c], 6) for c in observed],
            "truth_values": [round(truth[c], 6) for c in observed],
            "log_score": round(log_score, 9),
            "mse": round(mse, 9),
            "max_posterior_variance": round(max_var, 9),
        }
    return out


def write_report(path: Path, analysis: dict[str, Any]) -> None:
    gate = analysis["gate_checks"]
    lines = [
        "# Weather and adaptive observation pilot",
        "",
        "Local exploratory synthetic spatial-field pilot for GNN Research Study 15. No remote write or public release occurred.",
        "",
        "## Gate checks",
        "",
        f"- Disjoint dev/eval years: **{gate['years_disjoint_dev_eval']}** (dev {gate['dev_year']}; held out {gate['eval_years']}).",
        f"- Uniform and observation policies share budget {BUDGET} cells/day: **{gate['all_observation_policies_same_budget']}**; persistence baseline present: **{gate['persistence_baseline_present']}**.",
        f"- All forecasts finite: **{gate['all_forecasts_finite']}**; rare held-out days: **{gate['rare_eval_days_present']}**; daily rows: **{gate['daily_rows']}**.",
        "",
        "## Policy comparison (mean per day over held-out years 2020–2021; lower log score/MSE is better)",
        "",
        "| Policy | Obs cells/day | Mean log score | Mean MSE | Rare log score | Rare MSE | Dev log score |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for policy in (*POLICIES, "persistence"):
        p = analysis["policies"][policy]
        lines.append(
            f"| {policy} | {p['budget_values'][0]} | {p['mean_eval_log_score']:.5f} | "
            f"{p['mean_eval_mse']:.5f} | {p['mean_eval_rare_log_score']:.5f} | "
            f"{p['mean_eval_rare_mse']:.5f} | {p['mean_dev_log_score']:.5f} |"
        )
    lines.extend(
        [
            "",
            "### Paired eval-day differences (left minus right; lower is better)",
            "",
            "| Pair metric | Mean difference | Rare-regime difference | Days lower / higher / tied |",
            "|---|---:|---:|---|",
        ]
    )
    for label in (
        "max_variance_minus_uniform_log_score",
        "ensemble_sensitivity_minus_uniform_log_score",
        "ensemble_sensitivity_minus_max_variance_log_score",
        "uniform_minus_persistence_log_score",
        "ensemble_sensitivity_minus_persistence_log_score",
    ):
        row = analysis["pairwise"][label]
        lines.append(
            f"| {label} | {row['mean_difference_eval']:+.6f} | "
            f"{row['mean_difference_rare_eval']:+.6f} | "
            f"{row['days_left_lower']} / {row['days_left_higher']} / {row['days_tied']} |"
        )
    lines.extend(
        [
            "",
            "## Interpretation boundary",
            "",
            "Synthetic Gaussian spatial field and stationary covariance forecast model; WeatherBench 2 and physical station data were not used. The rare regime is a synthetic high-change decile. Results test the observation-policy mechanics on held-out synthetic years only and make no sensor deployment or physical-weather claim.",
            "",
        ]
    )
    path.write_text("\n".join(lines), encoding="utf-8")


def generate_all(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=False)
    rows = run_all()
    analysis = summarize(rows)
    write_json(out_dir / "protocol.json", collect_protocol())
    write_json(out_dir / "daily-results.json", rows)
    write_json(out_dir / "analysis.json", analysis)
    write_report(out_dir / "report.md", analysis)
    write_json(out_dir / "sample-trace.json", sample_trace())
    manifest_files = {}
    for path in sorted(out_dir.rglob("*")):
        if path.is_file() and path.name != "manifest.json":
            manifest_files[path.relative_to(out_dir).as_posix()] = {
                "sha256": sha256_file(path),
                "bytes": path.stat().st_size,
            }
    code_files = {}
    for folder in ("weather_study", "tests", "tools"):
        for path in sorted((ROOT / folder).glob("*.py")):
            code_files[path.relative_to(ROOT).as_posix()] = sha256_file(path)
    code_files["run.sh"] = sha256_file(ROOT / "run.sh")
    write_json(
        out_dir / "manifest.json",
        {
            "schema": "weather-observation-manifest/v1",
            "created_by": "weather_study.study",
            "evidence_files": manifest_files,
            "code_files": code_files,
        },
    )


def verify_existing() -> dict[str, Any]:
    existing = EVIDENCE_DIR
    if not existing.is_dir():
        raise ValueError("Evidence directory missing")
    manifest = json.loads((existing / "manifest.json").read_text(encoding="utf-8"))
    for relative, expected in manifest["evidence_files"].items():
        if sha256_file(existing / relative) != expected["sha256"]:
            raise ValueError(f"Evidence changed: {relative}")
    code_files = manifest["code_files"]
    if existing == ROOT / "evidence":
        # The publication binds the original code. Check the current replay separately.
        receipt = json.loads((ROOT / "replay.json").read_text(encoding="utf-8"))
        if receipt["manifest_sha256"] != sha256_file(existing / "manifest.json"):
            raise ValueError("Published manifest changed")
        if receipt["code_files"].keys() != code_files.keys():
            raise ValueError("Replay code inventory changed")
        code_files = receipt["code_files"]
    for relative, expected in code_files.items():
        if sha256_file(ROOT / relative) != expected:
            raise ValueError(f"Code changed: {relative}")
    with tempfile.TemporaryDirectory(prefix="weather-replay-") as folder:
        replay = Path(folder) / "evidence"
        generate_all(replay)
        for relative in (
            "protocol.json",
            "daily-results.json",
            "analysis.json",
            "report.md",
            "sample-trace.json",
        ):
            if (existing / relative).read_bytes() != (replay / relative).read_bytes():
                raise ValueError(f"Replay mismatch: {relative}")
    return {
        "ok": True,
        "evidence_files_checked": len(manifest["evidence_files"]),
        "replayed_files": 5,
        "manifest_sha256": sha256_file(existing / "manifest.json"),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    run_parser = sub.add_parser("run")
    run_parser.add_argument("--out", type=Path, default=EVIDENCE_DIR)
    sub.add_parser("verify")
    args = parser.parse_args()
    if args.command == "run":
        target = args.out.resolve()
        if target.exists():
            raise SystemExit(f"Refusing to overwrite {target}")
        generate_all(target)
        print(f"Wrote evidence to {target}")
    else:
        print(json.dumps(verify_existing(), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
