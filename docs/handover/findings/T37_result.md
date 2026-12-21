# T37_result: what the Alqueva decrease patches are

- **Status:** done.
- **Commit:** `8280ef033b0c95391578a110bb89f0f680596de6` (Hostilian/tesis, clean clone, nothing edited). Inputs are the published `docs/case-study/data/alqueva_olive/` files: `patches.geojson` (26 decrease patches, 372.39 ha), `reference_cos2018v4/2025v1.geojson` and the case config. No results or manifest file was regenerated.
- **Also used:** T20's eight August scenes (`T20_data/T20_run.json`), T34's per-patch OSM shares (`T34_data/T34_patches_vs_osm.csv`) and T34's 2023 orthophoto labels for 15 decrease patches (`T34_data/T34_ortho_check.csv`).
- **Command** (from /tmp/t37, repo at /tmp/tesis):
  `python -I -W ignore T37_scripts/t37.py /tmp/tesis T20_data/T20_run.json T34_data/T34_patches_vs_osm.csv T34_data/T34_ortho_check.csv out`
- **Environment:** Python 3.13.18 in a venv, numpy 2.5.5, rasterio 1.5.2 (GDAL 3.12.2), shapely 2.2.0, pyproj 3.8.0, pystac-client 0.9.1 (installed unpinned). Live Earth Search v1 STAC and COGs from sentinel-cogs.s3.us-west-2.amazonaws.com. Run on 20 Dec 2026 (UTC), 31 s (catalogue 10 s, imagery reads 21 s).
- **Rules:** `T37_classification_rule.md`, written before any T37 imagery read or class count. One rule error was found after the first run and corrected (see "Deviation" below).
- **Privacy:** public data only (Sentinel-2, COS, OSM via Overture, DGT 2023 orthophoto labels from T34). No parcels, no cadastre, no LPIS, no owner data. Everything is keyed by our own patch ids.

Labels used below: **[obs]** = observation-derived, read from Sentinel-2, SCL, COS or OSM as published; **[visual, AI]** = T34's reading of the 2023 orthophoto by one AI analyst, not a field survey; **[unverified]** = an interpretation of *why*, which nothing here tests.

## Short answer

All 372.39 ha are classed. About 90 % of the decrease area (335.9 ha, 15 patches) was COS 2018 temporary cropland that was green in August 2018 and was not green in August 2025 [obs]. 80 ha of that became mapped orchard by COS 2025 (mostly young hedgerow olive), and 256 ha stayed annual cropland. **No patch is orchard removal in the COS sense** (permanent crop in 2018 and not in 2025): 0 patches, 0 ha [obs]. Water accounts for 6.8 ha and forest for 2.5 ha.

## Classes (rules applied in order, first match wins)

| Class | Patches | ha | Share of 372.39 ha | Pivot-like by shape (patches / ha) | What it rests on |
|---|---|---|---|---|---|
| Annual crop rotation: winter/spring crop harvested before Aug 2025 | 3 | 145.84 | 39.2 % | 1 / 27.96 | [obs] COS 2.1.1.1 in 2018; Aug 2018 NDVI ≥ 0.50; Aug 2025 not; May 2025 NDVI ≥ 0.50 |
| Annual crop rotation: no green crop in May or Aug 2025 (fallow-like) | 6 | 106.23 | 28.5 % | 2 / 65.93 | [obs] as above, but May 2025 NDVI ≤ 0.30 |
| Annual crop rotation: unclear | 1 | 3.60 | 1.0 % | 0 | [obs] as above, May 2025 NDVI 0.49 (between) |
| Annual crop to young orchard | 5 | 80.27 | 21.6 % | 0 | [obs] COS 2018 permanent crop < 50 %, COS 2025 ≥ 50 % (2.2.3.3 hedgerow olive, 2.2.2.2 high-density orchard) |
| Orchard still mapped, canopy lower | 3 | 10.58 | 2.8 % | 0 | [obs] COS 2.2.2.2 in both years |
| Orchard removal (permanent crop 2018, not 2025) | 0 | 0 | 0 % | — | [obs] no patch meets it |
| Water | 3 | 6.78 | 1.8 % | 0 | [obs] COS 9.1.2.3 (dam reservoir) in 2018 or 2025; SCL water share < 1 % in all four August end scenes |
| Other | 5 | 19.09 | 5.1 % | 0 | [obs] see table below |
| **Total** | **26** | **372.39** | | 3 / 93.89 | |

Per-patch values (all eight August and eight May medians, SCL water shares, COS shares, OSM shares, pivot metrics, T34 labels): `T37_decrease_patches.csv`.

### Annual crop rotation (10 patches, 255.67 ha)

