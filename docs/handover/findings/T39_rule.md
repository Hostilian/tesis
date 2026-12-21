# T39 rule: two-year persistence rule on the full Alqueva box and the second box (written before any T39 feature was read or scored)

Written: 2026-12-20 15:06 UTC. Repo commit: 8280ef033b0c95391578a110bb89f0f680596de6.
Nothing below changes after the first T39 feature array is computed. Any later change goes in T39_result.md under "Deviations".

What I already knew when writing this (not a blind design): T36 (on Alqueva half B, R3b = min(g2024, g2025) > 0.08 gave COS P/R/F1 0.802/0.696/0.745 vs R2 d_pub > 0.12 at 0.732/0.724/0.728; swap-tuned value 0.05), T38 (box 2: OSM vs patches at 0.15, 0 OSM vineyards, 84 pre-2018 OSM orchards, 27 missed new orchards flagged as decrease), T10/T33 (box 2 control_p99 threshold 0.15). I have not computed annual NDVI for box 2 before writing this.

## Rule under test (fixed, not re-tuned)
- **P2 (two-year persistence):** flag a pixel if g(2024) > 0.08 AND g(2025) > 0.08, where g(y) = NDVI(T20 August scene of year y) - NDVI(T20 2018 scene, S2B_29SNC_20180813_0_L2A). Threshold 0.08 is the T36 value tuned on Alqueva half A; it is transferred unchanged to box 2.
- Scenes: the eight T20 rule scenes (T20_data/T20_run.json). Both boxes lie in tile 29SNC, relative orbit 037, so the same items apply. A pixel missing (invalid SCL) on 2018, 2024 or 2025 is "not flagged".

## Comparators (fixed)
- **C1 (published rule):** d_pub > box's own control_p99 threshold (Alqueva 0.30, box 2 0.15). d_pub = NDVI(2025-08-21) - NDVI(2018-08-18).
- **C2 (tuned single pair):** d_pub > 0.12 (T36 R2, tuned on Alqueva half A), transferred unchanged.
- **Sensitivity only (not part of the decision):** P2 at 0.05 (T36 swap value); a sweep of t = 0.02-0.40 step 0.01 for both P2 and d_pub, reported as curves.

## Post-processing (all rules, same as T36 and the published run)
Valid SCL classes 4, 5, 6 (repo `valid_scl`). Flags only where jointly valid on the published pair, never on pixels that are SCL water (6) on either published date; then 8-connected patches >= 100 px (1 ha) kept (repo `keep_patches_ge`). Check: C1 must reproduce the published increase mask for Alqueva (ndvi_mask.npz `inc`) and the T38 box-2 increase mask at 0.15 within a few pixels.

## Domain and targets
- Domain D (per box): jointly valid on the published pair, not COS 2018 v4 permanent crop (2.2.x), not COS 2018 water (9.x). Same as reference_cos.json / T34 / T36.
- Target COS: COS 2025 v1 permanent crop (2.2.x). Target OSM: OSM landuse orchard or vineyard (Alqueva: T34 snapshot; box 2: T38 snapshot, Overture 2026-12-16.0).
- Alqueva is scored (a) on the full box and (b) on T36 half B only, because half A was used to tune 0.08 and 0.12. Box 2 is fully out of sample.

## Scores
1. Pixel P / R / F1 vs COS and vs OSM on D.
2. New OSM fields (orchard/vineyard, >= 1 ha in box, < 50% COS 2018 permanent crop): detected (>= 50% of pixels flagged) / partly (10-50%) / missed (< 10%); share of new-field area flagged.
3. False-flag controls (flagged share of pixels; none counted in the pixel scores beyond what D already includes):
   a. OSM farmland not under OSM orchard/vineyard, inside D;
   b. COS annual crop stable: COS 2018 2.1.x and COS 2025 2.1.x, inside D;
   c. Vineyards: OSM vineyard fields (all valid pixels; Alqueva only, box 2 has none) and COS vineyard 2.2.1 in both 2018 and 2025 (all valid pixels, outside D);
   d. Orchards that existed before 2018: OSM orchard/vineyard fields with version 1 and last edit before 2018-08-18 (all valid pixels; share flagged and fields >= 50%), and COS permanent crop 2.2.x in both 2018 and 2025 (all valid pixels, outside D).
4. Uncertainty: 1 km block bootstrap (100 x 100 px blocks over D), 1,000 replicates, seed 39: 95% intervals for F1, for precision, and for P2 minus C2 and P2 minus C1 differences in F1 and precision.

## Decision rule (fixed here)
In box 2 (the out-of-sample test), P2 "holds up" only if all of:
 (i) precision of P2 is above C2 against both COS and OSM, with the 95% interval of the precision difference above 0;
 (ii) F1 of P2 is not worse than C2 by more than 0.03 against both targets (lower end of the 95% interval of F1(P2) - F1(C2) >= -0.03);
 (iii) P2's false-flag shares on farmland (3a), stable annual crop (3b) and pre-2018 COS permanent crop (3d, COS part) are each no higher than C2's.
Otherwise it is reported as "does not carry over", whatever the point estimates. The same test is reported for Alqueva half B and the full box as a consistency check, not as evidence.
