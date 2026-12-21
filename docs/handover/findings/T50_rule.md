# T50 rule: stress tests for the frozen T45 model M1 (written before any T50 number was computed)

Written 20 Dec 2026, about 17:30 UTC. Inputs looked at before writing: T45_result.md, T45 scripts, file listings, T41 candidate list, T16b rule and sheet header. No M1 output other than what T45 already published.

## Frozen model
- M1 = LightGBM, T45 features F1 (44), T45 hyper-parameters, seed 45, 200,000 training pixels, p > 0.5, then joint-valid, not SCL water, patches >= 1 ha.
- Alqueva: the five T45 fold models (2 km blocks, seed 45, 300 m buffer) give out-of-fold predictions. Box 2: the model trained on all of Alqueva.
- The models are refitted with the T45 code and seed. Check: the refit flags must equal `T45_masks.npz` (alq_M1_lgbm_F1, box2_M1_lgbm_F1). If they differ, the size of the difference is reported and the T50 refit is used.
- Nothing is tuned in T50. Every number below is computed once.

## 1. Date sensitivity (T41 scene pairs)
- Pairs: the 84 T41 main-set pairs (6 dates in 2018 x 14 dates in 2025, PB 05.xx, cloud < 1 %). The May 2025 scene stays fixed.
- Variant A: replace the published pair (pub2018, pub2025) by the pair. This changes d_pub, d_pub_ndmi, pub_ndvi_2018/2025, amp, abs_amp, the joint-valid mask and the water mask. The annual series (T20 scenes) stays.
- Variant B: as A, and also replace the 2018 and 2025 annual scenes by the pair's dates.
- Frozen models only, no refit. Outputs per pair and box: M1 flagged ha in D and in the box, COS and OSM P/R/F1 on D, Jaccard with the published-pair M1 mask.
- Box 2 uses the same dates if their valid share in box 2 is >= 0.95; others are dropped and listed.
- Summary: min / median / max, and the spread next to the T41 threshold-rule spread (published control 0.30 and own-control rule).

## 2. Block bootstrap
- Block sizes 250 m, 500 m, 1 km, 2 km, 4 km. 1,000 replicates, seed 50. Blocks resampled with replacement over the box.
- Options: M1, P2 (T39), tuned 0.12, published 0.30.
- Statistics: flagged ha (in D and in the box), COS and OSM P / R / F1 on D, and the paired difference F1(M1) - F1(P2). 95 % percentile intervals.

## 3. Spatial random-shift null (pre-registered)
- Toroidal shift of each option's flag map (with its valid mask) against the fixed reference (COS 2025 target, OSM target) and the fixed domain D.
- 999 shifts, seed 50, row and column offsets drawn uniformly with both |dy| and |dx| >= 200 px (2 km), so the shifted map is beyond the range of spatial dependence at block scale.
- Statistic: F1 on D. p = (1 + #null >= observed) / 1000. Also reported: the null mean and 99th percentile.
- Second, harder null for the model gain: block-level sign-flip of the per-block F1-relevant gain of M1 over P2 is already in T45; here we add the shift null of the difference F1(M1) - F1(P2), shifting both maps together.

## 4. Feature ablation and importance
- Same folds, buffer, seed, sample and hyper-parameters as M1. Variants: drop one group at a time; single groups; NDVI only; plus S1 (dVH, dVV, dXR from T42, Alqueva only); plus texture (3 x 3 std of NIR 2018/2025 and NDVI 2025, 3 x 3 Sobel magnitude of NDVI 2018/2025); plus both.
- Groups: ANN (annual NDVI/NDMI/BSI, 24), GAIN (annual gains and series summaries, 13), PAIR (published-pair values, 4), SEASON (May 2025 NDVI, amp, abs_amp, 3). Index groups: all NDMI, all BSI.
- Scores: Alqueva CV and box 2 transfer (S1 variants Alqueva only), COS and OSM F1.
- Importance of the frozen model: gain share (T45), mean |SHAP| (LightGBM pred_contrib on 50,000 D pixels, seed 50), and grouped permutation importance on box 2 (drop in COS / OSM F1, 3 repeats, seed 50).
- Other model families on the same design, for the comparison table: logistic regression (standardised features, median imputation, sklearn defaults) and a depth-3 decision tree (min leaf 100). No tuning.

## 5. Label noise
- Box 2 transfer (train all Alqueva), scored against the clean COS and OSM targets.
- Random symmetric flips of training labels at 5, 10, 20, 30 %. Positive-only flips (positives turned negative) at 10, 20, 40 %. Seed 50.
- Boundary noise: drop training pixels within 20 m of a COS 2025 permanent-crop boundary.
- Other label sources: train on OSM labels; train only on pixels where COS and OSM agree.
- Also: share of M1's box 2 false positives against COS that OSM maps as orchard or vineyard, and the reverse.

## 6. Failure analysis
- Alqueva out-of-fold and box 2. Recall on the COS target by: 2025 published-pair NDVI bins (young canopies have low NDVI), T20 first-crossing year (Alqueva), OSM field size, and 2018 state (August 2018 NDVI > 0.5 = green summer crop on pivot land).
- Vineyards: OSM vineyards split into new (COS 2018 < 50 % permanent crop) and older; flagged share, and the median feature values against new orchards.
- False positives by 2018/2025 state.

## 7. T16b readiness
- Look up M1 at the 425 T16b points. Count M1 positives per stratum.
- Check whether the T16b response design (increase / decrease / no change of green cover) can score M1 (new permanent crop).
- Dry run: use COS and OSM at the sample points as stand-in labels, run the Stehman (2014) estimator for M1's user's and producer's accuracy and area, and compare with the census values to see the expected interval widths.

## Reporting
Every result is an observation-derived result against public maps, or labelled as interpretation. No result is dropped. Anything added after this rule is labelled as an addition.
