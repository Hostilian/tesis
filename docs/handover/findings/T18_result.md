# T18: control_p99 threshold now excludes water, like the change flags (19 Dec 2026)

**Status: done.** Repo Hostilian/tesis, base `8280ef0`. Two commits on a local branch `fix/control-p99-water-mask`, saved as git-am patches in `T18_control_water/`:

- `0001-*.patch`: code and tests (commit `38006f8`)
- `0002-*.patch`: outputs regenerated with the CLI (16 MB, mostly redrawn PNG/JPG figures)

Apply from the repo root with `git am T18_control_water/0001-*.patch T18_control_water/0002-*.patch`. GitHub is not linked, so nothing was pushed.

Labels: [OBS] observation-derived result, [PUB] published repo file, [UNV] unverified.

## 1. The problem
With `exclude_water_from_change: true` (Alqueva only), the increase and decrease flags drop pixels that are SCL water (class 6) on either main date. But `resolve_threshold` took the p99 of |control delta| over every valid pixel, water included. So reservoir NDVI swings between the two control dates could set the threshold used for land flags. T15 found this breaks the 2018 mirror control pair, whose p99 is 0.415, above the whole grid.

## 2. What the patch changes
- `case_study.water_either(*scl)` and `case_study.mask_control_water(control, cb_scl, ca_scl, exclude_water)`. When the config excludes water, control pixels that are SCL water on **either control date** become NaN, so `resolve_threshold` and `threshold_table` skip them just like invalid pixels. Otherwise nothing changes. This is the same rule the flags use (SCL 6 on either date of the pair) and the same mask T15 used for R7 to R9.
- The mask is applied in `run_case_study.py run`, in `run_sensitivity.run_variant` and in `robustness.compute_pair`. It is also written a second time in `verify_independent.py`, which on purpose shares no code with the pipeline. Masking happens before median centring, so the centring median covers the same pixels. That only matters for a case that both centres and excludes water, and no case does both today.
- `results.json` gains `coverage.control_water_pixels_excluded`, `index_summary.abs_delta_control_p99_including_water` (what the old rule would have used), `index_summary.control_water_excluded` and `change.water_excluded_from_control_threshold`. The threshold rule text now says that water was excluded and how many pixels that removed. `coverage.joint_valid_pixels_control` still counts all joint-valid control pixels.
- New tests in `pipeline/tests/test_control_water.py` (7 tests). They cover the mask itself (union of both dates, the NaN pixel is not counted, the input is not modified, no-op when water is kept, shape check), a regression where 10 % swinging water pushes p99 above the grid and the mask brings it back to the land-noise value, the control columns of `threshold_table`, and `robustness.compute_pair` with and without the flag.
- Full suite: **872 passed, 2 skipped** on the code commit. After the regenerated outputs are committed, `test_compare_results` passes too (before that it flags the changed numbers, as it should). black is clean on the files touched. flake8 with the CI selection reports 0. `mypy --strict pipeline/src` gives 101 errors both before and after the patch (all pre-existing, none in the new code).

## 3. Regenerated outputs (CLI only, code commit 38006f8, code_dirty false)
For both cases: `run_case_study.py run`, then `evaluate-cos` (DGT OGC API, live), then `run_robustness.py` with the exact command from each published manifest, then `verify_independent.py`. Each step takes about 10 to 20 s.

### Alqueva main run [OBS]
| quantity | before (8280ef0) | after |
|---|---|---|
| control p99 \|Δ\| | 0.2803 | 0.2776 |
| control water pixels dropped | – | 11,480 |
| threshold | 0.30 | **0.30** (unchanged) |
| increase / decrease ha | 2,260.19 / 372.39 | **2,260.19 / 372.39** (unchanged) |
| control flagged share at 0.30 | 0.858 % | 0.841 % |
| COS pixel F1 / polygon F1 | 0.570 / 0.387 | 0.570 / 0.387 |

