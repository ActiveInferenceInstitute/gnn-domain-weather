# Introduction

Publish a station-placement simulator with moving observation gaps. Use reanalysis as a proxy field and disclose that simulated station readings cannot validate physical deployment.

This paper reports **Weather and adaptive observation** in the GNN program's Adaptive sensing track at stage `Extend`. The motivating question is: **Where would one more measurement help most?** The study tests the comparison "Mask reanalysis fields and reveal selected values. Compare uniform, maximum-variance and ensemble sensitivity sampling. Score next-day probabilistic forecasts on held-out years and rare regimes." in a bounded local design.

**Research questions and contributions.** The pilot builds: - Synthetic 6×6 reanalysis-like field over three years (2019 development;
  2020–2021 held out), 365 days/year, seeded AR/advection evolution with
  deterministic storm-day noise.
- Persistence prior with dynamic per-cell volatility scale and Gaussian
  spatial covariance kernel; observations reveal 4 cells/day and update the
  full grid by exact Gaussian conditioning.
- Policies under identical 4-cell budget: `uniform`, `max_variance` (largest
  error scale), `ensemble_sensitivity` (largest integrated covariance row
  sum), plus 0-observation persistence baseline. Score: mean cell log score
  and MSE, with a rare-regime top-decile subset. It retains all local evidence and reports limitations and release boundaries explicitly.

## Relation to prior work

The study is anchored in the sources recorded with the proposal @anchor15x1 and follows simulation-study, preregistration, FAIR-data and software-citation practice [@morris2019simulation; @nosek2018preregistration; @gnnsoftware; @ontologyvfive; @fepsoftware]. These sources provide domain context and methodological discipline; they do not validate the synthetic pilot or imply field performance.

## Design at a glance

The study design is summarized in [@fig:design].

| Element | Choice |
|:---|:---|
| Question | Where would one more measurement help most? |
| Field / program | Earth systems / Adaptive sensing |
| Mechanism | Infer a weather regime, spatial residuals and sensor bias from sparse pressure, wind and temperature. Query a cell, cross-check a station or wait. Prefer lower forecast error within a sampling budget. |
| Comparison | Mask reanalysis fields and reveal selected values. Compare uniform, maximum-variance and ensemble sensitivity sampling. Score next-day probabilistic forecasts on held-out years and rare regimes. |
| Data | Pinned WeatherBench 2 variables, grids and UTC times plus a versioned collection of synthetic masks aligned to that grid. |

The remainder describes the protocol and methods (Section 2), reports the committed results (Section 3), discusses validity boundaries and next tests (Section 4), and records reproduction and claim provenance (Section 5).
