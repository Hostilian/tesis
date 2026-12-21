# T55 rule: can a free European land-cover map replace the COS 2018 baseline in the frozen M1 detector?

Written 21 Dec 2026, before any T55 score was computed. Only the export of the CLC 2018 raster (EEA MapServer, layer 1) was run before this; no score, no M1 flag count on the new domain.

## Question
M1 (frozen T45 LightGBM, trained on Alqueva only, no retraining) needs a 2018 permanent-crop map to define its scoring domain D: pixels that were not already permanent crop in 2018 (COS 2018 v4 class 2.2.x) and not water (9.x). The M1 features do not use COS. So the only role of the 2018 map is to remove pixels from D.
Question: if the COS 2018 exclusion is replaced by Copernicus CORINE Land Cover 2018 (CLC), do M1's scores against COS 2025 hold?

## Why CLC and not the others
- CLC 2018 has permanent-crop classes 221 vineyards, 222 fruit trees and berry plantations, 223 olive groves, and water classes 511, 512, 521, 522, 523 (mirrors COS 9.x).
- ESA WorldCover (2020, 2021) has only a cropland class and no permanent-crop class, so it cannot do the exclusion. Not run.
- EU crop maps are not on an allowed host here. Not run.

## Data
- CLC 2018 raster: https://image.discomap.eea.europa.eu/arcgis/rest/services/Corine/CLC2018_WM/MapServer (layer 1, "Corine Land Cover 2018 raster"). Exported at native 100 m in EPSG:3035 (script T55_scripts/export_clc.py). Colours checked: 15 (box 2) and 30 (window) distinct RGBA values, all equal to the legend swatches, so the export has no blending. Each 10 m grid pixel takes the class of the 100 m cell that contains its centre (nearest).
- Regions and grids: as in the frozen outputs.
  - Box 2: EPSG:32629, origin (554080, 4205740), 1010 x 1008 px, 10 m. Domain D = T39 box2 `D`. Target = COS 2025 permanent crop (T38 box2 `c25perm`). Flags = T45 box2 `M1_lgbm_F1`.
  - Window (2,977 km2): EPSG:32629, origin (560000, 4250000), 4978 x 5978 px, 10 m. Domain = T47 `D`, restricted to the held-out area HO (T47 `HO`, outside the Alqueva and box 2 pixels). Target = T47 `c25perm`. Flags = T47_ml `M1`.

## Arms and definitions
- COS arm (reference, as published): domain D_COS = the existing domain (T45 / T47). Must reproduce the published values: box 2 M1 COS F1 0.888 (T45), window held-out M1 COS F1 0.8097 (T47_ml_scores.json, all_heldout). If it does not, the scorer is wrong and is fixed before the CLC arm is read.
- CLC arm (test): domain D_CLC = D_COS and not CLC-permanent (221, 222, 223) and not CLC-water (511, 512, 521, 522, 523). M1 flags and the COS 2025 target are unchanged.
- The M1 flags are not re-filtered for the smaller domain. (Flags were made on all joint-valid pixels, so a restriction is exact for pixel counts; patch sizes on the cut edge are not recomputed. Stated in the result.)

## Why this is a restriction, and the limit it puts on the test
Box 2 has no joint-validity mask saved, so pixels that COS 2018 excludes but CLC does not can't be scored correctly there (their validity is unknown). The window does have the joint mask, so a sensitivity run can add them back there (sensitivity S1 below). Box 2 gets no such sensitivity.

## Measures (per arm, per region)
- Pixel P, R, F1, OA, majority-class OA, flagged ha, target ha, on the domain.
- Block bootstrap 95% CI for F1: 2 km blocks, 1,000 replicates, seed 55 (same as T47).
- Domain change: pixels in D_COS removed by CLC, and their share; M1 flags inside the removed pixels (ha); COS 2025 target inside the removed pixels (ha).
- Recall loss: share of COS 2025 new permanent crop that sits in the removed pixels.

## Sensitivity S1 (window only, not decision-relevant)
Domain = joint-valid and not water and not CLC-permanent and not CLC-water, held-out only. This adds the pixels COS 2018 excluded and CLC does not. Reported with the same measures. It is the only test of the full swap on one region.

## Decision rule (fixed now)
Per region, the CLC arm is compared with the COS arm (absolute differences):
- Holds: |dF1| <= 0.03, precision >= 0.90, flagged-ha ratio (CLC / COS) within 0.90 to 1.10.
- Partly: |dF1| <= 0.05 and precision >= 0.85.
- Fails: anything else.
Overall verdict: "usable" if both regions hold; "partly" if one holds and the other is partly; otherwise "fails". The verdict is reported as is, whatever the number. The 0.92 accuracy target is not used in this rule.

## Honest scope
- Only CLC replaces COS 2018. Not WorldCover, not an EU crop map.
- Only COS 2025 is the target (no OSM in this test).
- This tests the exclusion step only. It does not test a new model. M1 is not retrained, not tuned.
- Results are observation-derived results against public maps.
