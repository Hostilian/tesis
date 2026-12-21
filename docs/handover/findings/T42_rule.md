# T42 rule: does Sentinel-1 backscatter change separate new orchards from annual crops and vineyards? (written before any radar pixel was read)

Written: 2026-12-20 ~15:07 UTC. Repo commit: 8280ef033b0c95391578a110bb89f0f680596de6.
Nothing below is changed after the first Sentinel-1 array is read. Any later change goes in T42_result.md under "Deviations".

What I already knew when writing this (so it is not a blind design): T04 (single-pair S1 change overlaps the NDVI flag above chance, VH better than VV, box median VH log-ratio +1.5 dB), T34 (about 40% of new OSM orchards missed at 0.30, mostly young rows), T36 (tuned NDVI threshold R2 t = 0.12 is the bar to beat; 10 m texture adds nothing; the logistic gain did not hold in the swap), T37 (decreases are mostly annual-crop rotation), T38 (vineyards 9/54 flagged at 0.15). I have not looked at any S1 scene list for the 2018 or 2025 windows below.

## Grid, domain, labels, split (identical to T36)
- Published Alqueva grid (EPSG:32629, 1014 x 1012 px, 10 m). Domain D, halves A/B (2 km checkerboard, A = (row//200 + col//200) even), COS 2018 v4 / 2025 v1 labels from the repo's clipped geojson, OSM snapshot `T34_data/osm_land_use.geojson`, water exclusion (SCL 6 on either published S2 date) and the 1 ha 8-connected patch filter are all taken from T36 unchanged, and the D / A masks must equal `T36_data/T36_masks.npz` with 0 differing pixels.
- Tuning on A against COS 2025 permanent crop (2.2.x) only. All scores on B. Swap (tune on B, score on A) reported.

## Radar data (public observation)
- Microsoft Planetary Computer STAC, collection `sentinel-1-rtc` (gamma0 RTC, linear power), VV and VH.
- Geometry fixed in advance: relative orbit 45, ascending (the T04 pair geometry), so the viewing geometry is the same in both years.
- Same-season windows: every orbit-45 ascending scene that covers the box and was acquired 1 Jul to 15 Sep 2018, and the same for 1 Jul to 15 Sep 2025 (the dry season: low soil moisture, annual crops harvested or bare, close to the August S2 dates).
- Each scene is warped to the grid (bilinear), values <= 0 or nodata set to NaN. Per year and polarisation, the per-pixel temporal **median of linear gamma0** over the window; a pixel needs at least 3 valid scenes in a year, else NaN. No spatial speckle filter (the temporal median is the speckle control).
- Fallback: if a window has fewer than 3 orbit-45 ascending scenes, use all ascending scenes of the orbit with the most scenes in that window in both years, and report it.

## Radar features (dB)
- dVH = 10 log10(VH_2025 / VH_2018); dVV likewise.
- dXR = change of the cross-pol ratio, (VH − VV in dB)_2025 − (VH − VV in dB)_2018 = dVH − dVV.
- Expected direction, fixed now: new orchards have **higher** dVH and dXR than stable annual crops (canopy adds volume scattering). AUCs are computed in that direction only; a value below 0.5 means the radar goes the other way and is reported as such, never flipped.
- Sensitivity only: the same three features from the single T04 pair (2018-08-18 S1B / 2025-08-23 S1A, orbit 45 ascending), unfiltered.

## Part 1: field-level separation on half B
OSM polygons of at least 1 ha (100 px) inside the grid with at least 50% of their pixels in B. Field value = mean of the feature over the field's valid pixels (fields with < 50% valid pixels are dropped).
- NEW_ORCH: OSM `orchard`, under 50% COS 2018 permanent crop (T34 "new" definition, orchards only).
- YOUNG_MISSED: NEW_ORCH fields with under 50% of pixels in the published increase mask (R0).
- ANNUAL: OSM `farmland` (not orchard/vineyard) with at least 50% of pixels COS 2.1.x in both 2018 and 2025 (stable annual crop).
- VINEYARD: OSM `vineyard` (any age).
- Control, reported only: OLD_ORCH = T34 pre-2018 "version 1" orchards.

Metric: AUC (Mann-Whitney) for NEW_ORCH vs ANNUAL, NEW_ORCH vs VINEYARD, YOUNG_MISSED vs ANNUAL, YOUNG_MISSED vs VINEYARD, for dVH, dVV, dXR, and for d_pub (NDVI change, the reference). 95% interval from a field bootstrap (resample fields within each class, 2,000 replicates, seed 42).
Verdict per pair and feature: "separates" if AUC >= 0.70 and the interval's lower bound > 0.5; "weak" if the lower bound > 0.5 but AUC < 0.70; otherwise "no separation". If a class has fewer than 5 fields in B, the whole-box value is reported instead and labelled as not held out.

## Part 2: pixel rules (T36 framework)
Tuned = maximises pixel F1 vs COS 2025 permanent crop on A∩D after water exclusion and patch filter; ties to the higher threshold.
| id | Rule | Parameters |
|---|---|---|
| R2 | d_pub > t (T36 reference) | t in 0.02-0.40 step 0.01 (must give t = 0.12 on A, as T36) |
| S1 | dVH > t | t in −1.0 to 8.0 dB step 0.25 |
| S2 | dXR > t | t in −3.0 to 6.0 dB step 0.25 |
| F1 | AND gate: d_pub > t1 and dVH > t2 | t1 in 0.04-0.30 step 0.02, t2 in −2.0 to 4.0 step 0.5 |
| F2 | OR rule: d_pub > t1 or (dVH > t2 and d_pub > 0.05) | t1 in 0.10-0.40 step 0.02, t2 in 1.0 to 8.0 step 0.5 |
| F3 | logistic regression on standardised [d_pub, dVH, dVV] (trained on A∩D vs COS), flag if p > p* | p* in 0.05-0.95 step 0.05 |

Scores on B, exactly as T36: pixel P/R/F1 vs COS and vs OSM; new OSM orchard/vineyard fields detected (>= 50% flagged) / partly / missed; farmland false-flag share; pre-2018 v1 flagged share; vineyard flagged share; T34 stratum C rows; plus **YOUNG_MISSED fields in B now detected**. 1 km block bootstrap over B, 1,000 replicates, seed 36, for F1 and ΔF1 vs R2.

## Decision rule (fixed here)
1. "Radar separates new orchards from annual crops" if dVH or dXR gets "separates" for NEW_ORCH vs ANNUAL in Part 1. Same wording for vineyards and for YOUNG_MISSED.
2. "Radar adds to NDVI" only if a fusion rule (F1, F2 or F3) meets the T36 rule on B (ΔF1 vs R2 interval above 0 against both COS and OSM; new-field detection up; farmland false-flag share not more than double R2's) **and** the ΔF1 intervals stay above 0 in the swap as well (the lesson of T36's R7). Otherwise "no robust gain", whatever the point estimates.
3. "Radar recovers young orchards" if F2 detects at least 3 more YOUNG_MISSED fields in B than R2 at no more than +5 percentage points farmland false-flag share.
