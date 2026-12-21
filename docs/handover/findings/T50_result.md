# T50_result: stress tests for the frozen LightGBM model M1 (T45)

- **Status:** done, 20 Dec 2026 (UTC). The tests were fixed in `T50_rule.md` (sha256 `85ca2aca…fdf1e6`) before any T50 number was computed. One test was added afterwards (A1, section 9) and is labelled as an addition.
- **Commit:** Hostilian/tesis `8280ef033b0c95391578a110bb89f0f680596de6`, clean clone, read-only.
- **Environment:** Python 3.13.18, lightgbm 4.7.0, scikit-learn 1.10.0, numpy 2.5.5, scipy 1.18.1, rasterio 1.5.2 (same pins as T45; full list in `T50_data/pip_freeze.txt`). 4 CPU cores, no GPU.
- **Frozen model check:** M1 was refitted with the T45 code and seed. The flags differ from `T45_masks.npz` by **0 pixels** in both boxes, and the probabilities (×1000) by 0. The six model files are in `T50_data/models/` with hashes (`M1_all.txt` sha256 `e0aec65f…`). Nothing was tuned in T50.
- **Commands** (work dir with `out/` holding the T45 band stacks from `t45_fetch.py`):
  ```
  python -I -W ignore T50_scripts/t50_fit.py <repo> out              # 73 s, refit + check
  python -I T50_scripts/t50_fetch_dates.py <repo> out                # ~90 s, 20 T41 scenes x 2 boxes
  python -I -W ignore T50_scripts/t50_dates.py <repo> out            # 3,190 s
  python -I -W ignore T50_scripts/t50_boot_null.py <repo> out        # ~4 min
  python -I -W ignore T50_scripts/t50_ablation.py <repo> out         # 1,124 s
  python -I -W ignore T50_scripts/t50_noise.py <repo> out            # 109 s
  python -I -W ignore T50_scripts/t50_failure.py <repo> out          # ~30 s
  python -I -W ignore T50_scripts/t50_add_fulldomain.py <repo> out   # 79 s (addition A1)
  ```
  `T50_scripts/common.py` runs the T45 definitions unchanged (features, post-processing, scoring), so the features are the T45 code byte for byte. Do not run two LightGBM jobs at once on 4 cores: they starve each other.

Labels: **[obs]** = observation-derived result, scored against public maps (COS, OSM). **[unv]** = interpretation, not checked. Agreement with COS or OSM is not accuracy. The design-based sample (T16b) is still unlabelled.

## Short answer

| Test | Result [obs] |
|---|---|
| 1. Dates (84 pairs Alqueva, 70 box 2) | Mapped new area moves by about **−1 % to +1 %** in Alqueva and **−3 % to +3 %** in box 2. COS F1 stays at **0.927–0.933** (Alqueva) and **0.878–0.904** (box 2). The threshold rule on the same 84 pairs gave 5 to 3,055 ha (T41). |
| 2. Block bootstrap, 250 m to 4 km | Box 2 COS F1 interval widens from 0.867–0.905 (250 m) to 0.803–0.939 (2 km). The M1 − P2 gain stays above zero at every block size: lowest lower bound +0.095 (COS) and +0.074 (OSM). |
| 3. Random-shift null | Observed F1 is far above all 999 shifted maps for every option (p = 0.001, the floor). The M1 − P2 gain (box 2: +0.18 COS) is far above its null (max +0.04), p = 0.001. A weak test; the bootstrap is the main statement. |
| 4. Inputs | The annual August series carries the model. Removing it drops box 2 COS F1 from 0.888 to 0.794. **Sentinel-1 radar and texture add nothing** (CV F1 +0.002 to +0.004, box 2 −0.009 for texture). The two-date pair alone gives 0.760. |
| 5. Label noise | Robust to random noise (20 % flipped labels: box 2 COS F1 0.807). Sensitive to **missing positives**: if 20 % of new orchards are absent from the labels, F1 falls to 0.759 and the area to 1,081 ha. |
| 6. Failures | Young canopies (2025 NDVI < 0.3) and fields green in August 2018 are the misses. **New vineyards are almost never found** (1 of 6 fields). |
| 7. T16b sample | **Not ready to score M1 as it stands.** The sheet asks about green-cover change, not new tree crop. One extra column fixes it (`T50_data/T16b_labelling_sheet_with_tree_crop_column.csv`). The sample itself is fine: a dry run gives M1 producer's accuracy ±0.05 and user's accuracy ±0.09. |
| A1 (addition) | **M1 needs a 2018 permanent-crop map.** Over the whole Alqueva box, 44 % of its flags (1,690 of 3,876 ha) fall on land COS already mapped as permanent crop in 2018. Box-wide precision is 0.55 (Alqueva) and 0.80 (box 2). Training with existing orchards as negatives lifts precision to 0.86 / 0.96 but cuts recall to 0.60 / 0.69. |

