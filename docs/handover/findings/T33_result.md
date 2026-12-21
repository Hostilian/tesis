# T33: second Alentejo box rerun on the combined fixes (19 Dec 2026)

**Status: done.** The second box from T10 was rerun on the T24 patch series (water-excluded control threshold, COS keyset paging, guarded bootstrap block sizes). I then added T15-style threshold rules and a T06-style block bootstrap of the areas, and ran the same script on Alqueva so the two boxes are scored with identical code.

| Item | Value |
|---|---|
| Repository | https://github.com/Hostilian/tesis |
| Base | `8280ef033b0c95391578a110bb89f0f680596de6` + `T24_combined/0001-0006` applied with `git am` (local HEAD `9e3108820c3e`, tree `20fde078`, the same tree T24 reports) |
| Box | −8.384, 37.907 to −8.270, 37.997 (T10 pre-registered rule, `T10_selection_rule.md` sha256 `2f36edc4…`) |
| Config | `T10_data/alentejo_box2.json` copied unchanged. Config sha256 in the manifest: `fe26e45c…`, the same as T10 |
| Python | 3.12.3 venv with `linux/requirements-linux.hashes.txt` installed with `--require-hashes` (numpy 2.2.2, scipy 1.15.3, rasterio 1.5.0). The lock targets 3.12.5. 3.12.5 was not available here |
| Network | Earth Search STAC and DGT OGC API both reachable live. Nothing was blocked |
| Run ID | `alentejo_box2-20261219T233257Z` |

Labels: **[obs]** observation-derived result (computed from public Sentinel-2 imagery, or by comparing it with the public COS map), **[pub]** public observation (published repo file), **[unv]** unverified.

## 1. Commands and run times

Run from the repo root, in this order (logs in `T33_data/logs/`):

| Step | Command | Time | Exit |
|---|---|---|---|
| run | `python pipeline/run_case_study.py run pipeline/case_studies/alentejo_box2.json` | 19.7 s | 0 |
| COS | `python pipeline/run_case_study.py evaluate-cos pipeline/case_studies/alentejo_box2.json` | 22.2 s | 0 |
| robustness | `python pipeline/run_robustness.py pipeline/case_studies/alentejo_box2.json --alt-before S2B_29SNC_20180823_1_L2A --alt-after S2A_29SNC_20250823_0_L2A --alt-control-before S2A_29SNC_20250803_0_L2A` | 32.8 s | 0 |
| independent | `python pipeline/verify_independent.py pipeline/case_studies/alentejo_box2.json` | 6.7 s | 0, **ALL MATCH** (6 of 6) |
| T15/T06 checks | `REPO=<repo> python -I T33_data/scripts/t33.py alentejo_box2 <out>` (and `alqueva_olive`) | 33.2 s each | 0 |

The robustness step uses the same second-pair items as the published Alqueva robustness command. The box is on the same tile (29SNC) and orbit, so the same rule gives the same scenes.

## 2. What the combined fixes changed for this box [obs]

| Quantity | T10 (8280ef0) | Now (T24 code) |
|---|---|---|
| Control p99 \|ΔNDVI\| | 0.1363 (water included) | **0.1308** (1,832 SCL-water px dropped) |
| Threshold (control_p99) | 0.15 | **0.15** |
| Increase / decrease (patches ≥ 1 ha) | 1,696.80 / 928.17 ha | **1,696.80 / 928.17 ha** |
| Control flagged share at threshold | 0.813 % | 0.726 % |
| COS pixel F1 (P / R) | 0.684 (0.744 / 0.633) | **0.684** (0.744 / 0.633) |
| COS polygon F1 (386 units) | 0.727 | **0.727** |
| Independent check | not run in T10 | **ALL MATCH** |

