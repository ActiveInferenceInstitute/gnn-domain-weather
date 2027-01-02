# Results

Primary evidence is shown in [@fig:results], secondary comparison in [@fig:sensitivity] and gate verification in [@fig:checks].

Local exploratory synthetic spatial-field pilot for GNN Research Study 15. No remote write or public release occurred.

## Gate checks

- Disjoint dev/eval years: **True** (dev 2019; held out [2020, 2021]).
- Uniform and observation policies share budget 4 cells/day: **True**; persistence baseline present: **True**.
- All forecasts finite: **True**; rare held-out days: **True**; daily rows: **4380**.

## Policy comparison (mean per day over held-out years 2020–2021; lower log score/MSE is better)

| Policy | Obs cells/day | Mean log score | Mean MSE | Rare log score | Rare MSE | Dev log score |
|---|---:|---:|---:|---:|---:|---:|
| uniform | 4 | 0.65174 | 0.22924 | 1.29237 | 0.50691 | 0.66081 |
| max_variance | 4 | 0.57733 | 0.19677 | 1.19104 | 0.43307 | 0.57938 |
| ensemble_sensitivity | 4 | 0.63882 | 0.21220 | 1.31817 | 0.46587 | 0.64364 |
| persistence | 0 | 0.68055 | 0.18739 | 1.04013 | 0.40958 | 0.69150 |

### Paired eval-day differences (left minus right; lower is better)

| Pair metric | Mean difference | Rare-regime difference | Days lower / higher / tied |
|---|---:|---:|---|
| max_variance_minus_uniform_log_score | -0.074411 | -0.101337 | 506 / 224 / 0 |
| ensemble_sensitivity_minus_uniform_log_score | -0.012925 | +0.025795 | 399 / 331 / 0 |
| ensemble_sensitivity_minus_max_variance_log_score | +0.061486 | +0.127132 | 232 / 489 / 9 |
| uniform_minus_persistence_log_score | -0.028805 | +0.252243 | 511 / 219 / 0 |
| ensemble_sensitivity_minus_persistence_log_score | -0.041730 | +0.278038 | 532 / 198 / 0 |

## Interpretation boundary

The scores measure same-day reconstruction of a synthetic spatial field,
including the cells revealed by each sensing policy. WeatherBench 2 and
physical station data were outside the pilot. The rare regime is a synthetic
high-change decile. These results establish neither next-day forecast skill
nor physical station deployment performance.