- **What the series shows [obs].** Every rotation patch was green in August 2018 (patch median 0.50-0.92). In August 2025 all are below 0.50 (0.14-0.47). The change is not always recent:
  - green in most Augusts 2018-2023 (one mid or low year at most) and low in 2024 and 2025: decrease-7, -12, -16, -3, -25 (96.4 ha). decrease-2 (65.0 ha, now partly olive) has the same pattern.
  - green only up to 2018-2020, then mostly low: decrease-1 (green Aug 2018-2020), decrease-5 (green Aug 2018 only), decrease-26, -8 (125.7 ha).
  - switching: decrease-4 (33.6 ha) goes high/mid/high/low/high/high/mid, two high-low switches.
- **Winter crop or fallow in 2025 [obs].** May 2025 NDVI is high on decrease-1 (0.61), -5 (0.57) and -12 (0.80): green in spring and dry by mid-August, which is the pattern of a crop harvested before August. On the six fallow-like patches May 2025 NDVI is 0.12-0.27, so no green crop was seen at either date.
- **Interpretation [unverified].** August NDVI of 0.8-0.9 in the dry Alentejo summer fits irrigated summer crops (maize, for example) in 2018. A winter cereal in 2025 or a field left without a crop would both produce the 2025 values. Two dates a year cannot tell bare fallow from a short crop sown and harvested between May and August, and nothing here says which crop it was.
- **Visual [visual, AI].** T34 saw a centre pivot with a green annual crop in 2023 on decrease-7, -12, -16 and -10, a pivot and pasture on decrease-2, and green annual crop and bare ground on decrease-1. This matches August 2023 NDVI 0.66-0.88 on those patches.

### Annual crop to young orchard (5 patches, 80.27 ha)

- [obs] decrease-2 (64.95 ha, 59 % COS 2025 2.2.3.3 hedgerow olive), decrease-20 (9.04 ha), -21, -18, -17 (2.2.2.2 high-density orchard in COS 2025). All five were COS 2018 2.1.1.1 and green in August 2018 (0.67-0.90).
- [obs] The four small ones drop below 0.30 in 2019-2020 and then creep back up to 0.33-0.38 by 2024-2025. decrease-2 stays green until 2023 and is low in 2024-2025 (0.13-0.15).
- [visual, AI] T34 saw young tree rows in 2023 on decrease-20, -21 and -18, and a drainage line with scrub on decrease-17.
- [unverified] A young orchard has less August canopy than an irrigated summer crop, so planting an orchard on a field that held a summer crop in 2018 shows up as an NDVI *decrease*. These patches are new orchards, not lost ones. The slow rise from 2021 fits canopy growth.

### Orchard still mapped, canopy lower (3 patches, 10.58 ha)

- [obs] decrease-13, -11, -14: COS 2.2.2.2 (high-density orchard, not olive) in both years, 99-100 % OSM orchard. August NDVI 0.39-0.68 in 2018-2024, then 0.16 in August 2025. May NDVI is high in 6-7 of 8 years, including May 2025 (0.59-0.66).
- [visual, AI] T34 saw rows on decrease-11 in 2023.
- [unverified] Green on 23 May 2025 and low on 13 Aug 2025 (0.16 also on the published 21 Aug scene) means the canopy dropped within that summer. Removal after May, early leaf loss or severe water stress would all fit. This is not orchard removal by the COS rule, and nothing here can tell those apart.

### Water (3 patches, 6.78 ha)

- [obs] decrease-15 and -22 are COS 9.1.2.3 (dam reservoir) in both years; decrease-19 is 6.1.1.1 shrubland in 2018 and 9.1.2.3 in 2025. All three were vegetated in most Augusts 2018-2022/24 (NDVI mostly 0.52-0.86) and low in August 2025 (0.11-0.17). May 2025 NDVI is −0.13 on decrease-22 and -19 (open water in May); no clear-pixel May 2025 value on decrease-15.
- [obs] SCL water share in the August end scenes is 0-0.4 %, so the pipeline's SCL water exclusion did not remove them.
- [visual, AI] T34 saw riparian vegetation on decrease-22 in 2023.
- [unverified] Fits reservoir-margin vegetation that was flooded in spring 2025 and left as wet bare ground or dead vegetation by August.

### Other (5 patches, 19.09 ha)

| Patch | ha | COS 2018 → 2025 | What the data show [obs] | Note |
|---|---|---|---|---|
| decrease-24 | 11.69 | 2.1.1.1 → 2.1.1.1 | Aug 2018 0.35 on the rule scene (13 Aug) but 0.57 on the published 18 Aug scene; high Aug 2019, then low every year | [visual, AI] bare pivot in 2023. Would be "rotation, fallow-like" with the published 2018 scene. |
| decrease-9 | 2.49 | 5.1.1.6 → 5.1.1.6 (eucalyptus forest) | Aug NDVI 0.59-0.70 in 2018-2023, 0.21-0.24 in 2024-2025; May 2024 0.26 | [unverified] fits eucalyptus felling around 2023-2024 |
| decrease-6 | 2.11 | 2.1.1.1 → 2.1.1.1 | Switching annual crop; patch median still 0.60 on 13 Aug 2025 but 0.41 on 21 Aug 2025 | Would be "rotation, fallow-like" with the published 2025 scene |
| decrease-23 | 1.75 | 2.1.1.1 → 2.1.1.1 | Same as decrease-24 (rule scene 0.31, published 0.51 in Aug 2018) | [visual, AI] bare pivot in 2023 |
| decrease-10 | 1.05 | 2.1.1.1 → 2.1.1.1 | Patch median high in every August, 0.71 on 13 Aug 2025, 0.61 on 21 Aug 2025 | [visual, AI] pivot, green annual crop in 2023. Edge of a pivot field; pixel-level drop only |

