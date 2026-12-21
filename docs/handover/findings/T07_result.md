# T07_result: null control and within-block permutation

**Status: done**

- Commit: `8280ef033b0c95391578a110bb89f0f680596de6` (Hostilian/tesis, main, 2026-12-09 merge of PR 101)
- Command: `REPO=<tesis checkout> python -I T05-T07_scripts/t05_t07.py <outdir>` (one script runs T05–T07; `T05-T07_scripts/reproduce.py` checks the baseline numbers first)
- Python 3.13.18, numpy/scipy/rasterio from PyPI on 2026-12-19. Whole script: 29 s, plus about 5 s for the one-time imagery read.
- Data path: the Earth Search STAC API and the DGT OGC API were blocked from the run environment. COG hrefs, scale and offset came from the published `manifest.json` `inputs` block, and the same public Sentinel-2 L2A COGs were read from the `sentinel-cogs` S3 bucket with the repo's own `pipeline.src.case_study` functions. COS came from the repo's saved `reference_cos2018v4.geojson` / `reference_cos2025v1.geojson`. The grid matches `results.json`, and increase/decrease areas reproduce exactly (2,260.19 / 372.39 ha). `run_case_study.py run` itself could not be run (it needs STAC). No manifest or results file was edited.
- Labels: [OBS] observation-derived result, [PUB] public observation (published repo file), [UNV] unverified.

## Key numbers (flagged share = increase + decrease pixels after water exclusion and the 1 ha patch filter, divided by joint-valid pixels)
| case | flagged share | increase | decrease | label |
|---|---|---|---|---|
| Observed main pair 2018-08-18 → 2025-08-21 | **25.69 %** | 22.06 % | 3.63 % | [OBS] |
| Null 1: control pair 2025-08-01 → 2025-08-21, same flag | **0.72 %** | 0.34 % | 0.38 % | [OBS] |
| Null 2: main-pair Δ permuted within each 1 km block, 200 reps, seed 1 | mean **15.66 %**, 95th pct **15.81 %** (max 15.92 %) | mean 14.17 % | mean 1.49 % | [OBS] |
| Null 3: control-pair Δ permuted within each 1 km block, 200 reps, seed 1 | mean 0.00 %, 95th pct 0.00 % | 0 | 0 | [OBS] |

## Comparison with the observed share
- **Control pair:** the observed main-pair share (25.7 %) is about 36× the control-pair share (0.72 %). Caveat: the threshold is defined as the grid value above p99 of |control Δ|, so the control pair is about 0.86 % flagged before the patch filter by construction. This null is not independent of the threshold rule. Also, one 1 km block holds 48 % of the control flags (see T05).
- **Permutation:** the observed share is above all 200 permuted values (permutation p = 1/201 = 0.005, the smallest this many replicates can give). The gap is 10.0 percentage points. This null is not "no change": shuffling keeps each block's ΔNDVI distribution and removes only the spatial arrangement inside the block. So about 15.7 points of the share would survive the patch filter even if pixels were placed at random. That happens in blocks where most pixels exceed 0.30, because randomly placed flagged pixels still join into clusters of 100 px or more. The remaining 10 points come from the field-shaped spatial structure. For the control pair, random placement leaves no patch of 1 ha or more, so all its flags after the patch filter come from spatially coherent areas.

## Failures
None. Output: `T07_null.json`.
