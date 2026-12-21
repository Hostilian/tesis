# T20 scene and trajectory rule (written before any catalogue query or imagery read)

Written: 2026-12-19 ~22:05 UTC. Repo commit: 8280ef033b0c95391578a110bb89f0f680596de6.
Nothing below was changed after scenes were listed or read.

## Scene rule (one scene per year, 2018-2025)
1. Catalogue: Earth Search v1, collection sentinel-2-l2a, MGRS tile 29SNC, relative orbit 037.
2. Window: 25 July to 5 September of the year (three weeks either side of 15 August).
3. If one acquisition has more than one item (for example a _0_ and a reprocessed _1_ item),
   keep the item with the highest processing baseline; if equal, the higher item version number.
4. Candidate filter A: scene cloud cover (eo:cloud_cover) < 1 %, and share of valid SCL pixels
   (classes 4, 5, 6) inside the Alqueva box (repo grid, alqueva_olive.json bbox) >= 0.95.
5. Pick the candidate closest to 15 August; tie -> earlier date.
6. If no candidate passes A in a year: filter B = cloud < 10 % and box valid share >= 0.95, then step 5.
   If none passes B, the year is reported missing (no further relaxing).
7. Check: the rule should pick S2A_29SNC_20180818_1_L2A and S2C_29SNC_20250821_0_L2A for the end years.
   If it does not, report it; the series still uses the rule's picks.

## Processing
- Repo functions only (reference_grid, read_band, to_reflectance via item_metadata offsets, scl_valid_mask,
  compute_index 'ndvi'); same 10 m grid as the published run. Invalid SCL pixels -> NaN.

## Patches and per-patch statistics
- Patches: the 2018-2025 increase patches in the published patches.geojson (change_class = increase).
- Per patch and year: median NDVI over valid pixels; a patch-year with < 50 % valid pixels is missing.
- Delta(y) = median NDVI(y) - median NDVI(2018 rule scene). Threshold t = 0.30 (published Alqueva threshold).

## First-crossing year
- First year y in 2019-2025 with Delta(y) > t. Missing years are skipped.

## Trajectory classes (exclusive, in this order)
- never: Delta(y) <= t in every year 2019-2025.
- 2025 only: Delta > t only in 2025 (first crossing 2025).
- persistent: crosses in y < 2025 and Delta > t in every later non-missing year.
- intermittent: crosses in y < 2025 and Delta <= t in at least one later year.
- (crossed then lost: crosses before 2025 but Delta(2025) <= t; counted inside intermittent and flagged.)

## COS check
- Each patch gets the COS 2018v4 and COS 2025v1 level-4 class with the largest area overlap
  (repo clipped copies reference_cos2018v4/2025v1.geojson, EPSG:4326 -> EPSG:32629).
- Groups: COS2025 permanent crop (2.2.*) new since 2018 / already permanent in 2018 / other in 2025.
- Report cross-tabs of first-crossing year and trajectory class against these groups.