Counting decrease-24, -23, -6 and -10 as annual cropland as well, annual cropland makes up 272.3 ha (73 %) without the orchard conversions and 352.5 ha (95 %) with them [obs, COS 2018 2.1.1.1 dominant].

## Centre-pivot geometry [obs, rule-based shape test]

- Pre-registered test per polygon part ≥ 1 ha: area / minimum bounding circle area ≥ 0.60 and convex-hull circularity ≥ 0.85.
- Pivot-like: decrease-7 (fill 0.93, circularity 0.98, radius 367 m), decrease-12 (0.96, 0.99, 307 m) and decrease-16 (0.97, 0.99, 301 m), 93.9 ha in total. All three are full circles in the annual crop rotation class.
- The test only finds patches that are one whole circle. It misses patches that join several pivots or cover only part of one: T34's 2023 image shows pivots on decrease-2, -10, -23 and -24 as well, which fail the shape test (fill 0.25-0.50). So 93.9 ha is a lower bound for pivot-irrigated area among the decrease patches. No pivot was found in the orchard or water classes.

## Checks

- [obs] Of the rasterised decrease-patch pixels (37,422), 91.7 % have NDVI delta < −0.30 between the T20 end scenes (13 Aug 2018, 13 Aug 2025), so the T20 scenes see the same drop as the published scenes.
- [obs] Patch medians on the published end scenes (18 Aug 2018, 21 Aug 2025) are in the CSV (`aug_pub_2018`, `aug_pub_2025`). With them, three "other" patches would move to rotation, fallow-like: decrease-24 and -23 (Aug 2018 becomes high) and decrease-6 (Aug 2025 drops to 0.41); +15.6 ha to that row. All other patches keep their class.
- [obs] OSM (T34): 79.9 % of decrease area is OSM farmland only; the 15.6 ha in OSM orchard are the orchard classes above.
- [obs] Spring scenes picked by the rule (closest to 15 May, R037, cloud < 1 %, box valid ≥ 0.95): 2018-05-15, 2019-05-15, 2020-05-29, 2021-05-29, 2022-05-14, 2023-05-19, 2024-05-28, 2025-05-23. All passed filter A. The 2025 pick is the repo's own `seasonal_item` (S2C_29SNC_20250523_0_L2A). Candidates in `T37_data/T37_spring_candidates.csv`.

## Deviation from the rule file

The first run used "COS class starts with 5" for water (CORINE numbering). In COS, code 5 is forest and water is code 9 (checked against the `_n4_l` labels in the repo's COS files). That run put decrease-9 (eucalyptus) in water and the three COS 9.* patches in other. The rule was corrected to code 9 and the run repeated. The fix is recorded in the rule file, and no other rule was changed. The published-scene columns were added after the first run as a sensitivity check and are not a class input.

## Files

- `T37_result.md` (this file), `T37_classification_rule.md` (rules plus the deviation note).
- `T37_decrease_patches.csv`: one row per decrease patch (26).
- `T37_data/T37_run.json`: scene ids, class summary, box medians, pixel check, timing, versions.
- `T37_data/T37_spring_candidates.csv`: every R037 spring item with cloud < 10 % and which one was picked.
- `T37_scripts/t37.py`.

## Failures and caveats

- Two dates a year (mid-May and mid-August). A crop sown and harvested between those dates, or a second crop after August, is invisible. "Fallow-like" means no green crop seen on those two dates, nothing more.
- The August scenes mix processing baselines (02.08, 04.00, 05.xx) as in T20. Offsets were taken from the repo's `item_metadata` (all effective offsets 0).
- One median per patch. decrease-2 is part orchard and part pivot or pasture, so its one class (young orchard, 59 % COS cover) does not describe all of it.
- COS is a map with a 0.5 ha minimum mapping unit, not a field survey. "2.1.1.1" covers rainfed and irrigated temporary crops alike, so "irrigated" comes only from the high August NDVI and the pivot shapes [unverified].
- The T34 orthophoto labels are for 2023 only, cover 15 of 26 patches and come from one AI analyst. They should be spot-checked before any is quoted.
- No crop type, irrigation record or reason for the change was checked. The EDIA irrigation data and the LPIS parcels are not open or not reachable from here (see T27, T34).
- No thesis prose was written.