## 1. Date sensitivity across the T41 scene pairs [obs]

Frozen models, no refit. Alqueva uses the five out-of-fold models; box 2 the model trained on all of Alqueva. Variant A swaps the published pair. Variant B also swaps the 2018 and 2025 annual scenes. Box 2 drops 12 Sep 2018 (valid share 0.937 < 0.95, as pre-registered), so it has 5 × 14 = 70 pairs.

| Box, variant | Pairs | New area in D, ha (min / median / max) | COS F1 | OSM F1 | COS P | COS R | Jaccard with published-pair map |
|---|---|---|---|---|---|---|---|
| Alqueva, A | 84 | 2,161 / 2,181 / 2,210 | 0.927 / 0.931 / 0.933 | 0.864 / 0.872 / 0.875 | 0.963–0.978 | 0.885–0.898 | 0.92–1.00 (median 0.95) |
| Alqueva, B | 84 | 2,160 / 2,195 / 2,279 | 0.920 / 0.929 / 0.937 | 0.857 / 0.869 / 0.874 | 0.940–0.977 | 0.885–0.902 | 0.88–0.96 |
| Box 2, A | 70 | 1,458 / 1,500 / 1,551 | 0.878 / 0.895 / 0.904 | 0.772 / 0.787 / 0.797 | 0.942–0.957 | 0.816–0.863 | 0.95–1.00 (median 0.96) |
| Box 2, B | 70 | 1,460 / 1,514 / 1,567 | 0.875 / 0.894 / 0.905 | 0.769 / 0.786 / 0.798 | 0.931–0.955 | 0.814–0.867 | 0.93–0.97 |

- The published pair sits at the 64th percentile of area and the 86th of COS F1 in Alqueva (variant A). In box 2 it sits at the 27th and 33rd. It is not a favourable pick in the transfer box.
- The early-July dates, which wreck the calibrated threshold (T41: 47–135 ha, F1 0.02–0.04), do not hurt M1. The worst Alqueva pair still scores COS F1 0.927.
- For comparison (T41, Alqueva): the threshold rule gave 5 to 3,055 ha with its own control pair, and 1,722 to 2,753 ha at a fixed 0.30. Its F1 ranged from 0.003 to 0.667. The threshold areas are increase over the whole box and M1's are new permanent crop in D, so compare the relative spreads, not the hectares.
- These are 154 dependent runs (shared scenes, one tile, one orbit). They show the spread across date choices. They are not a confidence interval.
- Files: `T50_data/T50_dates.csv` (one row per pair and variant), `T50_dates_summary.json`.

## 2. Block bootstrap at five block sizes [obs]

1,000 replicates, seed 50, blocks resampled over the whole box. F1 on D. Area = flagged ha in D.