- **Water fix:** it lowers p99 a little but doesn't cross a grid step, so the threshold and all areas are unchanged. `results.json` differs from T10 only in the control-pair fields (p99, flagged share, control valid pixels) and the run id. `sensitivity.csv` changes only in its control columns.
- **COS paging fix:** not triggered. The box has 418 (COS2018v4) and 461 (COS2025v1) polygons, under the DGT 1,000-feature cap. `reference_cos.json` is identical to T10 except `retrieved_at` and `run_id`.
- **Bootstrap fix:** it now produces the full block-size curve (section 5). T10 ran before this fix existed.

## 3. Threshold robustness, T15 rules [obs]

Same rule names as `T15_threshold_robustness.md`. Every rule now uses the water-excluded control, as the CLI does, and the "w" rows keep the old with-water version. Blocks are 1 km (121 blocks). Bootstrap: 2,000 replicates, seed 1.

| Rule | Second box p99 → threshold | Increase ha | Decrease ha | Pixel F1 | Polygon F1 | Alqueva p99 → threshold |
|---|---|---|---|---|---|---|
| R0 published pair, no water (CLI rule) | 0.1308 → **0.15** | 1,696.80 | 928.17 | 0.684 | 0.727 | 0.2776 → **0.30** |
| R0w published pair, with water | 0.1363 → 0.15 | 1,696.80 | 928.17 | 0.684 | 0.727 | 0.2803 → 0.30 |
| R1a median of LOBO p99s | 0.1311 → 0.15 | 1,696.80 | 928.17 | 0.684 | 0.727 | 0.2788 → 0.30 |
| R1b lowest LOBO p99 | 0.1228 → 0.15 | 1,696.80 | 928.17 | 0.684 | 0.727 | 0.2349 → 0.25 |
| R2b drop blocks with p99 > Q3+3·IQR | 0.1188 → 0.15 | 1,696.80 | 928.17 | 0.684 | 0.727 | 0.1822 → 0.20 |
| R2c drop top 5 % of blocks (7) | 0.1110 → 0.15 | 1,696.80 | 928.17 | 0.684 | 0.727 | 0.1664 → 0.20 |
| R3 median of block p99s | 0.0943 → 0.10 | 1,967.25 | 1,176.87 | 0.684 | 0.597 | 0.0800 → 0.10 |
| R4 2018 mirror pair (07-29 → 08-18), no water | 0.1744 → 0.20 | 1,515.44 | 858.56 | 0.640 | 0.667 | 0.3169 → 0.40 |
| R4w same, with water | 0.1926 → 0.20 | 1,515.44 | 858.56 | 0.640 | 0.667 | 0.4146 → above grid |
| R5 both pairs pooled | 0.1513 → 0.20 | 1,515.44 | 858.56 | 0.640 | 0.667 | 0.3036 → 0.40 |
| R6 max of both pairs | 0.1744 → 0.20 | 1,515.44 | 858.56 | 0.640 | 0.667 | 0.3169 → 0.40 |
| R10 median of block-bootstrap p99 | 0.1300 → 0.15 | 1,696.80 | 928.17 | 0.684 | 0.727 | 0.2740 → 0.30 |

Full rows, with precision, recall and the Alqueva areas, are in `T33_data/T33_<case>_threshold_rules.csv`.

| Stability check | Second box | Alqueva (same script) |
|---|---|---|
| LOBO folds keeping the published threshold | **121 / 121** (p99 0.1228–0.1314) | 120 / 121 (block 23 → 0.25) |
| Top control block, share of control flags | block 102 (row 9, col 3), **19.3 %** | block 23 (row 2, col 1), **49.9 %** |
| COS2025 class under that block's flags | 2.1.1.1 (99.3 %) | 2.1.1.1 (100 %) |
| p99 after dropping the top 1 / 3 / 10 blocks | 0.123 / 0.119 / 0.107 (still 0.15 every time) | 0.235 / 0.185 / 0.156 (0.25 / 0.20 / 0.20) |
| Block-bootstrap p99, 95 % | **0.114–0.157** | 0.169–0.457 |
| Bootstrap replicates that snap to the published threshold | **1,883 / 2,000 (94 %)**, the other 117 snap to 0.20 | 667 / 2,000 (33 %), 229 above the grid |
| 7 eligible control pairs, water excluded (`T33_<case>_control_pair_sweep.csv`) | four give 0.15, three give 0.20 | 0.15 to 0.40 |

