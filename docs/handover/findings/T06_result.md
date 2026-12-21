# T06_result: block-bootstrap uncertainty on change areas

**Status: done**

- Commit: `8280ef033b0c95391578a110bb89f0f680596de6` (Hostilian/tesis, main, 2026-12-09 merge of PR 101)
- Command: `REPO=<tesis checkout> python -I T05-T07_scripts/t05_t07.py <outdir>` (one script runs T05–T07; `T05-T07_scripts/reproduce.py` checks the baseline numbers first)
- Python 3.13.18, numpy/scipy/rasterio from PyPI on 2026-12-19. Whole script: 29 s, plus about 5 s for the one-time imagery read.
- Data path: the Earth Search STAC API and the DGT OGC API were blocked from the run environment. COG hrefs, scale and offset came from the published `manifest.json` `inputs` block, and the same public Sentinel-2 L2A COGs were read from the `sentinel-cogs` S3 bucket with the repo's own `pipeline.src.case_study` functions. COS came from the repo's saved `reference_cos2018v4.geojson` / `reference_cos2025v1.geojson`. The grid matches `results.json`, and increase/decrease areas reproduce exactly (2,260.19 / 372.39 ha). `run_case_study.py run` itself could not be run (it needs STAC). No manifest or results file was edited.
- Labels: [OBS] observation-derived result, [PUB] public observation (published repo file), [UNV] unverified.

## Method
Flags computed once on the full grid, exactly as in `run_case_study.py` (threshold 0.30 from control_p99, water excluded, 8-connected patches ≥ 1 ha). The grid is cut into 121 blocks of 1 km × 1 km (edge blocks partial). Blocks are drawn with replacement, 121 per replicate, and their flagged pixels summed. **2,000 replicates, seed 1** (`numpy.random.default_rng(1)`).

## Key numbers (ha)
| | point | block p2.5 | block p50 | block p97.5 | block 95 % width | pixel-bootstrap 95 % range (width) |
|---|---|---|---|---|---|---|
| increase_ha | 2,260.19 [OBS] | 1,816.7 | 2,250.6 | 2,707.8 | 891 | 2,252.4–2,268.7 (16) |
| decrease_ha | 372.39 [OBS] | 190.8 | 366.0 | 589.7 | 399 | 368.6–376.2 (7.5) |

All values [OBS]. Ratio form (same draws, rescaled to the full grid area so edge-block size does not add variance): increase 1,832–2,679 ha, decrease 191–590 ha [OBS]. These are almost the same.

## Why the block interval is wider
The block intervals are about 55× wider than the pixel bootstrap. Change pixels are not independent. They come in whole fields, so neighbouring pixels are almost always flagged together. One 1 km block can be 0 % or 60 % flagged. A pixel bootstrap treats the 1.03 million pixels as independent draws, so its spread is binomial and shrinks with N. That understates the real sampling variation. The 1 km block bootstrap keeps the within-block clustering. It is still a lower bound, because neighbouring blocks are also correlated, and the interval covers sampling variation over this one AOI, not classification error.

## Failures
None. Output: `T06_bootstrap.json`.
