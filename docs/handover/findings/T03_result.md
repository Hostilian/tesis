# T03 result: alternative spectral indices baseline

**Status:** done
**Commit:** `8280ef033b0c95391578a110bb89f0f680596de6` (Hostilian/tesis, default branch, cloned 2026-12-19)
**Command:** `python3 scripts/t03.py <repo> <outdir>` (script in `scripts/t03.py`; it imports `pipeline/src/case_study.py` from the repo and reuses its functions: `reference_grid`, `read_band`, `to_reflectance`, `scl_valid_mask`, `compute_index`, `difference`, `resolve_threshold`, `flag_changes`, `keep_patches_ge`)
**Environment:** Python 3.13.18, numpy 2.5.3, scipy 1.18.1, rasterio 1.5.2, GDAL 3.12.2, Linux container
**Run time:** 6.9 s for data reads and compute (the COGs were read straight from `sentinel-cogs.s3.us-west-2.amazonaws.com`)
**Data file:** `T03_indices.csv` (full columns). Run log with grid and item hrefs: `T03_run.json`

## What was run

* Same items as `alqueva_olive.json`: before `S2A_29SNC_20180818_1_L2A`, after `S2C_29SNC_20250821_0_L2A`, control `S2C_29SNC_20250801_0_L2A` → `S2C_29SNC_20250821_0_L2A`.
* Same 10 m grid (EPSG:32629, 1014 × 1012 px, origin 584100 / 4206040), SCL valid classes 4, 5, 6, nearest resampling for B11 and SCL.
* Asset hrefs, scale (0.0001) and offset (0.0) were taken from the published `manifest.json` instead of a live STAC query, because Earth Search was blocked from this container when the run started. They are the same files the published run read.
* Rule applied to every index, unchanged from the NDVI pipeline: threshold = smallest value on the config grid (0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40) that is ≥ p99 of |Δ| in the control pair; flag Δ > t and Δ < −t; remove pixels that are SCL water (6) on either date; keep patches ≥ 1 ha (100 px, 8-connected).
* Flagged share = (increase + decrease pixels after the patch filter) / joint valid pixels.
* Kappa is computed on the joint valid pixels of both the index and NDVI only (1,024,579 px; identical for every index here because all bands share the same SCL mask and no index had extra NaNs). "Change / no change" kappa compares the binary masks. The 3-class kappa flips the sign for NDWI and BSI, where an index increase means less vegetation, so that "greener" matches NDVI increase.

## Results (all values: observation-derived result)

| Index | Formula | Valid px (2018 / 2025) | Joint valid px | Control p99 \|Δ\| | Threshold used | Flagged share | Increase ha | Decrease ha | κ vs NDVI (change / no change) | κ, 3-class direction-aligned |
|---|---|---|---|---|---|---|---|---|---|---|
| NDVI | (B08 - B04) / (B08 + B04) | 1,025,191 / 1,025,116 | 1,024,579 | 0.2803 | 0.3 | 0.2569 | 2,260.19 | 372.39 | 1.0 | 1.0 |
| EVI | 2.5 (B08 - B04) / (B08 + 6 B04 - 7.5 B02 + 1)  [Huete et al. 2002; repo compute_index] | 1,025,191 / 1,025,116 | 1,024,579 | 0.3078 | 0.4 | 0.0422 | 187.43 | 245.43 | 0.2231 | 0.2394 |
| SAVI | 1.5 (B08 - B04) / (B08 + B04 + 0.5)  [Huete 1988, L = 0.5] | 1,025,191 / 1,025,116 | 1,024,579 | 0.2331 | 0.25 | 0.1375 | 1,071.35 | 337.88 | 0.6206 | 0.6332 |
| NDWI | (B03 - B08) / (B03 + B08)  [McFeeters 1996] | 1,025,191 / 1,025,116 | 1,024,579 | 0.1846 | 0.2 | 0.2039 | 384.73 | 1,704.85 | 0.756 | 0.7654 |
| NDMI | (B08 - B11) / (B08 + B11)  [Gao 1996 form; B11 20 m nearest-resampled; repo compute_index] | 1,025,191 / 1,025,116 | 1,024,579 | 0.3055 | 0.4 | 0.1045 | 820.77 | 250.20 | 0.4895 | 0.5029 |
| BSI | ((B11 + B04) - (B08 + B02)) / ((B11 + B04) + (B08 + B02))  [repo compute_index] | 1,025,191 / 1,025,116 | 1,024,579 | 0.2924 | 0.3 | 0.1950 | 337.93 | 1,660.43 | 0.7587 | 0.7674 |

**Sanity check:** the NDVI row reproduces the published `results.json` exactly (increase 2,260.19 ha, decrease 372.39 ha, threshold 0.30 from p99 = 0.2803, control flagged share 0.00858, joint valid 1,024,579 px).

### Threshold-grid effect (extra check, not in the task spec)

The pipeline snaps the threshold up to the coarse config grid. For EVI (p99 0.308 → 0.40) and NDMI (0.306 → 0.40) the jump is large, so a lot of the disagreement with NDVI comes from the grid and not from the index. Using the exact control p99 as the threshold for every index:

| Index | Threshold = exact p99 | Flagged share | Increase ha | Decrease ha | κ vs NDVI at its exact p99 |
|---|---|---|---|---|---|
| NDVI | 0.2803 | 0.2780 | 2,456.75 | 391.77 | 1.0 |
| EVI | 0.3078 | 0.0991 | 702.52 | 313.11 | 0.4339 |
| SAVI | 0.2331 | 0.1612 | 1,295.98 | 355.70 | 0.6555 |
| NDWI | 0.1846 | 0.2316 | 409.32 | 1,963.52 | 0.7791 |
| NDMI | 0.3055 | 0.2050 | 1,763.54 | 336.98 | 0.7288 |
| BSI | 0.2924 | 0.2039 | 341.94 | 1,747.19 | 0.7502 |

## Reading

* Indices that track the same red/NIR contrast agree most: BSI (κ 0.76) and NDWI (κ 0.76) are high, SAVI moderate (κ 0.62). Direction agrees too: for NDWI and BSI the "less water / less bare soil" side (1,705 ha and 1,660 ha) is the NDVI-increase side.
* EVI agrees least (κ 0.22 at the grid threshold, 0.43 at exact p99). Its control-pair noise is high relative to its change signal, and the 0.40 grid step cuts its flagged area to 187 ha.
* No index reproduces the NDVI increase area. The 2,260 ha figure therefore depends on the index choice, and the size of that dependence is partly a product of the threshold grid.
* NDWI is a water index. The water exclusion was applied to it as to every other index, for the same rule; 9,835 water pixels were flagged before exclusion.

## Failures and caveats

* No run failed.
* Live STAC was not queried (see above). The item metadata comes from the repo's own manifest at the recorded commit, which is a published file and was not edited.
* SAVI and NDWI (McFeeters) are computed in the script; they are not in the repo's `compute_index`. EVI, NDMI and BSI use the repo functions.
* Formula references (Huete 1988, Huete et al. 2002, McFeeters 1996, Gao 1996) are named for the formula only. Their DOIs were not checked with Crossref here, so do not cite them from this file without checking.
