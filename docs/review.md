# Protocol, review and gate disposition

- **Question:** Where would one more measurement help most?
- **Fixed synthetic protocol:** 6×6 grid, three years (2019 dev, 2020–2021
  held out), 365 days each, seeds 15000+year; field evolution
  0.58 current + 0.27 upwind + 0.15 climatology + seeded noise with storm-day
  amplification; volatility uses only prior-observable fields (window 5);
  Gaussian kernel length 1.25 cells, nugget 5%. Observation budget 4 cells/day;
  exact Gaussian conditioning; mean cell log score and MSE; rare regime top
  decile of daily mean absolute change per year.
- **Gate satisfied locally:** disjoint dev/eval years; uniform, max-variance
  and ensemble-sensitivity share the 4-cell budget; persistence baseline
  present; forecasts finite; rare eval days present; deterministic replay.
- **Findings:** max-variance best mean held-out log score (.5773 vs .6517
  uniform) and rare log score (1.191 vs 1.292); ensemble sensitivity near
  uniform overall (.6388) and worse rare (+.0258). Persistence has lower MSE
  (.1874 vs .2292 uniform) but worse overall log score (.6806); in rare days
  persistence log score is best (1.040), showing metric/regime sensitivity.
- **Out of scope:** WeatherBench 2 ingestion, physical station calibration,
  real sensor deployment, real rare-event definitions.
- **Boundary:** synthetic protocol only; no remote/public/archive action;
  prior receipts preserved.
