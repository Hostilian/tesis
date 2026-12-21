# T20_result: annual August NDVI series 2018-2025, Alqueva box

- **Status:** done
- **Commit:** 8280ef033b0c95391578a110bb89f0f680596de6 (Hostilian/tesis, clean clone; nothing in the repo edited)
- **Commands** (from /tmp/t20, repo at /tmp/tesis):
  `python -I T20_scripts/t20.py /tmp/tesis out`, then `python -I T20_scripts/plot_t20.py out`
- **Python:** 3.13.18. numpy 2.5.3, rasterio 1.5.2 (GDAL 3.12.2), pystac-client 0.9.1, pyproj 3.8.0, shapely 2.2.0, matplotlib 3.11.2 (installed unpinned).
- **Run time:** 33.6 s (catalogue + SCL checks 19.3 s, NDVI reads 12.4 s, patch/COS stats the rest); figure about 3 s.
- **Data access:** live Earth Search v1 STAC (earth-search.aws.element84.com) and COGs from sentinel-cogs.s3.us-west-2.amazonaws.com. COS from the repo's clipped copies `reference_cos2018v4.geojson` / `reference_cos2025v1.geojson` (no DGT query).
- **Rule:** T20_selection_rule.md, written before any catalogue query or imagery read and not changed afterwards.

## Files
- `T20_patch_trajectories.csv`: one row per 2018-2025 increase patch (182): yearly patch median NDVI, delta vs 2018, first-crossing year, trajectory class, dominant COS 2018 / 2025 level-4 class and share, COS group.
- `T20_ndvi_series.png`: (a) NDVI per COS group, (b) patch area by first-crossing year, (c) per-pixel first-crossing year map.
- `T20_data/T20_scene_candidates.csv`: every R037 item in the window with cloud < 10 %, with box valid share and which was picked.
- `T20_data/T20_patch_trajectories_published_ends.csv`: sensitivity run with the published 2018 and 2025 scenes (see below).
- `T20_data/T20_run.json`: grid, picked items with hrefs, baselines and offsets, timings, versions, checks.
- `T20_data/T20_pixel_first_year*.npy`: per-pixel first-crossing year on the published grid (0 = outside patch or never).
- `T20_scripts/`: t20.py, plot_t20.py.

## Scenes picked by the rule [public observation]
All filter A (scene cloud < 1 %, box valid share >= 0.95). Every year had a filter-A scene.

| Year | Item | Baseline | Cloud % | Box valid share |
|---|---|---|---|---|
| 2018 | S2B_29SNC_20180813_0_L2A | 02.08 | 0.155 | 0.987 |
| 2019 | S2A_29SNC_20190823_1_L2A | 05.00 | 0.009 | 0.999 |
| 2020 | S2B_29SNC_20200822_1_L2A | 05.00 | 0.020 | 0.999 |
| 2021 | S2B_29SNC_20210817_1_L2A | 05.00 | 0.009 | 0.999 |
| 2022 | S2B_29SNC_20220822_0_L2A | 04.00 | 0.011 | 1.000 |
| 2023 | S2B_29SNC_20230817_0_L2A | 05.09 | 0.008 | 0.999 |
| 2024 | S2A_29SNC_20240816_0_L2A | 05.11 | 0.011 | 0.999 |
| 2025 | S2A_29SNC_20250813_0_L2A | 05.11 | 0.095 | 0.999 |

**The rule did not pick the published end scenes** (S2A_29SNC_20180818_1_L2A, S2C_29SNC_20250821_0_L2A). It picks 13 Aug in both years because 13 Aug is closer to 15 Aug. The published choice also required baseline 05.xx on both dates, which my rule did not; 2018-08-13 exists only as a 02.08 item. So the main series mixes baselines (02.08, 04.00, 05.xx). Offsets came from the repo's `item_metadata` (all effective offsets 0.0). As the rule says, the main series uses the rule's picks; the published ends are run as a sensitivity only.

Pixel check [observation-derived result]: inside the published increase patches (227,566 px after rasterising), 89.6 % of pixels have delta > 0.30 between the rule's two end scenes, and 97.5 % with the published end scenes.

