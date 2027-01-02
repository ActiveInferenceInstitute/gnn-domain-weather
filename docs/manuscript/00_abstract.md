# Abstract

**Context.** Weather and adaptive observation: where would one more measurement help most? This study addresses **Where would one more measurement help most?** within the Active Inference Institute GNN program, field: Earth systems.

**Approach.** - Synthetic 6×6 reanalysis-like field over three years (2019 development;
  2020–2021 held out), 365 days/year, seeded AR/advection evolution with
  deterministic storm-day noise.
- A persistence prior from the previous day's full field, per-cell volatility
  and a Gaussian spatial covariance kernel support reconstruction of the
  current day's field after revealing 4 simulated cells.
- Policies under identical 4-cell budget: `uniform`, `max_variance` (largest
  error scale), `ensemble_sensitivity` (largest integrated covariance row
  sum), plus a persistence baseline with 0 current-day observations. Scores
  cover the full current-day grid, including revealed cells, with a
  rare-regime top-decile subset.

**Findings.** - **4,380 daily rows**; dev/eval years disjoint; all three observation
  policies use exactly **4 cells/day**; persistence baseline has 0 obs;
  forecasts finite; rare held-out days present.
- Held-out means (lower log score/MSE better): uniform **0.65174 / 0.22924**;
  max-variance **0.57733 / 0.19677**; ensemble-sensitivity **0.63882 / 0.21220**;
  persistence **0.68055 / 0.18739**.
- Max-variance beats uniform log score by **−0.0744** (lower on 506/730 days)
  and in rare regime by **−0.1013**. Ensemble sensitivity beats uniform only
  slightly overall (−0.0129) and is worse in the rare regime (+0.0258).
- **Nuance:** persistence has lower MSE than the observation policies even
  though its log score is worse overall; in the rare regime persistence has the
  best log score (1.040 vs 1.191 max-variance). The result demonstrates the
  score/regime dependence rather than uniform superiority.
- Full tables: evidence/report.md (`evidence/report.md`), analysis.json (`evidence/analysis.json`).

**Scope.** Synthetic spatial field and Gaussian forecast model; **WeatherBench 2 and
physical station data were not downloaded**. Rare regime is a synthetic
top-decile change set. No sensor deployment or physical weather claim follows.
See docs/review.md (`docs/review.md`).

**Outlook.** The verified pilot and manuscript provide a reproducible baseline for follow-up analyses under the stated gate and release boundary. See [@fig:design], [@fig:results], [@fig:sensitivity] and [@fig:checks].

**Keywords:** earth systems; paired simulation; evidence registry; reproducibility
