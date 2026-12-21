# T05_result: spatially blocked validation against COS

**Status: done** (with the data-path deviation below)

- Commit: `8280ef033b0c95391578a110bb89f0f680596de6` (Hostilian/tesis, main, 2026-12-09 merge of PR 101)
- Command: `REPO=<tesis checkout> python -I T05-T07_scripts/t05_t07.py <outdir>` (one script runs T05–T07; `T05-T07_scripts/reproduce.py` checks the baseline numbers first)
- Python 3.13.18, numpy/scipy/rasterio from PyPI on 2026-12-19. Whole script: 29 s, plus about 5 s for the one-time imagery read.
- Data path: the Earth Search STAC API and the DGT OGC API were blocked from the run environment. COG hrefs, scale and offset came from the published `manifest.json` `inputs` block, and the same public Sentinel-2 L2A COGs were read from the `sentinel-cogs` S3 bucket with the repo's own `pipeline.src.case_study` functions. COS came from the repo's saved `reference_cos2018v4.geojson` / `reference_cos2025v1.geojson`. The grid matches `results.json`, and increase/decrease areas reproduce exactly (2,260.19 / 372.39 ha). `run_case_study.py run` itself could not be run (it needs STAC). No manifest or results file was edited.
- Labels: [OBS] observation-derived result, [PUB] public observation (published repo file), [UNV] unverified.

## Key numbers
- Pooled blocked F1 (published control_p99 rule, threshold re-derived without the held-out block): **0.5704** [OBS], vs published pixel F1 **0.5700** [PUB]. Difference **+0.0004**.
- Block-bootstrap 95 % interval for that F1: **0.479–0.655** (1 km blocks, 117 blocks, 2,000 replicates, seed 1) [OBS]. Recall interval 0.349–0.535 [OBS].
- COS-tuned variant (threshold picked to maximise F1 on the other blocks): 0.11 in all 117 folds, pooled blocked F1 0.748 (interval 0.677–0.810) [OBS], equal to the in-sample optimum. So tuning causes no blocked-vs-in-sample drop.
- Per-block F1 (59 blocks with ≥ 500 COS-positive px): median 0.51, 10th–90th percentile 0.04–0.90 [OBS].
- Finding: one 1 km block (block 23) holds 48 % of control-pair flags. Without it, the published rule would pick threshold 0.25 instead of 0.30 (p99 0.2387 vs 0.2803) [OBS].

## Failures / deviations
- COS pixel counts differ slightly from `reference_cos.json` (TP 105,494 vs 105,497; FN 133,860 vs 133,873; evaluated 1,024,334 vs 1,024,332). F1 0.570005 vs 0.569997. Likely cause: the saved geojson coordinates are rounded [UNV]. Polygon-level scores match exactly.

## Files
`T05_blocked_cv.md` (method, per-block table), `T05_blocks.csv`, `T05_blocked_cv.json`, `T05-T07_scripts/`.
