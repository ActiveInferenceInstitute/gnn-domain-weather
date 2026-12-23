# Weather and adaptive observation: where would one more measurement help most?

**Status: unreleased research preprint; no DOI assigned.** Publication-ready manuscript for Weather and adaptive observation in the Active Inference Institute GNN domain series, with the verified pilot code, pinned evidence, tests, historical receipt, six-chapter manuscript and tracked PDF, HTML and offline receipt.

## Question

Where would one more measurement help most?

## Findings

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

## Reproduce

```sh
PYTHON=python3.15 sh run.sh check
PYTHON=python3.14 sh run.sh check
PYTHON=python3.15 sh run.sh evidence
PYTHON=python3.15 sh run.sh paper   # requires TEMPLATE_ROOT pinned Template checkout
```

`sh run.sh check` runs the pilot tests plus publication checks. `sh run.sh evidence` verifies the committed evidence manifest and source hashes. The tracked artifacts are `paper/gnn-domain-weather.pdf`, `paper/gnn-domain-weather.html` and `paper/receipt.json`.

## Scope and boundary

Publish a station-placement simulator with moving observation gaps. Use reanalysis as a proxy field and disclose that simulated station readings cannot validate physical deployment.

See `docs/review.md` and `docs/claims.md` for limitations and claim provenance. Data and software provenance follow citation and FAIR-data practice.