## Results, main series [observation-derived result]
182 increase patches, 2,260 ha. t = 0.30, delta = patch median NDVI minus the 2018 patch median.

**First-crossing year (patches / ha):** 2019: 2 / 220.7; 2020: 30 / 482.9; 2021: 43 / 804.1; 2022: 19 / 256.7; 2023: 15 / 105.8; 2024: 40 / 234.5; 2025: 22 / 138.0; never: 11 / 17.6.
About 67 % of the area (1,508 ha) had crossed by 2021.

**Trajectory classes (patches / ha):** persistent 124 / 1,821.6; intermittent 25 / 283.1 (5 of them below t again in 2025); 2025 only 22 / 138.0; never 11 / 17.6.
The 11 "never" patches are all small (1.0-2.8 ha): 9 have 2025 deltas of 0.21-0.30, just under t, and 2 have no valid 2018 median (< 50 % valid pixels in the 13 Aug 2018 scene).

## COS check [observation-derived result; COS-derived classes]
Dominant class by area overlap. Groups: COS 2025 permanent crop (2.2.*) that was not permanent crop in 2018 ("new"); permanent crop in both years ("already"); not permanent crop in 2025 ("other").

| COS group | Patches | ha | First-crossing year, patches (2019 / 20 / 21 / 22 / 23 / 24 / 25 / never) | Persistent / intermittent / 2025 only / never |
|---|---|---|---|---|
| New permanent crop by 2025 | 101 | 1,007 | 1 / 3 / 11 / 16 / 12 / 29 / 19 / 10 | 59 / 13 / 19 / 10 |
| Permanent crop in 2018 and 2025 | 69 | 922 | 0 / 26 / 32 / 2 / 3 / 6 / 0 / 0 | 60 / 9 / 0 / 0 |
| Not permanent crop in 2025 | 12 | 331 | 1 / 1 / 0 / 1 / 0 / 5 / 3 / 1 | 5 / 3 / 3 / 1 |

- "New" patches cross late: 86 of 101 cross in 2022-2025 or never; 2018→2025 they are mostly 2.1.1.1 (temporary crops, rainfed and irrigated) → 2.2.3.3 (hedgerow olive, 55 patches) or 2.2.2.2 (high-density orchard, 41).
- "Already permanent crop" patches cross early: 58 of 69 by 2021, none in 2025. Their 2018 median NDVI (about 0.18, panel a) is low for an existing orchard.
- "Other" area is dominated by one patch: increase-92 (208.5 ha, 2.1.1.1 in both COS years) crosses in 2019 and stays at NDVI 0.83-0.90 every August 2019-2025 (0.32 in 2018).
- Intermittent patches are mostly COS 2025 permanent crop (12 of 25 in 2.2.2.2, 9 in 2.2.3.3, 3 in 2.1.1.1).

Unverified interpretation (not tested here): early crossing of patches already mapped as permanent crop in 2018 would fit orchards planted shortly before 2018 that were still small in August 2018; the 2.1.1.1 patch high every August would fit irrigated summer crops. A change flag says where NDVI changed, not why.

## Sensitivity: published end scenes (2018-08-18, 2025-08-21) [observation-derived result]
Same patches, years 2019-2024 unchanged. Persistent 133 / 1,879.0 ha, intermittent 27 / 280.3, 2025 only 22 / 100.8, never 0. First crossing 2019: 4; 2020: 35; 2021: 40; 2022: 23; 2023: 20; 2024: 38; 2025: 22. The COS pattern is the same (already-permanent patches cross in 2020-2021, new ones later). The 11 "never" patches in the main series come from the 13 Aug 2018 scene.

## Failures and caveats
- First run crashed on an invalid COS polygon (GEOS TopologyException); fixed by `shapely.make_valid` on all geometries, then rerun. No other failures.
- One scene per year: a single August date cannot separate a lasting change from harvest or irrigation timing in that year. "Intermittent" may be that kind of noise.
- Patch medians: a patch that is partly new orchard and partly something else gets one class.
- The published patches were rasterised back to the grid (227,566 px vs 2,260.19 ha published; small edge differences).
- The NDVI stack (28 MB) was not copied; rerun the command to rebuild it.
- The candidate list was completed after the pick (box valid share for every listed item); this did not change any pick.