Increase area across all rules: second box 1,515–1,967 ha (−11 % to +16 % around 1,697). Alqueva: 1,091–4,183 ha. Within one control pair, single blocks barely move the threshold in either box. The spread comes from which control pair is used, and the second box is much less exposed to that.

Check on the script: for Alqueva it reproduces T15's R4w (0.4146), R8 (0.3169) and every fixed-threshold row, and the T06 area interval to 0.1 ha (section 4).

## 4. Block-bootstrap area interval, T06 method [obs]

Flags are computed once on the full grid. 1 km blocks are drawn with replacement (121 per replicate), with 2,000 replicates and seed 1. "Ratio" rescales each replicate to the full grid area. The pixel bootstrap treats every pixel as independent, for comparison.

| | Point | Block 2.5 % | Block 50 % | Block 97.5 % | Width (% of point) | Ratio 95 % | Pixel 95 % |
|---|---|---|---|---|---|---|---|
| **Second box, increase, t = 0.15** | 1,696.80 | 1,282.1 | 1,696.8 | 2,141.3 | 859 (51 %) | 1,304–2,111 | 1,690–1,705 |
| **Second box, decrease, t = 0.15** | 928.17 | 649.2 | 926.3 | 1,251.5 | 602 (65 %) | 653–1,251 | 923–934 |
| Alqueva, increase, t = 0.30 | 2,260.19 | 1,816.7 | 2,250.6 | 2,707.8 | 891 (39 %) | 1,832–2,679 | 2,252–2,269 |
| Alqueva, decrease, t = 0.30 | 372.39 | 190.8 | 366.0 | 589.7 | 399 (107 %) | 191–590 | 369–376 |

The Alqueva rows match T06 exactly. The pixel-bootstrap decrease lower bound differs by 0.3 ha because this script draws binomially rather than resampling pixels.

The same intervals at the other box's threshold:

| | Increase ha (95 %) | Decrease ha (95 %) |
|---|---|---|
| Second box at 0.30 | 1,025.62 (720.3–1,367.4) | 798.92 (536.6–1,114.9) |
| Alqueva at 0.15 | 3,560.06 (2,968.4–4,151.4) | 567.23 (334.5–828.8) |

As in T06, the block interval is about 50 times wider than the pixel interval. Change comes in whole fields, so neighbouring pixels aren't independent draws. Neighbouring 1 km blocks are correlated too, so these intervals are a lower bound on the sampling spread over the box. They don't measure classification error.

## 5. Second date pair and COS-F1 bootstrap from the CLI (`robustness.json`) [obs]

| | Second box | Alqueva (T24) |
|---|---|---|
| Second pair (2018-08-23 → 2025-08-23, control 2025-08-03 → 08-23): p99 → threshold | 0.1405 → 0.15 | 0.2952 → 0.30 |
| Second pair increase / decrease ha | 1,622.74 / 1,004.52 | 2,238.60 / 374.52 |
| Second pair COS pixel / polygon F1 | 0.693 / 0.727 | 0.563 / 0.438 |
| Jaccard, main vs second pair increase flags | **0.930** | 0.922 |
| Pixel F1 95 % CI, 250 m blocks (units) | 0.648–0.718 (1,521) | 0.537–0.601 (1,327) |
| 500 m | 0.620–0.738 (425) | 0.511–0.622 (386) |
| 1,000 m | 0.591–0.762 (120) | 0.476–0.655 (117) |
| 2,000 m | 0.566–0.775 (36) | 0.440–0.691 (36) |
| Polygon F1 95 % CI (COS2025 units ≥ 50 px) | 0.550–0.867 (386 units) | 0.154–0.595 (147 units) |

Bootstrap: 1,000 iterations, seed 20261126, percentile intervals, as in the published file. The F1 intervals of the two boxes overlap from 500 m blocks upward.

## 6. Comparison with Alqueva at equal thresholds [obs]