| Box | Block | Blocks | M1 area in D, ha (95 % CI) | M1 COS F1 | M1 OSM F1 | P2 COS F1 | M1 − P2, COS | M1 − P2, OSM |
|---|---|---|---|---|---|---|---|---|
| Alqueva (CV) | 250 m | 1,681 | 2,186 (2,026–2,373) | 0.921–0.942 | 0.856–0.888 | 0.724–0.778 | +0.156 to +0.207 | +0.120 to +0.170 |
| | 500 m | 441 | (1,858–2,513) | 0.914–0.948 | 0.845–0.893 | 0.704–0.794 | +0.144 to +0.223 | +0.102 to +0.186 |
| | 1 km | 121 | (1,700–2,747) | 0.900–0.955 | 0.832–0.903 | 0.671–0.816 | +0.120 to +0.256 | +0.088 to +0.209 |
| | 2 km | 36 | (1,419–2,965) | 0.904–0.956 | 0.827–0.910 | 0.663–0.825 | +0.109 to +0.265 | +0.083 to +0.219 |
| | 4 km | 9 | (1,287–3,212) | 0.894–0.963 | 0.836–0.921 | 0.677–0.853 | +0.095 to +0.255 | +0.074 to +0.207 |
| Box 2 (transfer) | 250 m | 1,681 | 1,474 (1,333–1,616) | 0.867–0.905 | 0.754–0.811 | 0.672–0.742 | +0.152 to +0.210 | +0.107 to +0.166 |
| | 500 m | 441 | (1,220–1,729) | 0.857–0.913 | 0.734–0.828 | 0.647–0.754 | +0.140 to +0.231 | +0.096 to +0.185 |
| | 1 km | 121 | (1,084–1,884) | 0.839–0.927 | 0.707–0.847 | 0.611–0.782 | +0.125 to +0.257 | +0.086 to +0.208 |
| | 2 km | 36 | (846–2,084) | 0.803–0.939 | 0.628–0.872 | 0.569–0.795 | +0.124 to +0.273 | +0.082 to +0.218 |
| | 4 km | 9 | (999–2,024) | 0.822–0.951 | 0.624–0.879 | 0.596–0.821 | +0.120 to +0.233 | +0.077 to +0.190 |

- The intervals widen up to 2 km and do not level off. With 9 blocks of 4 km the percentile interval is unreliable (it is narrower than at 2 km in box 2). For the paper, 1 km (as in T45) with the 2 km row as a check is the defensible choice.
- The gain over P2 never touches zero at any block size, against either reference.
- The 1 km F1 intervals here (121 blocks over the box) differ slightly from T45's (117 blocks over D). Both are reported; neither is wrong.
- File: `T50_data/T50_bootstrap.csv` (also precision, recall, box-wide area, and the 0.12 and 0.30 rules).

## 3. Toroidal random-shift null [obs]

999 shifts, both offsets at least 2 km, seed 50. Each option's map was shifted against fixed COS / OSM targets and the fixed domain D.

| Box, reference | M1 observed F1 / null mean / null max | P2 observed / null max | M1 − P2 observed / null max | p (all) |
|---|---|---|---|---|
| Alqueva, COS | 0.932 / 0.345 / 0.471 | 0.751 / 0.484 | +0.181 / +0.084 | 0.001 |
| Alqueva, OSM | 0.871 / 0.319 / 0.427 | 0.727 / 0.436 | +0.144 / +0.074 | 0.001 |
| Box 2, COS | 0.888 / 0.143 / 0.232 | 0.706 / 0.257 | +0.182 / +0.044 | 0.001 |
| Box 2, OSM | 0.783 / 0.148 / 0.257 | 0.645 / 0.251 | +0.138 / +0.053 | 0.001 |

- p = 0.001 is the smallest value 999 shifts can give. No shift came close.
- This null only asks whether the map lines up with the reference better than a displaced copy of itself. Every option passes it, including the 0.30 rule. It shows the maps are not artefacts of flag rate or patch shape. It does not show accuracy. The paired bootstrap of M1 − P2 (section 2) is the stronger statement. Together with T45's sign-flip test (p ≈ 0.0001), the paper can report a small p-value honestly, as long as it says which null was tested.
- File: `T50_data/T50_null.json`.

## 4. Which inputs matter [obs]

Same folds, buffer, seed, sample and hyper-parameters as M1. Alqueva = 5-fold spatial CV. Box 2 = transfer.