`patches.geojson` has identical geometry and properties (208 patches). Only the control columns of `sensitivity.csv` change, for example 8,787 → 8,516 flagged control px at 0.30. The independent check reports `all_match: true`.

### Alqueva robustness second date pair (2018-08-23 → 2025-08-23, control 2025-08-03 → 08-23) [OBS]
This is the biggest change.
| quantity | before | after |
|---|---|---|
| control p99 \|Δ\| | 0.3279 | 0.2952 |
| threshold | 0.40 | **0.30** |
| increase ha | 1,181.24 | **2,238.60** |
| decrease ha | 301.31 | 374.52 |
| COS pixel F1 | 0.346 | 0.563 |
| COS polygon F1 | 0.214 | 0.438 |
| increase overlap with main pair (Jaccard, each at own threshold) | 0.513 | **0.922** |

Before the fix, the second pair seemed to show roughly half the increase area of the main pair. Most of that gap came from water lifting its control p99 into the 0.40 bin. With water excluded, the two pairs agree within 1 % on increase area (2,238.6 vs 2,260.2 ha). The old file also listed this pair at 0.30 (F1 0.563) as a side row, and the new main entry matches that row exactly. The `cos_agreement` keys 0.35 and 0.40 are gone because the pair's own threshold is now 0.30.

### Alqueva 2018 mirror control pair (T15 R4/R8), checked with the CLI on a scratch config [OBS]
The config is `T18_control_water/alqueva_ctrl2018.json`: same as Alqueva, with control `S2A_29SNC_20180729_1_L2A → S2A_29SNC_20180818_1_L2A` and no seasonal item. It is **not** committed.
- At 8280ef0: `ValueError: control p99 |delta| = 0.4146 exceeds every threshold in the grid`.
- With the patch: p99 0.3169 (10,891 water px dropped), threshold 0.40, increase 1,091.24 ha, decrease 312.29 ha. This matches T15 R8 exactly. So the rule no longer fails, but this pair still gives a higher threshold than the published one. The pair-choice spread found in T15 is still there, and the patch does not address it.

### Neves-Corvo [OBS]
Neves-Corvo does not set `exclude_water_from_change`, so every number is unchanged: threshold 0.05, increase 326.99 ha, decrease 284.22 ha, robustness identical. The only change is the four new keys, which report no water excluded. The independent check reports `all_match: true`.

### Other checks
- The COS polygons refetched from DGT are identical to the committed ones (183/193 and 230/231 features, same geometry). Only `retrieved_at` changed.
- After a second clean `run` plus `verify_independent` on the committed result, `linux/compare_results.py` reports "every published number reproduced".
- `extra_checks.json` was not rerun. It only reads the threshold, which did not change. The Landsat, S1 and Planetary Computer hosts it needs were not tested here.
- `run_sensitivity.py` writes to `out/`, not to published files, so it was not rerun. Its code uses the same mask, so its b6 (water on/off) variant now switches the control mask too.

## 4. Things to watch
- The patches apply cleanly on 8280ef0. They also apply on top of `T15_bootstrap_fix/0001` (code), checked with `git am -3`. If both T15 output patches and these are wanted, apply both code patches and then rerun `run_robustness.py`, rather than stacking the two output patches, because both rewrite `robustness.json`.
- Anything that quotes the old second-pair numbers (0.40, 1,181 ha, F1 0.346, Jaccard 0.51) is now out of date. A grep of the repo outside JSON found no such quotes [OBS]. The thesis text was not checked or edited (no prose in this task).
- Excluding water is the stated rule for Alqueva [PUB config]. Whether SCL class 6 catches every water pixel (turbid edges, shallow margins) is [UNV].

## Environment
Python 3.13.18, numpy 2.2.2, scipy 1.15.3, rasterio 1.5.0 (GDAL 3.12.1), pyproj 3.8.0, shapely 2.2.0, matplotlib 3.11.0. Earth Search STAC and the DGT OGC API were reachable this time, so the unmodified CLI ran end to end. Robustness logs: `T18_control_water/rob_alq.log`, `rob_nev.log`.