T10 found higher COS agreement on the second box (pixel F1 0.684 vs 0.570) and left open whether the lower threshold explained it **[unv in T10]**. With both boxes scored at the same thresholds:

| Threshold | Second box pixel F1 | Alqueva pixel F1 | Second box polygon F1 | Alqueva polygon F1 |
|---|---|---|---|---|
| 0.10 | 0.684 | 0.747 | 0.597 | 0.653 |
| 0.15 | **0.684** | 0.735 | **0.727** | 0.780 |
| 0.20 | 0.640 | 0.698 | 0.667 | 0.684 |
| 0.25 | 0.559 | 0.643 | 0.634 | 0.529 |
| 0.30 | 0.413 | **0.570** | 0.526 | **0.387** |
| 0.40 | 0.200 | 0.344 | 0.194 | 0.222 |

- At every shared threshold, **Alqueva's pixel F1 is higher**. The second box scores higher in T10 only because its control pair picks 0.15 and Alqueva's picks 0.30. That settles the T10 open point: the gain comes from the threshold, not the landscape.
- Polygon F1 is mixed. It is higher on the second box at 0.25 and 0.30, and on Alqueva at 0.10 to 0.20 and at 0.40. Polygon counts are small (16 and 6 true positives at each box's own threshold), so I wouldn't read much into it.
- The adaptive rule behaves differently in the two boxes. The second box's control pair is quiet (p99 0.13), and the threshold holds under every resampling and trimming rule tested. Alqueva's control pair is noisy (p99 0.28), and half its control flags sit in one annual-crop block.
- The two boxes use the same four scenes, so they aren't independent in acquisition conditions (same caveat as T10).

## 7. Deviations and failures

1. **Python patch level:** 3.12.3, not the 3.12.5 in the lock. All 47 locked packages installed hash-verified. Threshold, areas, COS F1 and the independent check all match T10 and the published Alqueva numbers, so I don't think this mattered, but it wasn't tested at 3.12.5.
2. **Dirty flag:** `manifest.json` records commit `9e3108820c3e` (my local `git am` hash) with `case_study_code_dirty: true`. That is because the new config was untracked at run time, the same as in T10. No code was changed. To get a clean manifest, commit the config first and rerun the four CLI steps.
3. **Script reads the CLI's own inputs:** `t33.py` reads item metadata from the freshly written `manifest.json`, and COS from the `reference_cos*.geojson` files that `evaluate-cos` saved. Extra items (the 2018 mirror pair and the sweep pairs) come live from Earth Search. It asserts that the threshold and both areas equal `results.json`, and the COS F1 matches `reference_cos.json` (0.6844).
4. **Rules R2a and R7–R9 from T15** are folded in, not repeated. R2a was degenerate in T15. R7 is now R0, because the CLI excludes water. R8 is now R4, and R9 is now R5.
5. Nothing was pushed. No manifest or results file was edited by hand.

## 8. Files

- `T33_data/cli_outputs/`: the CLI outputs for the second box (`results.json`, `manifest.json`, `reference_cos.json`, `robustness.json`, `independent_check.json`, `sensitivity.csv`, `patches.geojson`, three figures). Not edited.
- `T33_data/patch/0001-Add-alentejo_box2-….patch`: an optional git-am patch on top of the T24 series. It adds the config and all of `docs/case-study/data/alentejo_box2/`, plus the `index.json` change the CLI made, which adds the box to the case list. Checked on a fresh clone: it applies cleanly to an identical tree (`75656a77`). Apply it only if the second box should become a published case.
- `T33_data/T33_alentejo_box2_threshold_rules.csv`, `T33_alqueva_olive_threshold_rules.csv`: one row per rule.
- `T33_data/T33_*_control_pair_sweep.csv`: the 7 eligible control pairs, with p99 with and without water, and the LOBO range.
- `T33_data/T33_*_run.json`: everything above, plus the drop-k curve, the bootstrap counts and the area bootstrap at 0.15 and 0.30.
- `T33_data/scripts/t33.py`, `T33_data/logs/`.
