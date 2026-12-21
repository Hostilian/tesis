# T25_result: annual August BSI series 2018-2025, Neves-Corvo box

- **Status:** done
- **Commit:** 8280ef033b0c95391578a110bb89f0f680596de6 (Hostilian/tesis, clean clone; nothing in the repo edited)
- **Commands** (from /tmp/t25, repo at /tmp/tesis): `python -I T25_scripts/t25.py /tmp/tesis out`, then
  `python -I T25_scripts/summarise.py out` and `python -I T25_scripts/plot_t25.py out`
- **Python:** 3.13.18. numpy 2.5.5, rasterio 1.5.2 (GDAL 3.12.2), pystac-client 0.9.1, pyproj 3.8.0, shapely 2.2.0, matplotlib 3.11.2 (installed unpinned).
- **Run time:** 41.5 s (catalogue + SCL checks 19.6 s, BSI reads 19.8 s, patches/COS the rest); summary and figure a few seconds.
- **Data access:** live Earth Search v1 STAC and COGs from sentinel-cogs.s3.us-west-2.amazonaws.com. COS from the repo's clipped copies `reference_cos2018v4.geojson` / `reference_cos2025v1.geojson` (no DGT query).
- **Rule:** `T25_selection_rule.md`, written before any catalogue query or imagery read and not changed afterwards. It mirrors the T20 rule (tile 29SNB, orbit R037, window 25 Jul-5 Sep, closest to 15 Aug, cloud < 1 %, box valid share >= 0.95), with t = 0.05 and both raw and median-centred deltas.

## Files
- `T25_patch_trajectories.csv`: one row per published patch (46 increase, 54 decrease): yearly patch median BSI, raw and centred delta vs 2018, first-crossing year and trajectory class (raw and centred), dominant COS 2018 / 2025 level-4 class and share, share inside COS 1.6.*, COS group.
- `T25_bsi_series.png`: (a) scene-wide median BSI delta per year, (b) raw vs centred delta of the mine patch increase-19, (c) patch area by first-crossing year.
- `T25_data/T25_scene_candidates.csv`: every R037 item in the window with cloud < 10 %, with box valid share and which was picked.
- `T25_data/T25_patch_trajectories_published_ends.csv`: sensitivity with the published 2025 end scene.
- `T25_data/T25_run.json`: grid, picked items with hrefs, baselines and offsets, scene shifts, timings, versions.
- `T25_data/T25_summary.json`: every count and area quoted below.
- `T25_data/T25_pixel_first_year.npz`: per-pixel first-crossing year (raw, centred) and patch labels on the published grid.
- `T25_scripts/`: t25.py, summarise.py, plot_t25.py.

## Scenes picked by the rule [public observation]
All filter A. Every year had a filter-A scene. All effective offsets 0.0 (`earthsearch:boa_offset_applied` true for all eight).

| Year | Item | Baseline | Cloud % | Box valid share |
|---|---|---|---|---|
| 2018 | S2A_29SNB_20180818_1_L2A | 05.00 | 0.013 | 0.999 |
| 2019 | S2B_29SNB_20190818_1_L2A | 05.00 | 0.866 | 0.999 |
| 2020 | S2B_29SNB_20200822_1_L2A | 05.00 | 0.033 | 0.999 |
| 2021 | S2B_29SNB_20210817_1_L2A | 05.00 | 0.011 | 0.999 |
| 2022 | S2A_29SNB_20220817_0_L2A | 04.00 | 0.109 | 0.998 |
| 2023 | S2B_29SNB_20230817_0_L2A | 05.09 | 0.323 | 1.000 |
| 2024 | S2A_29SNB_20240816_0_L2A | 05.11 | 0.008 | 0.998 |
| 2025 | S2A_29SNB_20250813_1_L2A | 05.11 | 0.017 | 0.999 |

- **2018 matches the published before item.** The 13 Aug 2018 item (S2B, baseline 02.08) failed the box valid share (0.949 < 0.95), so the rule moved to 18 Aug. (In T20 the same date passed on tile 29SNC.)
- **2025 does not match.** The rule picks 13 Aug 2025 (2 days from 15 Aug) over the published S2C_29SNB_20250821_0_L2A (6 days). As in T20, the published end runs as a sensitivity only.
- 2022 is baseline 04.00; the rest are 05.xx.

## Scene-wide BSI shift (the T21 note) [observation-derived result]
Median pixel delta vs the 2018 scene, over all joint-valid pixels in the box and over COS 2025 open land (not 1.*, not 5.*; 384,770 px).

