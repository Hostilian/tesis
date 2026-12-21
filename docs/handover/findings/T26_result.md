# T26: control-pair threshold robustness (Neves-Corvo)

**Status: done.** This repeats T15_threshold_robustness (Alqueva) for `neves_corvo_mine`. It does not change the repo.

- Commit: `8280ef033b0c95391578a110bb89f0f680596de6` (Hostilian/tesis, main). Nothing in the repo was edited.
- Command: `python -I T26_scripts/t26.py <outdir>`. The repo must be cloned at `/tmp/w/repo`, and `t26.py` and `s3_catalog.py` must sit in `/tmp/w/scripts`. Imagery is cached in `/tmp/w/cache/neves_obs.npz`.
- Environment: Python 3.13.18, numpy 2.2.2, scipy 1.15.3, rasterio 1.5.0 (GDAL 3.12.1), pyproj 3.8.0, shapely 2.2.0, pystac 1.16.1, affine 3.0.1.
- Run time: 43 s with the imagery cached. A second clean run gave byte-identical CSVs and identical JSON, apart from the runtime field.
- Data path: as in T05 and T15. Item JSON and COGs come from the public `sentinel-cogs` bucket. Item metadata for the three published items equals `manifest.json`. The one cosmetic difference is that `epsg` comes back as `"EPSG:32629"`. COS comes from the repo's `reference_cos2018v4/2025v1.geojson`.
- Labels: [OBS] observation-derived result, [PUB] published repo file, [UNV] unverified.

## Baseline reproduces
| quantity | this run | published [PUB] |
|---|---|---|
| p99 of the centred control \|Δ\| | 0.049176 | 0.049176 |
| threshold | 0.05 | 0.05 |
| increase / decrease ha | 326.99 / 284.22 | 326.99 / 284.22 |
| raw median of the main Δ | −0.054018 | −0.054018 |
| mine TP px (COS 2025 1.6.x) | 17,299 | 17,299 |
| mine pixel F1 | 0.49300 | 0.49296 |

The F1 differs in the 5th decimal place because the COS raster is a few pixels off, as in T05 and T15. TP is identical.

## How Neves differs from Alqueva (read first)
- The index is BSI and the config grid is {0.03, 0.05, 0.075, 0.10, 0.15, 0.20}. The published p99 of 0.0492 sits **0.0008 below** the 0.05 step. Below 0.05 the next value is 0.03. So any rule that lowers the p99 still gives 0.05, while a rise of under 2 % moves the threshold to 0.075. The test can only fail in one direction [OBS].
- Both the main and the control deltas are median-centred (`center_delta: "median"`). Every rule here re-computes the control median on whatever pixels it keeps. Holding the median at the full-scene value gives the same thresholds (see `T26_run.json` → `lobo.median_held_fixed`) [OBS].
- Scoring follows `robustness.reference_definition("bsi")`. It counts increase flags in patches of at least 1 ha against COS 2025 mines and quarries (1.6.x), within pixels that are valid and covered by both COS layers. This measures how concentrated the flags are in the mapped mine. It is not a detection accuracy [PUB]. Water is not excluded from the change flags, as in the published config.
- Blocks are 1 km × 1 km (100 × 100 px). The grid of 760 × 620 px gives 56 blocks, with partial blocks on the right and bottom edges.

## Results
Every row snaps to the config grid as `cs.resolve_threshold` does. `threshold_fine_grid` in the CSV gives the snap on the 0.01 grid of `run_robustness.py`.

The rules were fixed before any result was seen and are the same set as in T15: R0, R1a/b, R2b/c, R3, R4–R10, and C1/C2. R1c (highest leave-one-out fold) was added because only an upward move can change the threshold here.

| rule | p99 \|Δ\| | threshold | increase ha | decrease ha | mine F1 |
|---|---|---|---|---|---|
| R0 published pair (2025-08-01→08-21) | 0.0492 | 0.05 | 326.99 | 284.22 | 0.493 |
| R1a median of 56 leave-one-block-out p99s | 0.0495 | 0.05 | 326.99 | 284.22 | 0.493 |
| R1b lowest fold (block 38 out) | 0.0441 | 0.05 | 326.99 | 284.22 | 0.493 |
| R1c highest fold (block 2 out) | 0.0497 | 0.05 | 326.99 | 284.22 | 0.493 |
| R2b trim, block p99 > Q3+3·IQR (blocks 38, 39, 46) | 0.0406 | 0.05 | 326.99 | 284.22 | 0.493 |
| R2c trim, top 5 % of blocks by flags (same 3 blocks) | 0.0406 | 0.05 | 326.99 | 284.22 | 0.493 |
| R3 block-median p99 (48 blocks ≥ 5,000 px) | 0.0304 | 0.05 | 326.99 | 284.22 | 0.493 |
| R4 2018 mirror pair (2018-07-29→08-18) | 0.0808 | **0.10** | 85.58 | 15.00 | 0.271 |
| R5 both pairs pooled | 0.0677 | 0.075 | 129.66 | 53.45 | 0.367 |
| R6 max of both pairs | 0.0808 | 0.10 | 85.58 | 15.00 | 0.271 |
| R7 published pair, water excluded | 0.0422 | 0.05 | 326.99 | 284.22 | 0.493 |
| R8 2018 mirror pair, water excluded | 0.0587 | 0.075 | 129.66 | 53.45 | 0.367 |
| R9 both pairs, water excluded | 0.0519 | 0.075 | 129.66 | 53.45 | 0.367 |
| R10 median of block-bootstrap p99 (95 % 0.0387–0.0659) | 0.0483 | 0.05 | 326.99 | 284.22 | 0.493 |
| C1 control not centred (main centred) | 0.0493 | 0.05 | 326.99 | 284.22 | 0.493 |
| C2 nothing centred (raw main and control) | 0.0493 | 0.05 | **81.07** | **2,356.28** | 0.258 |

