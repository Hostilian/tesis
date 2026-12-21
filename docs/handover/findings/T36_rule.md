# T36 rule: alternatives to the 0.30 threshold for young orchards (written before any feature was read or scored)

Written: 2026-12-20 ~00:45 UTC. Repo commit: 8280ef033b0c95391578a110bb89f0f680596de6.
Nothing below was changed after the first feature array was computed. Any later change is listed in T36_result.md under "Deviations".

What I already knew when writing this (so it is not a blind design): T34 (F1 vs OSM 0.587, ~40% of new OSM orchards missed, misses are mostly young rows), T05 (COS F1 peaks near threshold 0.11), T20 (new-permanent patches cross +0.30 late, 2022-2025), T31 (threshold 0.28 / exact 0.2776 gives COS pixel F1 0.602 / 0.606).

## Grid, domain, targets
- Grid: published Alqueva grid (EPSG:32629, 1014 x 1012 px, 10 m, origin 584100, 4206040).
- Scoring domain D: pixels jointly valid on the published pair (`ndvi_mask.npz` `joint`), not permanent crop (2.2.x) in COS 2018 v4, not COS 2018 water (class 9). Same domain as `reference_cos.json` and T34. A rule that needs another date treats a pixel with a missing value there as "not flagged"; pixels are never dropped, so every rule is scored on the same D.
- Target COS: COS 2025 v1 permanent crop (2.2.x). Used for tuning and scoring.
- Target OSM: OSM `landuse=orchard` or `vineyard` (T34 snapshot `T34_data/osm_land_use.geojson`, mask `osm_perm` in `T34_masks.npz`). Used for scoring only, never for tuning.
- Labels for the published repo files: COS from the repo's clipped `reference_cos2018v4/2025v1.geojson` (through the T34 masks).

## Spatial split
- 2 km checkerboard on the grid: block (i, j) = (row // 200, col // 200). Tuning half A = (i + j) even, test half B = (i + j) odd.
- All parameters are chosen on A against COS only. All reported scores are on B. Sensitivity: swap A and B (tune on B, score on A).
- No buffer between halves (3x3 / 5x5 windows cross block edges; that leak is small and the same for every rule).

## Post-processing for every rule
- Flags are computed on the whole box, then 8-connected patches of at least 100 px (1 ha) are kept, as in the published run. Published-style water exclusion: pixels that are SCL water (class 6) on either published date are never flagged.

## Inputs (public Sentinel-2 L2A, Earth Search v1 / sentinel-cogs)
- Published pair: S2A_29SNC_20180818_1_L2A, S2C_29SNC_20250821_0_L2A. d_pub = NDVI(2025-08-21) - NDVI(2018-08-18).
- Seasonal date (repo config `seasonal_item`): S2C_29SNC_20250523_0_L2A. amp = NDVI(2025-08-21) - NDVI(2025-05-23).
- Annual series: the eight T20 rule scenes (2018-08-13 ... 2025-08-13, `T20_data/T20_run.json`). g(y) = NDVI(y) - NDVI(2018 rule scene).
- NIR (B08, 10 m) of the published 2025 scene for the row-structure feature.

## Candidate rules (fixed here)
| id | Rule | Parameter |
|---|---|---|
| R0 | d_pub > 0.30 (published) | none. Must reproduce `ndvi_mask.npz` `inc` before patching |
| R1a | d_pub > 0.28 (T31 fine grid) | none |
| R1b | d_pub > 0.2776 (T31 exact control p99) | none |
| R2 | d_pub > t | t tuned on A, grid 0.02-0.40 step 0.01 |
| R3a | sustained annual gain: min(g2024, g2025) > 0.30 | none |
| R3b | min(g2024, g2025) > t | t tuned on A |
| R3c | min(g2023, g2024, g2025) > t (3 years) | t tuned on A |
| R4a | within-year stability: d_pub > 0.30 and abs(amp) <= 0.15 (repo seasonal_amplitude_threshold) | none |
| R4b | d_pub > t and abs(amp) <= 0.15 | t tuned on A |
| R5 | texture gate: d_pub > t and tex25 >= tau, tex25 = 3x3 std of NDVI(2025-08-21) | t in 0.04-0.30 step 0.02, tau in the 0, 10, ..., 90th percentiles of tex25 on A∩D; tuned jointly |
| R6 | row-structure gate: d_pub > t and coh25 >= tau, coh25 = structure-tensor coherence of B08 2025 (Sobel gradients, Gaussian sigma 1.5 px) | as R5 |
| R7 | combined: logistic regression on A∩D (target COS) on standardised [d_pub, min(g2024,g2025), abs(amp), tex25, tex25 - tex18, coh25]; flag if p > p* | p* tuned on A (grid 0.05-0.95 step 0.05). Coefficients reported |

"Tuned" = maximises pixel F1 against COS on A∩D after patch filtering; ties go to the higher threshold.

## Scores on B (all labelled observation-derived result vs public observation)
1. Pixel precision, recall, F1 vs COS and vs OSM on B∩D.
2. Field level, OSM orchard/vineyard fields of at least 1 ha that are "new" (under 50% COS 2018 permanent crop, as in T34) with at least 50% of their pixels in B: share detected (>= 50% of field pixels flagged) and missed (< 10%).
3. Negative controls: (a) flagged share of OSM fields mapped as orchard before Aug 2018 and never edited (T34 "version 1" set, whole box, they lie outside D, so flags are counted on all their valid pixels); (b) flagged share of B∩D pixels in OSM farmland and not in OSM orchard/vineyard; (c) flagged share of OSM vineyards in B.
4. T34 visual stratum C ("missed new" fields with rows visible in 2023) in B: how many each rule now detects.
5. Uncertainty: 1 km block bootstrap over B blocks (100 x 100 px), 1,000 replicates, seed 36: 95% intervals for F1 and for F1(rule) - F1(R2).

## Decision rule (fixed here)
An alternative "helps young orchards" only if, on B, (i) its F1 beats R2 against both COS and OSM with the bootstrap 95% interval of the difference above 0, and (ii) new-field detection rises while the farmland false-flag share (3b) does not more than double relative to R2. Anything else is reported as "no clear gain", whatever the point estimates.
