"""Synthetic spatial weather fields and Gaussian forecast conditioning."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass

GRID = 6
CELLS = GRID * GRID
YEARS = (2019, 2020, 2021)
DEV_YEAR = 2019
EVAL_YEARS = (2020, 2021)
DAYS_PER_YEAR = 365
BUDGET = 4
LENGTH_SCALE = 1.25
NUGGET_FRACTION = 0.05
VOLATILITY_WINDOW = 5
SEED_BASE = 15000
POLICIES = ("uniform", "max_variance", "ensemble_sensitivity")


def cell_row_col(cell: int) -> tuple[int, int]:
    return divmod(cell, GRID)


def distance(cell_a: int, cell_b: int) -> float:
    ra, ca = cell_row_col(cell_a)
    rb, cb = cell_row_col(cell_b)
    return math.hypot(ra - rb, ca - cb)


@dataclass(frozen=True)
class YearWeather:
    year: int
    baseline_fields: tuple[tuple[float, ...], ...]  # previous-day field (prior mean)
    truth_fields: tuple[tuple[float, ...], ...]
    volatility: tuple[tuple[float, ...], ...]  # forecast error scale per cell/day
    rare: tuple[bool, ...]


def _climatology(year: int) -> tuple[float, ...]:
    values = []
    for cell in range(CELLS):
        row, col = cell_row_col(cell)
        values.append(
            math.sin((row + 0.3 * (year - 2020)) / 2.0)
            + math.cos((col - 0.2 * (year - 2020)) / 2.2)
            + 0.15 * (year - 2020)
        )
    return tuple(values)


def generate_year(year: int) -> YearWeather:
    rng = random.Random(SEED_BASE + year)
    climo = _climatology(year)
    history: list[tuple[float, ...]] = []
    truth_fields: list[tuple[float, ...]] = []
    baseline_fields: list[tuple[float, ...]] = []
    volatility: list[tuple[float, ...]] = []
    current = list(climo)
    for day in range(DAYS_PER_YEAR):
        baseline = tuple(current)
        storm = ((day + (year - 2019) * 11) % 47 == 0)
        noise_scale = 0.35 if not storm else 0.9
        nxt = []
        for cell in range(CELLS):
            row, col = cell_row_col(cell)
            upwind = ((row - 1) % GRID) * GRID + (col % GRID)
            value = (
                0.58 * current[cell]
                + 0.27 * current[upwind]
                + 0.15 * climo[cell]
                + rng.gauss(0.0, noise_scale)
            )
            nxt.append(value)
        history.append(tuple(nxt))
        # Forecast error scale uses only fields observable through the previous day.
        scales = []
        for cell in range(CELLS):
            recent = history[-VOLATILITY_WINDOW:]
            if len(recent) < 2:
                scale = 0.45
            else:
                diffs = [abs(recent[i][cell] - recent[i - 1][cell]) for i in range(1, len(recent))]
                scale = 0.25 + sum(diffs) / len(diffs)
            scales.append(max(0.2, scale))
        # use volatility from past fields only (before adding current day's change):
        # recompute using prior history excluding today's field
        if day == 0:
            scales = [0.45] * CELLS
        else:
            prior = truth_fields[-VOLATILITY_WINDOW:]
            scales = []
            for cell in range(CELLS):
                diffs = [abs(prior[i][cell] - prior[i - 1][cell]) for i in range(1, len(prior))]
                if not diffs:
                    scales.append(0.45)
                else:
                    scales.append(max(0.2, 0.25 + sum(diffs) / len(diffs)))
        baseline_fields.append(baseline)
        truth_fields.append(tuple(nxt))
        volatility.append(tuple(scales))
        current = nxt
    rare = []
    deltas = [
        sum(abs(truth_fields[d][c] - baseline_fields[d][c]) for c in range(CELLS)) / CELLS
        for d in range(DAYS_PER_YEAR)
    ]
    cutoff = sorted(deltas)[int(0.9 * DAYS_PER_YEAR)]
    for value in deltas:
        rare.append(value >= cutoff)
    return YearWeather(
        year=year,
        baseline_fields=tuple(baseline_fields),
        truth_fields=tuple(truth_fields),
        volatility=tuple(volatility),
        rare=tuple(rare),
    )


def covariance_for_cells(scales: list[float], cells: list[int]) -> list[list[float]]:
    n = len(cells)
    average_var = sum(s * s for s in scales) / len(scales)
    nugget = NUGGET_FRACTION * average_var
    matrix = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            cov = scales[cells[i]] * scales[cells[j]] * math.exp(
                -(distance(cells[i], cells[j]) ** 2) / (2.0 * LENGTH_SCALE ** 2)
            )
            if i == j:
                cov += nugget
            matrix[i][j] = cov
    return matrix


def invert_small(matrix: list[list[float]]) -> list[list[float]]:
    n = len(matrix)
    aug = [row[:] + [1.0 if i == j else 0.0 for j in range(n)] for i, row in enumerate(matrix)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(aug[r][col]))
        if abs(aug[pivot][col]) < 1e-12:
            raise ValueError("Singular covariance")
        aug[col], aug[pivot] = aug[pivot], aug[col]
        scale = aug[col][col]
        aug[col] = [v / scale for v in aug[col]]
        for row in range(n):
            if row == col:
                continue
            factor = aug[row][col]
            if factor:
                aug[row] = [aug[row][j] - factor * aug[col][j] for j in range(2 * n)]
    return [row[n:] for row in aug]


def select_cells(policy: str, day: int, year: int, scales: list[float]) -> list[int]:
    if policy == "uniform":
        rng = random.Random(SEED_BASE + year * 1000 + day)
        return sorted(rng.sample(range(CELLS), BUDGET))
    if policy == "max_variance":
        ranked = sorted(range(CELLS), key=lambda c: (-scales[c] ** 2, c))
        return sorted(ranked[:BUDGET])
    if policy == "ensemble_sensitivity":
        # Integrated covariance row sum over all domain cells (Gaussian kernel).
        average_var = sum(s * s for s in scales) / len(scales)
        nugget = NUGGET_FRACTION * average_var
        scores = []
        for i in range(CELLS):
            total = 0.0
            for j in range(CELLS):
                total += scales[i] * scales[j] * math.exp(
                    -(distance(i, j) ** 2) / (2.0 * LENGTH_SCALE ** 2)
                )
            scores.append(total + nugget)
        ranked = sorted(range(CELLS), key=lambda c: (-scores[c], c))
        return sorted(ranked[:BUDGET])
    raise ValueError(f"Unknown policy {policy}")


def forecast_with_observation(
    baseline: tuple[float, ...],
    truth: tuple[float, ...],
    scales: list[float],
    observed: list[int],
) -> tuple[float, float, float]:
    """Return Gaussian log score, MSE, max posterior variance for the full grid."""
    obs_cov = covariance_for_cells(scales, observed)
    inv = invert_small(obs_cov)
    residual = [truth[c] - baseline[c] for c in observed]
    average_var = sum(s * s for s in scales) / len(scales)
    nugget = NUGGET_FRACTION * average_var
    log_score = 0.0
    squared_error = 0.0
    max_var = 0.0
    for cell in range(CELLS):
        cov_vec = [
            scales[cell] * scales[o] * math.exp(-(distance(cell, o) ** 2) / (2.0 * LENGTH_SCALE ** 2))
            for o in observed
        ]
        adjustment = sum(
            cov_vec[a] * inv[a][b] * residual[b]
            for a in range(BUDGET)
            for b in range(BUDGET)
        )
        mean = baseline[cell] + adjustment
        variance = scales[cell] ** 2 + nugget - sum(
            cov_vec[a] * inv[a][b] * cov_vec[b]
            for a in range(BUDGET)
            for b in range(BUDGET)
        )
        variance = max(1e-6, variance)
        max_var = max(max_var, variance)
        error = truth[cell] - mean
        squared_error += error * error
        log_score += 0.5 * (math.log(2.0 * math.pi * variance) + error * error / variance)
    return log_score / CELLS, squared_error / CELLS, max_var


def persistence_score(baseline: tuple[float, ...], truth: tuple[float, ...], scales: list[float]) -> tuple[float, float]:
    average_var = sum(s * s for s in scales) / len(scales)
    nugget = NUGGET_FRACTION * average_var
    log_score = 0.0
    squared_error = 0.0
    for cell in range(CELLS):
        variance = scales[cell] ** 2 + nugget
        error = truth[cell] - baseline[cell]
        squared_error += error * error
        log_score += 0.5 * (math.log(2.0 * math.pi * variance) + error * error / variance)
    return log_score / CELLS, squared_error / CELLS