| Year | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 (rule, 13 Aug) | 2025 (published, 21 Aug) |
|---|---|---|---|---|---|---|---|---|
| Box median delta | -0.023 | -0.034 | -0.024 | -0.007 | -0.012 | -0.021 | -0.044 | **-0.0540** |
| Open land | -0.025 | -0.036 | -0.027 | -0.008 | -0.013 | -0.022 | -0.047 | -0.058 |

- With the published end, the box shift is -0.054017648, the same value as T21 and `results.json` (`delta_centering`). This doubles as a check that the grid and BSI match the published run.
- Every year is below 2018: the shift is not a one-off in 2025. It is smallest in 2022 (-0.007) and largest in 2025 (-0.044 to -0.054). The 2025 value depends on the date (13 vs 21 Aug differ by 0.010).
- Box and open land move together (within 0.004 every year), as T21 found.
- So 2018 is the high-BSI year in this series, not 2025 the low one. Why is **not tested** here (one date per year cannot separate weather, phenology or illumination from land change).

## Results, main series [observation-derived result]
t = 0.05. Increase patches cross when delta > t; decrease patches when delta < -t. Patch delta = median of pixel deltas; centred = raw minus the box median of that year.

**Pixel check** (rule's 2018 and 2025 ends): inside the published patches, 83.4 % of increase-patch pixels exceed +t centred (38.5 % raw), and 82.1 % of decrease-patch pixels are below -t centred (99.7 % raw).

### Increase patches (46, 327.0 ha)

| First-crossing year | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | never |
|---|---|---|---|---|---|---|---|---|
| Raw: patches / ha | 3 / 25.3 | 2 / 4.5 | 3 / 11.9 | 10 / 33.6 | 5 / 21.6 | 3 / 5.2 | 0 | **20 / 224.9** |
| Centred: patches / ha | 13 / 45.4 | 9 / 37.7 | 2 / 4.5 | 6 / 30.9 | 1 / 1.1 | 2 / 3.5 | **11 / 200.5** | 2 / 3.4 |

| Class | Persistent | Intermittent | 2025 only | Never |
|---|---|---|---|---|
| Raw: patches / ha | 2 / 29.8 | 24 / 72.3 (22 below t in 2025) | 0 | 20 / 224.9 |
| Centred: patches / ha | 16 / 75.8 | 17 / 47.3 (none below t in 2025) | 11 / 200.5 | 2 / 3.4 |

- Raw, 69 % of the increase area (224.9 ha) never crosses +0.05 in any year, and 22 of the 24 raw intermittent patches are below t again in 2025. Without centring, the increase result mostly does not exist.
- Centred, 61 % of the increase area (200.5 ha) crosses only in 2025, the year with the largest scene shift.
- **One patch drives this.** increase-19 (178.3 ha, 55 % of increase area, 91 % inside COS 1.6.1.1) has raw delta 0.002-0.047 in every year, never above t. Centred it sits at 0.031-0.037 in 2019-2024 and jumps to 0.091 in 2025 only because the 2025 scene shift is larger (panel b).

### Decrease patches (54, 284.2 ha)

| First-crossing year | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | never |
|---|---|---|---|---|---|---|---|---|
| Raw: patches / ha | 24 / 91.8 | 19 / 127.5 | 0 | 3 / 21.8 | 4 / 27.5 | 4 / 15.6 | 0 | 0 |
| Centred: patches / ha | 11 / 37.5 | 7 / 73.3 | 7 / 27.8 | 6 / 31.1 | 9 / 29.5 | 3 / 7.2 | 11 / 77.9 | 0 |

| Class | Persistent | Intermittent | 2025 only | Never |
|---|---|---|---|---|
| Raw: patches / ha | 17 / 73.3 | 37 / 210.9 | 0 | 0 |
| Centred: patches / ha | 14 / 50.6 | 29 / 155.7 | 11 / 77.9 | 0 |

- Note on the centred intermittent row: 2 of the 29 are not below -t in 2025 (flag `lost_2025_centred`).
- Raw, every decrease patch crosses by 2024, 77 % of the area by 2020. That is the scene shift again, working the other way: raw decrease is helped by the negative shift, centred decrease is pushed later.
- Most decrease area is intermittent in both modes: the patch is below -t in some years and not others.

## COS check [observation-derived result; COS-derived classes]
Dominant class by area overlap. Groups: COS 1.6.* (mining) in 2018 and 2025; 1.6.* in 2025 only ("new mining"); not 1.6.* in 2025.

| Group | Change | Patches / ha | First crossing, raw | First crossing, centred | Class, centred |
|---|---|---|---|---|---|
| Mining 2018 and 2025 (all 1.6.1.1) | increase | 7 / 189.5 | 2022: 1, 2023: 1, never: 5 | 2019: 1, 2020: 1, 2023: 1, 2025: 3, never: 1 | persistent 2, intermittent 1, 2025 only 3, never 1 |
| Mining 2018 and 2025 (all 1.6.1.1) | decrease | 4 / 23.4 | 2019, 2020, 2022, 2024 (one each) | same | persistent 4 (raw too) |
| New mining by 2025 (2.1.1.1 -> 1.6.1.1) | decrease | 1 / 1.7 | 2022 | 2022 | persistent (raw too) |
| Not mining in 2025 | increase | 39 / 137.5 | 2019: 3, 2020: 2, 2021: 3, 2022: 9, 2023: 4, 2024: 3, never: 15 | 2019: 12, 2020: 8, 2021: 2, 2022: 6, 2024: 2, 2025: 8, never: 1 | persistent 14, intermittent 16, 2025 only 8, never 1 |
| Not mining in 2025 | decrease | 49 / 259.1 | 2019: 23, 2020: 18, 2022: 1, 2023: 4, 2024: 3 | 2019: 10, 2020: 6, 2021: 7, 2022: 4, 2023: 9, 2024: 2, 2025: 11 | persistent 9, intermittent 29, 2025 only 11 |

- Every COS class is the same in 2018 and 2025 for every patch except two: decrease-41 (2.1.1.1 -> 1.6.1.1, the only new-mining patch) and one 1.1 ha decrease patch (3.1.1.1 -> 1.7.1.2).
- **The mining increase is not a raw BSI rise.** 5 of the 7 mining increase patches (and increase-19 above) never pass +0.05 raw. Centred, 3 of them (incl. increase-19) cross only in 2025.
- **The mining decreases are the most stable signal in the box.** All 5 mining decrease patches (old and new mining) are persistent in both modes, with raw deltas down to -0.34 (decrease-39 from 2020) and steady falls at decrease-40 (12.1 ha, -0.08 in 2022 to -0.17 in 2025) and decrease-41 (from 2022).
- Not-mining decreases are mostly 2.1.1.1 (annual crop, 20 patches / 147.9 ha) and 3.1.1.1 (forest, 22 / 98.6 ha). Most are intermittent.
- Not-mining increases include 5.1.2.2 water (4 / 32.4 ha; increase-1, 21.4 ha, has raw delta 0.090-0.150 every year). Water is not excluded in this case's config.

Unverified interpretation (not tested here): a persistent BSI fall inside COS 1.6.1.1 would fit revegetation, wetting or covering of mine surfaces (for example tailings), and the intermittent annual-crop decreases would fit year-to-year crop and fallow timing. A change flag says where BSI changed, not why.

## Sensitivity: published 2025 end (21 Aug) [observation-derived result]
Same patches; 2019-2024 unchanged. Box shift for 2025 -0.0540 (vs -0.0435).
- Increase, centred: 2025 only 13 / 203.9 ha (was 11 / 200.5), never 0 (was 2). Mining increase patches crossing only in 2025: 4 (was 3).
- Increase, raw: unchanged counts by year; 23 intermittent patches below t in 2025 (was 22).
- Decrease, centred: persistent 15 / 51.9 ha, intermittent 28 / 154.5 ha (one patch moves). Raw unchanged.
- The pattern does not change: the large mine increase still crosses only in 2025 and only after centring.

## Failures and caveats
- No run failures. shapely emits a DeprecationWarning for `shapely.ops.transform`; no effect on results.
- One scene per year: a single August date cannot separate a lasting change from harvest, wetting or illumination in that year. "Intermittent" may be that kind of noise.
- Centring uses the whole box median per year, which assumes most of the box is unchanged (as the pipeline does). The yearly shift itself moves between -0.007 and -0.054, so centred crossing years depend on the shift of that year as much as on the patch.
- t = 0.05 is the published Neves threshold, set from a 2025 control pair; it was not re-derived per year.
- Patch medians give one value per patch; a patch that is part mine and part something else gets one class.
- The published patches were rasterised back to the grid (33,363 increase px, 28,909 decrease px; small edge differences from the published ha).
- The BSI stack (13 MB) was not copied; rerun the command to rebuild it.
