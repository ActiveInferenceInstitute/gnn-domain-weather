# Weather and adaptive observation: where would one more measurement help most?

[Read the paper](paper/gnn-domain-weather.pdf) · [Manuscript source](docs/manuscript/) · [Reproduce the work](docs/release.md) · [Evidence](evidence/) · [Source release v2026.12.23](https://github.com/ActiveInferenceInstitute/gnn-domain-weather/tree/v2026.12.23)

Daniel Ari Friedman · Active Inference Institute · [daniel@activeinference.institute](mailto:daniel@activeinference.institute)

**Preprint** · [DOI 10.5281/zenodo.25579885](https://doi.org/10.5281/zenodo.25579885) · [Concept DOI 10.5281/zenodo.25579884](https://doi.org/10.5281/zenodo.25579884) · [Zenodo record 25579885](https://zenodo.org/records/25579885) · [alphaXiv AI Track discussion](https://www.alphaxiv.org/abs/2612.weather-adaptive-observation-measurement) · [Source release v2026.12.23](https://github.com/ActiveInferenceInstitute/gnn-domain-weather/releases/tag/v2026.12.23) · [Offline HTML](paper/gnn-domain-weather.html) · [Source on main](https://github.com/ActiveInferenceInstitute/gnn-domain-weather/tree/main)

**Status: published research preprint; DOI [10.5281/zenodo.25579885](https://doi.org/10.5281/zenodo.25579885) · Source release [v2026.12.23](https://github.com/ActiveInferenceInstitute/gnn-domain-weather/tree/v2026.12.23).** Publication-ready manuscript for Weather and adaptive observation in the Active Inference Institute GNN domain series, with the verified pilot code, pinned evidence, tests, historical receipt, six-chapter manuscript and tracked PDF, HTML and offline receipt.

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

### Replay after the pilot gate correction

The published manifest and its source hashes describe the original release.
`replay.json` binds that manifest to the current source hashes. Run
`sh run.sh evidence` to check both bindings and `sh run.sh verify` to regenerate
the pilot in a temporary directory and compare the outputs byte for byte.
To reproduce the receipt, use the `code_files` from a fresh
`python -m weather_study.study run --out NEW_DIRECTORY` manifest and the SHA-256
of the published `evidence/manifest.json`. Confirm all evidence hashes match
before updating the replay receipt.