| Variant | Features | Alqueva COS F1 | Alqueva OSM F1 | Box 2 COS P / R / F1 | Box 2 OSM F1 |
|---|---|---|---|---|---|
| **M1 (all 44)** | 44 | **0.932** | **0.871** | **0.955 / 0.829 / 0.888** | **0.783** |
| without annual series (ANN) | 20 | 0.927 | 0.867 | 0.936 / 0.690 / 0.794 | 0.698 |
| without gains and summaries (GAIN) | 31 | 0.926 | 0.866 | 0.952 / 0.854 / 0.900 | 0.799 |
| without published pair (PAIR) | 40 | 0.930 | 0.869 | 0.952 / 0.828 / 0.886 | 0.780 |
| without May–August swing (SEASON) | 41 | 0.913 | 0.859 | 0.938 / 0.824 / 0.877 | 0.778 |
| without NDMI | 35 | 0.930 | 0.868 | 0.949 / 0.803 / 0.870 | 0.765 |
| without BSI | 36 | 0.932 | 0.872 | 0.952 / 0.827 / 0.885 | 0.781 |
| pair only | 4 | 0.794 | 0.764 | 0.882 / 0.667 / 0.760 | 0.698 |
| pair + May swing | 7 | 0.862 | 0.808 | 0.842 / 0.678 / 0.751 | 0.677 |
| annual series + gains only | 37 | 0.910 | 0.856 | 0.935 / 0.821 / 0.874 | 0.772 |
| NDVI only | 27 | 0.927 | 0.868 | 0.947 / 0.765 / 0.846 | 0.757 |
| + texture (5) | 49 | 0.935 | 0.874 | 0.955 / 0.814 / 0.879 | 0.772 |
| + Sentinel-1 (dVH, dVV, dXR) | 47 | 0.934 | 0.872 | no S1 stack for box 2 | |
| + Sentinel-1 + texture | 52 | 0.935 | 0.874 | no S1 stack for box 2 | |
| Logistic regression (all 44) | 44 | 0.889 | 0.839 | 0.865 / 0.777 / 0.818 | 0.748 |
| Decision tree, depth 3 (all 44) | 44 | 0.812 | 0.793 | 0.708 / 0.614 / 0.657 | 0.576 |

