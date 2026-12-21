# T45 rule: supervised new-orchard model, Alqueva 2018-2025 (written before any T45 feature was read or any model trained)

Written: 2026-12-20 ~15:13 UTC. Repo commit: 8280ef033b0c95391578a110bb89f0f680596de6.
Nothing below changes after the first T45 feature array is computed. Any later change goes in T45_result.md under "Deviations".

What I already knew when writing this (not a blind design): T36 (Alqueva checkerboard: d_pub > 0.30 COS F1 0.556, d_pub > 0.12 0.728, a 6-feature logistic 0.816 on half B but not robust in the swap; stable signals = d_pub up, seasonal amplitude down; 10 m texture adds ~0), T39 rule text (box 2 masks exist), T38 (box 2 OSM; 27 new orchards flagged decrease), T05 (COS F1 peaks near 0.11). The person hopes for accuracy or F1 around 0.92. That number is reported against, never tuned toward.

## Question
Does a supervised model trained on public Sentinel-2 features and public labels (COS, OSM) find new permanent crop (new orchards, olive groves, vineyards) between 2018 and 2025 better than the single-threshold rules, on spatially held-out data and on a second box it never saw?

## Data (public only)
- Sentinel-2 L2A, Earth Search v1 items, COGs on sentinel-cogs, tile 29SNC, read with repo functions (`fetch_items`, `item_metadata`, `reference_grid`, `load_observation` with index "bsi" to get blue, red, nir, swir16; valid SCL 4, 5, 6).
- 11 layers, same items as T36: published pair S2A_29SNC_20180818_1_L2A / S2C_29SNC_20250821_0_L2A, seasonal S2C_29SNC_20250523_0_L2A, eight T20 annual rule scenes 2018-2025 (T20_data/T20_run.json).
- Boxes: Alqueva (published grid 1014 x 1012) and box 2 (T10, grid 1010 x 1008). Box 2 is never used for training, features, thresholds or any choice in the main run.
- Sentinel-1: not used. T42 is testing S1 in its own thread, and no S1 stack exists for box 2.

## Domain and labels
- Domain D per box: jointly valid on the published pair, not COS 2018 v4 permanent crop (2.2.x), not COS 2018 water (9.x). Alqueva D = T36 `D`; box 2 D = T39 `D` (same definition).
- Training and primary target: COS 2025 v1 permanent crop (2.2.x) inside D ("new permanent crop"). Masks: T34_masks.npz `c25perm` (Alqueva), T38_box2_t015_masks.npz `c25perm` (box 2).
- Secondary target, scoring only, never training: OSM landuse orchard or vineyard (`osm_perm` in the same files).

## Features (per pixel; NaN where SCL invalid; models handle NaN natively)
F1 (primary, pixel only, 44 features):
- each of the 8 annual scenes: NDVI, NDMI (nir, swir16), BSI (24)
- annual NDVI gain vs 2018 annual scene, 2019-2025 (7)
- published pair: NDVI 2018, NDVI 2025, d_pub, NDMI change; May 2025 NDVI, amp = NDVI(Aug 2025) - NDVI(May 2025), abs(amp) (7)
- annual NDVI summaries 2018-2025: OLS slope, std, max, min(g2024, g2025), number of years with g > 0.12, year of max NDVI (6)
F2 (sensitivity): F1 plus 5 x 5 (50 m) neighbourhood mean and std of NDVI 2025, d_pub and BSI 2025 (6 more).

## Models (hyper-parameters fixed here, not tuned)
- M1 (primary): LightGBM gradient boosting, 400 trees, learning rate 0.05, 31 leaves, min_child_samples 100, feature_fraction 0.8, bagging_fraction 0.8 (freq 1), lambda_l2 1.0, seed 45.
- M2: scikit-learn RandomForest, 300 trees, min_samples_leaf 20, max_features "sqrt", seed 45.
- Training sample per fit: up to 200,000 pixels drawn at random (seed 45) from the training pixels of D. Unweighted classes.
- Decision threshold: p > 0.5, fixed. Threshold-free AUC and average precision are also reported.
- No CNN or sequence network: T36 showed that 10 m pixels do not resolve the rows, there are only 8 annual time steps, and the run is CPU only. Gradient boosting on the annual series is the temporal model here; F2 is the spatial-context check.

## Post-processing (every model and baseline, as in T36 / T39 / published run)
Flag only where jointly valid on the published pair, never on SCL water (6) on either published date; then 8-connected patches >= 100 px (1 ha) kept (repo `keep_patches_ge`). Flags are assembled on the whole box before the patch filter. Out-of-fold flags for Alqueva are assembled from the model that did not see that pixel's block.

## Spatial cross-validation (Alqueva)
- Blocks: 2 km (200 x 200 px), block id = (row // 200, col // 200).
- 5 folds: blocks assigned by a seeded random permutation (seed 45), dealt round-robin.
- Buffer: training pixels within 300 m (30 px, Chebyshev) of any test-fold block are removed from training for that fold.
- Every pixel of the box gets an out-of-fold prediction (also outside D, for the control classes).

## Baselines (scored on the same pixels with the same post-processing)
- B030: d_pub > 0.30 (published Alqueva rule).
- B012: d_pub > 0.12 (T36 R2; tuned on Alqueva half A, so it has a small in-sample advantage on Alqueva, none on box 2).
- Box 2 only, also B015: d_pub > 0.15 (box 2's own published threshold).
- Majority class ("nothing is new"), for accuracy only.

## Transfer test (box 2)
Train M1 and M2 on all of Alqueva D (same sample size, seed), apply to box 2 unchanged, p > 0.5, same post-processing. Sensitivity: train on box 2, test on Alqueva.

## Scores
1. Pixel precision, recall, F1, accuracy, balanced accuracy on D vs COS (primary) and vs OSM; accuracy of the majority class next to it. AUC and AP of the probability (before post-processing).
2. Per-fold F1 (Alqueva).
3. New OSM fields (>= 1 ha, < 50 % COS 2018 permanent crop): detected (>= 50 % of pixels flagged) / partly (10-50 %) / missed (< 10 %).
4. False-flag controls (share of pixels flagged): OSM farmland not orchard/vineyard in D; pre-2018 OSM orchard fields (version 1, last edit before 2018-08-18; all valid pixels, outside D); COS permanent crop in both 2018 and 2025 (all valid pixels, outside D); OSM vineyards.
5. Uncertainty: 1 km block bootstrap (100 x 100 px blocks over D), 1,000 replicates, seed 45: 95 % intervals for F1, accuracy and for F1(M1) - F1(B012), F1(M1) - F1(B030).
6. One p-value (the person asked for one): paired block sign-flip test of M1 against B012, statistic = sum over 1 km blocks of (correct pixels M1 - correct pixels B012) on D, 10,000 random sign flips, seed 45, one-sided. Smallest reportable p = 1/10,001. Blocks are treated as exchangeable, which spatial autocorrelation between neighbouring blocks weakens; the interval in 5 is the main uncertainty statement.
7. Feature importance of M1 trained on all Alqueva (gain), top 10.

## Decision rule (fixed here)
M1 "beats the thresholds" only if, against both COS and OSM:
 (i) on Alqueva spatial CV, the 95 % interval of F1(M1) - F1(B012) is above 0;
 (ii) on box 2 transfer, the 95 % interval of F1(M1) - F1(B012) is above 0;
 (iii) M1's farmland false-flag share (4) is not more than double B012's in both boxes.
Otherwise it is reported as "no robust gain". Whether F1 or accuracy reaches 0.92 is reported as a plain yes or no and is not part of the decision.
