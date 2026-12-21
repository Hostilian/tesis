# T25 scene and trajectory rule, Neves-Corvo (written before any catalogue query or imagery read)

Written: 2026-12-19 ~23:30 UTC. Repo commit: 8280ef033b0c95391578a110bb89f0f680596de6.
Mirrors T20_selection_rule.md (Alqueva). Nothing below was changed after scenes were listed or read.

## Scene rule (one scene per year, 2018-2025)
1. Catalogue: Earth Search v1, collection sentinel-2-l2a, MGRS tile 29SNB, relative orbit 037.
2. Window: 25 July to 5 September of the year (three weeks either side of 15 August).
3. If one acquisition has more than one item (e.g. _0_ and reprocessed _1_), keep the highest processing
   baseline; if equal, the higher item version number.
4. Candidate filter A: scene cloud cover (eo:cloud_cover) < 1 %, and share of valid SCL pixels (classes 4, 5, 6)
   inside the Neves-Corvo box (repo grid, neves_corvo_mine.json bbox) >= 0.95.
5. Pick the candidate closest to 15 August; tie -> earlier date.
6. If none passes A: filter B = cloud < 10 % and box valid share >= 0.95, then step 5.
   If none passes B, the year is missing (no further relaxing).
7. Check: the published ends are S2A_29SNB_20180818_1_L2A and S2C_29SNB_20250821_0_L2A. If the rule picks
   other items, report it; the main series still uses the rule's picks and the published ends run as a sensitivity.

## Processing
- Repo functions only (fetch_items/open_catalog, reference_grid, item_metadata, load_observation with index 'bsi');
  same 10 m grid as the published run (grid from the published 2018 before item). Invalid pixels -> NaN.
- Water is not excluded (as in the published Neves config).

## Deltas, raw and median-centred
- For each year y in 2019-2025: pixel delta d_y = BSI(y) - BSI(2018 rule scene) on pixels valid on both dates.
- Scene shift m_y = median of d_y over all joint-valid pixels in the box (same as the pipeline's raw_delta_median).
- Patch raw delta R(y) = median of d_y over the patch's joint-valid pixels; missing if < 50 % of patch pixels valid.
- Patch centred delta C(y) = R(y) - m_y.
- Threshold t = 0.05 (published Neves threshold, control_p99). The published 2018-2025 main pair is centred.

## Patches
- All published patches in docs/case-study/data/neves_corvo_mine/patches.geojson (increase and decrease).
- Increase patch crosses in y if delta(y) > t; decrease patch crosses if delta(y) < -t.

## First-crossing year and trajectory classes (computed separately for raw and centred)
- First crossing: first y in 2019-2025 that crosses. Missing years skipped.
- Classes (exclusive, in order): never; 2025 only; persistent (crosses before 2025 and every later non-missing
  year also crosses); intermittent (crosses before 2025, at least one later year does not; flag if 2025 does not).

## COS check
- Each patch: COS 2018v4 and COS 2025v1 level-4 class with the largest area overlap, plus the share of the patch
  inside COS 1.6.* (mining) in each year (repo clipped copies reference_cos2018v4/2025v1.geojson).
- Groups by dominant class: "mining in 2018 and 2025" (1.6.* both), "new mining by 2025" (1.6.* in 2025 only),
  "not mining in 2025".
- Report cross-tabs of first-crossing year and trajectory class against these groups, raw and centred.

## Scene-wide shift (T21 note)
- Report m_y for each year (the 2018->2025 value should be close to T21's -0.0540 if the rule picks the published ends),
  also its median over COS open land (not 1.*, not 5.*), to show when the shift built up.