- **The annual August series is what transfers.** Inside Alqueva, dropping it costs little (0.932 → 0.927) because the gains still carry the trend. In box 2 it costs 0.09 F1, almost all in recall. Grouped permutation on box 2 agrees: shuffling the annual series drops COS F1 by 0.28, the gains by 0.09, the May swing by 0.09, the published pair by 0.015.
- **Sentinel-1 and texture do not help.** Gains of +0.002 to +0.004 F1 in CV are inside fold noise, and texture slightly lowers the box 2 score. This repeats T42 (radar) and T36 (texture) with the model.
- **Dropping the derived gains slightly improves box 2** (0.900 vs 0.888). The gains are differences of the annual values, so they are redundant. This is not a reason to change M1 after the fact; the paper can mention that a leaner model does as well.
- **Mean |SHAP|** (50,000 D pixels): NDVI slope 14 %, |May–Aug swing| 10 %, signed swing 5 %, NDMI 2023 5 %, NDVI 2020 4 %, NDMI 2024 4 %, d_pub 3.6 %. By group in box 2: annual series 42 %, gains 32 %, May swing 17 %, pair 9 %. NDVI features 71 %, NDMI 17 %, BSI 12 %.
- **Other model families:** random forest matches LightGBM (T45: 0.892 box 2). Logistic regression on the same inputs reaches 0.818 in box 2, still above every threshold rule (best 0.706). A depth-3 tree, the most readable model, reaches only 0.657. Its first split is NDVI slope ≤ 0.014 per year, then the May–August swing.
- Files: `T50_data/T50_ablation.csv`, `T50_importance.json` (gain shares, SHAP per feature and group, permutation drops, the tree's rules).

## 5. Label noise [obs]

Train on all of Alqueva with perturbed labels, apply to box 2, score against the clean maps.

| Training labels | COS P / R / F1 | OSM F1 | New area in D, ha |
|---|---|---|---|
| Clean COS (= M1) | 0.955 / 0.829 / 0.888 | 0.783 | 1,474 |
| 5 % flipped at random | 0.949 / 0.779 / 0.856 | 0.755 | 1,394 |
| 10 % flipped | 0.948 / 0.769 / 0.849 | 0.746 | 1,376 |
| 20 % flipped | 0.941 / 0.707 / 0.807 | 0.712 | 1,275 |
| 30 % flipped | 0.943 / 0.715 / 0.814 | 0.723 | 1,287 |
| 10 % of positives removed | 0.969 / 0.687 / 0.804 | 0.707 | 1,203 |
| 20 % of positives removed | 0.976 / 0.621 / 0.759 | 0.669 | 1,081 |
| 40 % of positives removed | 0.994 / 0.450 / 0.619 | 0.556 | 768 |
| Without pixels within 20 m of a COS edge | 0.950 / 0.820 / 0.880 | 0.771 | 1,466 |
| OSM labels instead of COS | 0.906 / 0.577 / 0.705 | 0.665 | 1,081 |
| Only where COS and OSM agree | 0.965 / 0.746 / 0.842 | 0.761 | 1,314 |

- **Precision is robust to every kind of noise** (0.91–0.99). Noise costs recall, so the model under-maps rather than over-maps.
- **Random noise costs little** up to 10 %. Edge noise costs nothing (6.6 % of D lies within 20 m of a COS edge).
- **Missing positives hurt most.** COS has a 0.5 ha minimum mapping unit and maps young orchards late. Any new orchard COS 2025 misses teaches the model "not new", and the model's area estimate drops with it. If anything, the M1 area is an underestimate for this reason [unv].
- **OSM is a worse training source** (it is incomplete: positives are missing), which supports training on COS and scoring on OSM.
- **Where M1 and COS disagree in box 2:** of M1's 6,621 false-positive pixels against COS, only 1.6 % are OSM orchard or vineyard, so those are mostly real errors. Of its 28,971 misses against COS, 54 % are not OSM orchards either. Of its false positives against OSM, 77 % are COS positives, so most of the OSM "errors" are OSM gaps.
- Files: `T50_data/T50_noise.csv`, `T50_noise.json`.

## 6. Failure analysis [obs]

**Young canopies.** Recall on COS new permanent crop by 2025 NDVI (published pair):

| 2025 NDVI | Alqueva px | Alqueva recall M1 / 0.12 | Box 2 px | Box 2 recall M1 / 0.12 |
|---|---|---|---|---|
| < 0.2 | 28,518 | 0.62 / 0.00 | 4,775 | 0.10 / 0.00 |
| 0.2–0.3 | 22,019 | 0.61 / 0.25 | 12,588 | 0.46 / 0.13 |
| 0.3–0.4 | 27,761 | 0.90 / 0.76 | 29,492 | 0.73 / 0.57 |
| 0.4–0.5 | 56,649 | 0.97 / 0.92 | 64,294 | 0.88 / 0.69 |
| ≥ 0.5 | 102,911 | 0.98–0.99 / 0.88–0.90 | 58,618 | 0.96–0.98 / 0.84–0.87 |

- Below NDVI 0.3 the model finds 60 % in Alqueva but only 10–46 % in box 2. Young orchards are the main transfer loss. The thresholds find almost none.
- OSM new orchards with field median 2025 NDVI < 0.35: Alqueva 12 of 18 detected (≥ 50 % flagged), box 2 **0 of 4**.
- Misses have median 2025 NDVI 0.22 (Alqueva) and 0.35 (box 2), against 0.49 and 0.48 for hits. Their NDVI slope is near zero (0.003 and −0.018 per year), against 0.045 and 0.036 for hits. These are plantings with no visible canopy yet.
- By T20 first-crossing year (Alqueva, inside the published patches): recall 0.97–1.00 for every year 2019–2025. Outside those patches (code 0), recall is 0.82.

**Green land in August 2018 (pivot crops):** recall 0.77 (Alqueva) and 0.62 (box 2), against 0.13 and 0.002 for the 0.12 threshold. 51 % of box 2's misses are on such land.

**Field size (OSM new orchards, ≥ 50 % flagged):** Alqueva < 2 ha 16/18, 2–5 ha 43/46, 5–20 ha 82/83, ≥ 20 ha 22/23. Box 2 26/26, 64/75, 76/88, 9/11. Size is not the problem; canopy is.

**Vineyards (Alqueva; box 2 has none in OSM):** new vineyards 1 of 6 detected, 5 missed (< 10 % flagged). Older vineyards 17 of 48 flagged ≥ 50 %. New vineyards have a 2025 NDVI of 0.43 and a slope of 0.007 per year, against 0.52 and 0.051 for new orchards. Trellised vines stay sparse and do not show the multi-year greening the model relies on. The paper should say the model maps new orchards and olive groves, not vineyards.

**Older orchards outside D:** Alqueva 157 of 298 older OSM orchards are ≥ 50 % flagged; box 2 22 of 163. See A1 (section 9).

**False positives (in D):** Alqueva 5,940 px, 81 % with 2025 NDVI < 0.3, 51 % on OSM farmland, near-zero slope. Box 2 6,621 px, 42 % on OSM farmland, 13 % green in 2018 [obs]. Most look like fallow or recently cleared fields that COS does not yet call permanent crop [unv].

Files: `T50_data/T50_failure.json`, `T50_fields_failure.csv` (per OSM field: M1 and 0.12 flagged share, NDVI, slope, swing).

## 7. Is M1 ready for the T16b accuracy sample? [obs]

- **The response design does not match M1.** T16b asks the labeller for `increase / decrease / no_change` of green cover. M1 predicts "new tree or vine crop since 2018". A new orchard on a former green pivot field is "no change" or "decrease" in green cover but a true positive for M1. Scoring M1 against the current labels would mix two questions.
- **Fix before labelling starts:** add one yes/no column, `new_tree_crop` ("Is this pixel an orchard, olive grove or vineyard in 2025 that was not one in 2018?"). It costs a few seconds per point and does not break the blind design. A copy of the sheet with the column is at `T50_data/T16b_labelling_sheet_with_tree_crop_column.csv`. The original sheet is untouched.
- **M1 at the 425 points:** positive at 62 of 75 increase points, 8 of 75 decrease, 36 of 75 buffer and 27 of 200 rest (133 in all). 277 points lie in D. That is enough to estimate M1's accuracy.
- **Dry run with COS as a stand-in label** (Stehman 2014 ratio estimators, the code in `t50_failure.py`): M1 user's accuracy 0.56 ± 0.09 (census 0.55), producer's accuracy 0.94 ± 0.05 (census 0.89), new-crop area 2,192 ± 406 ha (census 2,379). With OSM: UA 0.50 ± 0.09, PA 0.90 ± 0.07. The estimates land within their intervals. The low user's accuracy is the A1 effect: over the whole box M1 also flags existing orchards.
- **Recommended scoring domain:** report M1's sample accuracy both over D (points that COS 2018 did not map as permanent crop) and over the whole box. Only the second one matches how a user without a 2018 map would see it.
- File: `T50_data/T50_t16b.json`.

## 8. Which models and rules should the paper show? [unv, recommendation]

The author asked whether the other models and the simple rules belong in the paper. Recommendation: yes, as one comparison table, because the gain only means something next to them.

- **Keep:** the published calibrated threshold (0.30), the tuned threshold (0.12), the two-year persistence rule P2, logistic regression, random forest and LightGBM (M1). This is a ladder from one date pair to the full time series. Box 2 COS F1: 0.414, 0.692, 0.706, 0.818, 0.892, 0.888.
- **Mention in one line, data in the supplement:** the depth-3 tree (0.657, readable but weak), the 50 m context model (T45, no gain), radar and texture (no gain), the fine-grid thresholds 0.28 / 0.2776 (T31).
- **Why this matters for the story:** the simple rules fail in the same place, on new orchards over former green fields and on young canopies, and the step that fixes most of it is using the whole annual series (section 4), not a more complex model. Logistic regression already gets most of the way. That makes the result less dependent on one algorithm, which reviewers will ask about.
- **Not reaching 0.92:** the honest transfer numbers stay at COS F1 0.888 and OSM 0.783, and no test here moves them up without re-tuning. Re-tuning after seeing box 2 would make it no longer a transfer test.

## 9. Addition A1 (not in the rule): does M1 need a 2018 orchard map? [obs]

Added after section 6 showed many flags outside D. Same features, hyper-parameters, folds, buffer, seed and sample size. Only the training domain changes: the whole valid box, with land that was already permanent crop in 2018 as negatives.

| Box | Model | Precision / recall / F1 over the whole box (vs COS new permanent crop) | Same, inside D only | Flagged ha, box / in D | Share of COS both-years permanent crop flagged |
|---|---|---|---|---|---|
| Alqueva (CV) | M1 (trained on D) | 0.551 / 0.894 / 0.682 | 0.973 / 0.894 / 0.932 | 3,876 / 2,186 | 45.5 % |
| | A1 (trained on whole box) | 0.863 / 0.600 / 0.708 | 0.980 / 0.601 / 0.745 | 1,660 / 1,458 | 5.1 % |
| Box 2 (transfer) | M1 | 0.797 / 0.829 / 0.813 | 0.955 / 0.829 / 0.888 | 1,766 / 1,474 | 14.8 % |
| | A1 | 0.957 / 0.692 / 0.803 | 0.980 / 0.692 / 0.811 | 1,227 / 1,199 | 1.5 % |

- **M1's published scores assume that a 2018 permanent-crop map removes existing orchards first.** In Portugal COS 2018 does this. In a new region the method needs an equivalent map (T51 uses USDA CDL 2018 for this, which is correct).
- Without such a map, M1 flags almost half of the existing orchards in Alqueva as "new". Orchards that were young or sparse in 2018 keep greening, and the model was never shown them as negatives.
- A1 learns to reject existing orchards (5 % flagged), but at a large cost in recall. Neither version is a free lunch. A1 was not tuned; with p > 0.5 fixed it is conservative.
- **For the manuscript:** the methods sentence already says the model works on land "that was not orchard or water in 2018". The limitations paragraph should add that this needs a baseline permanent-crop map, and give the whole-box numbers. Its current wording ("orchards planted shortly before 2018 that COS 2018 did not map") is not quite what the 45.5 % measures: that number is the share of land COS **did** map as permanent crop in both years.
- File: `T50_data/T50_add_fulldomain.json`.

## 10. Continuity with the other threads

- **T45 → T50:** every T45 number reproduces exactly from the saved models.
- **T41:** the date result now covers both detectors. The calibrated threshold swings with the date pair; M1 does not.
- **T46 (water, addendum §12):** uses M1 masks inside D, which is correct. Its area (2,132 ha Alqueva) is M1 ∩ COS new permanent crop, so it does not include the flags on existing orchards.
- **T47 (regional window) and T51 (outside Portugal):** both score M1 inside a D built from a 2018 map (COS / CDL). That is consistent with A1. Any wall-to-wall map without a 2018 baseline would need the A1 caveat.
- **T16b:** the manuscript slot says the model map can be re-scored with the Stehman estimator. That is true for the estimator, but the labels need the extra column first (section 7).
- **T42 / T36:** radar and texture add nothing to the model either, as they added nothing to the threshold rules.
- **Manuscript limitation wording:** see section 9.

## Deviations and notes

- Logistic regression used `max_iter=1000` instead of the sklearn default 100 so that it converges. Nothing else differs from the rule.
- A1 is an addition, decided after seeing section 6 results.
- The first ablation run was stopped by me after 20 minutes without output, because it competed for the 4 cores with the date run. It was rerun unchanged once the date run finished. No partial result was used.
- 12 Sep 2018 was dropped from box 2 by the pre-registered valid-share rule.
- No thesis prose was written. Nothing was pushed.

## 11. Follow-up, 21 Dec 2026

- **T16b sheet:** the sheet with the extra column is now the one to label: `T16b_buffer/T16b_labelling_sheet_v2_with_tree_crop.csv`, with instructions in `T16b_buffer/T16b_addendum_tree_crop.md`. The original sheet is unchanged, and `ref_class` still feeds `T16b_estimate.py`. Decided 21 Dec after uE asked to carry on with all open items; easy to reverse because no point is labelled yet.
- **Scorer for the model:** `T50_scripts/t50_score_t16b.py <labelled sheet>`. It scores M1, P2 and the 0.30 map against `new_tree_crop` with the Stehman (2014) ratio estimators (with the finite population correction), over the whole box and over D. Map values at the 425 points are in `T50_data/T50_maps_at_T16b_points.csv`. `--selftest` reproduces the section 7 dry run (M1 UA 0.559, PA 0.938, area 2,192 ha with COS stand-in labels; 0.495 / 0.904 / 2,012 ha with OSM). It passes. A fake fully labelled sheet also ran end to end.
- **Figure:** `T50_dates_figure.png` (script `T50_scripts/plot_t50_dates.py`). Panel A: mapped area for the 84 Alqueva pairs, each detector relative to its own published-pair value. Panel B: pixel F1 against COS. The threshold F1 comes from T41 (repo reference definition, whole box) and the M1 F1 from T50 (domain D), so panel B compares spread, not level. Candidate for manuscript Fig. 3B.
