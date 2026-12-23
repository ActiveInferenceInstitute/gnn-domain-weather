# Discussion

## What the evidence supports

- **4,380 daily rows**; dev/eval years disjoint; all three observation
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

The comparison is bounded by the recorded gate and release boundary: Publish a station-placement simulator with moving observation gaps. Use reanalysis as a proxy field and disclose that simulated station readings cannot validate physical deployment.

## Relation to prior work and program context

The anchors recorded for this study @anchor15x1 provide the domain framing; methodological and provenance practice follows [@morris2019simulation; @nosek2018preregistration; @gnnsoftware; @ontologyvfive; @fepsoftware]. The pilot does not claim empirical or field validation beyond its synthetic or constructed fixtures.

## Threats to validity and limitations

Synthetic spatial field and Gaussian forecast model; **WeatherBench 2 and
physical station data were not downloaded**. Rare regime is a synthetic
top-decile change set. No sensor deployment or physical weather claim follows.
See docs/review.md (`docs/review.md`).

## Implications and next tests

The study's scale path is: Expand the Institute’s four-state weather example to a coastal region with sparse stations, then to linked regions and moving fronts. Begin by choosing observations for a fixed forecaster. Next tests should preserve the committed gate, separate synthetic fixtures from empirical data, and evaluate acquisition, inference or policy alternatives under matched budgets.

## Conclusion

Weather and adaptive observation is a verified, reproducible local study. Its headline results, gate checks and limitations are recorded in the committed evidence and summarized in the results; empirical and deployment claims remain outside this pilot unless independently validated.
