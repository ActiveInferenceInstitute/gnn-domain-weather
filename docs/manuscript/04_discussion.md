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

All sensing policies see the previous day's full field and are scored on
the same day's reconstruction after their allotted readings. A continuous
sparse-station deployment would need to account for missing prior fields.

## Relation to prior work and program context

The anchors recorded for this study @anchor15x1 provide the domain framing; methodological and provenance practice follows [@morris2019simulation; @nosek2018preregistration; @gnnsoftware; @ontologyvfive; @fepsoftware]. The pilot does not claim empirical or field validation beyond its synthetic or constructed fixtures.

## Threats to validity and limitations

Synthetic spatial field and Gaussian forecast model; **WeatherBench 2 and
physical station data were not downloaded**. Rare regime is a synthetic
top-decile change set. No sensor deployment or physical weather claim follows.
See docs/review.md (`docs/review.md`).

## Implications and next tests

The [GEO_INFER daily gauge replay](https://github.com/ActiveInferenceInstitute/GEO_INFER/blob/c5960e250a36add265888c67f4fa25c17ad0663e/GEO-INFER-INTRA/docs/examples/gauge_replay.md)
offers a separate empirical example of choosing one observed gauge per day.
Its river discharge records were not used in this pilot and cannot validate
weather prediction or station placement. A weather follow-up could keep the
sampling budgets matched and evaluate forecasts made before the target day's
observations are available.

## Conclusion

Weather and adaptive observation is a verified, reproducible local study. Its headline results, gate checks and limitations are recorded in the committed evidence and summarized in the results; empirical and deployment claims remain outside this pilot unless independently validated.