All rows are [OBS]. Fixed-threshold reference rows for every grid value are in `T26_threshold_rules.csv`.

## What the numbers show
1. **No single block moves the threshold.** All 56 leave-one-block-out folds give 0.05. Fold p99 runs 0.0441–0.0497 [OBS]. This is not the same as Alqueva being robust, where one block (23) moved it. At Neves a fold could only move the threshold upward, and the highest fold still stays under 0.05 by 0.0003 [OBS].
2. **The block bootstrap moves it in 41 % of replicates.** With 2,000 reps (seed 1) and the median re-centred in each replicate, the p99 snaps to 0.05 in 1,178 replicates, 0.075 in 819 and 0.10 in 3. Its 95 % interval is 0.0387–0.0659 [OBS]. At 0.075, increase falls from 327 to 130 ha (−60 %) and decrease from 284 to 53 ha. Mine F1 falls from 0.493 to 0.367 [OBS]. Alqueva gave 35 % of replicates at its published value. Here it is 59 %, but every other replicate lands on a much sparser map.
3. **Most control flags sit inside the mine, the area under study.** At 0.05, 66 % of the published control pair's flagged pixels fall inside COS 2025 class 1.6.x. The three top blocks (38, 39 and 46, south-east) hold 47 % of the flags, and 98–100 % of their flags are COS 1.6.1.1 [OBS]. Block 38 is 78 % SCL water on either control date, and 73 % of its flags are water pixels. Across the whole AOI, 34 % of control flags are SCL water [OBS]. Water bodies inside the mine area, such as tailings or process ponds, would fit this, but that is [UNV]. The "no-change" control pair therefore picks up 20-day activity or water change at the mine itself. Dropping those blocks lowers p99 to 0.0406, but the coarse grid hides the drop. On the 0.01 grid it is still 0.05 [OBS].
4. **The choice of control pair matters more than any block.** `T26_control_pair_sweep.csv` has 7 eligible pairs: orbit 037, cloud < 1 %, baseline 05.xx, ending on 2018-08-18 or 2025-08-21, gap ≤ 25 days. It also has the robustness second-pair control (2025-08-03→08-26), which reproduces the published p99 of 0.0516.
   - The 4 pairs ending 2025-08-21 with gaps of 8, 18, 20 and 10 days give p99 0.043, 0.047, 0.049 and 0.052. That snaps to 0.05, 0.05, 0.05 and 0.075. The 25-day pair gives 0.072, which snaps to 0.075.
   - The 3 pairs ending 2018-08-18 (10, 15 and 20 days) give 0.061–0.098, which snaps to 0.075–0.10.
   - With water excluded, the 2025 pairs give 0.05, except the 25-day pair at 0.075. The 2018 pairs give 0.05–0.075 [OBS].
   - A shorter gap does not reliably give a lower p99. The 10-day 2025 pair (0.052) is higher than the 20-day published pair (0.049) [OBS].
   - Block 38 is the top block in every pair, with 22–39 % of the flags [OBS].
5. **Median centring barely affects the threshold. It does change the map.** The control median is −0.006, so the centred p99 (0.0492) and the uncentred one (0.0493) both give 0.05. The bootstrap without re-centring is almost the same: 1,175 / 823 / 2 replicates [OBS]. The main-pair centring is what matters. Without it, the same 0.05 threshold gives 81 ha of increase and 2,356 ha of decrease, and mine F1 falls to 0.258 [OBS]. This agrees with T21.
6. **Mine F1 cannot pick the rule either.** On the published fine curve, mine F1 peaks at 0.05: 0.493, against 0.465 at 0.04 and 0.455 at 0.06 [PUB, robustness.json]. So the published threshold happens to be the F1 maximum. That makes every rule that raises it look worse, which reflects the reference choice, not proof [OBS for the numbers; interpretation UNV].

## Failures / deviations
- As in T15, the planned R2a fence on flag share was not run. At Alqueva it was degenerate (Q3 = 0), and it is degenerate here for the same reason: most blocks have no flags. R2b and R2c are used in its place, as at Alqueva.
- The block bootstrap uses signed histograms with 1e-4 bins. On the full sample, the histogram p99 is 0.0492, which matches the exact value.
- Earth Search STAC was reachable this session, but the bucket item JSON was used to stay comparable with T05 and T15.

## Files
- `T26_threshold_rules.csv`: one row per rule, with p99, config-grid and fine-grid thresholds, areas, mine precision/recall/F1, blocks dropped and fold counts.
- `T26_control_pair_sweep.csv`: 8 pairs, with p99 centred, uncentred and without water, the thresholds, the top-block share, the leave-one-out range, and main-pair areas and F1 at each pair's threshold.
- `T26_lobo_folds.csv`: one row per block, with fold p99 (re-centred and fixed median), control flags, water share and the block's own p99.
- `T26_run.json`: everything above, plus the baseline check, the drop-k curve, the top-block COS classes, water and mine shares under the flags, and the bootstrap for both pairs.
- `T26_scripts/t26.py`, `T26_scripts/s3_catalog.py` (copied from `sensitivity-T02-T08-T09/scripts/`).
