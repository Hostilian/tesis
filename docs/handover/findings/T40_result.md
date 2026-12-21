# T40_result: are box 2's missed "new orchards" summer crops replaced by young trees?

- **Status:** done, 20 Dec 2026 (UTC).
- **Question (from T38):** in the second box (−8.384, 37.907 to −8.270, 37.997, threshold 0.15), 27 new OSM orchards (250.9 ha) are flagged *decrease*. COS maps them as annual crop in 2018 and orchard in 2025. T38 guessed: annual summer crop in 2018, young orchard in 2025 with less August cover.
- **Rule:** `T40_rule.md`, written before any T40 imagery was read and not changed afterwards. One fix to the *code* (not the rule) before labelling: my first run clipped fields to the lon/lat box, whereas T38 clipped them to the grid extent. One field (w1387068425) therefore came out at 0.08 ha instead of 2.3 ha. I switched to the grid extent, as in T38. Areas now match T38 for all 36 fields (to within 0.1 ha). Chips were rebuilt before any label was made.
- **Data used (all public):** Sentinel-2 L2A COGs via Earth Search (tile 29SNC, orbit 037); DGT orthophotos `ortos2018-rgb` / `ortos2025-rgb` (25 cm, CC BY 4.0, ogcapi.dgterritorio.gov.pt); OSM polygons from the T38 Overture snapshot (ODbL, © OpenStreetMap contributors); T38 per-field table. No cadastre, parcel, owner or farmer data.
- **Commit:** Hostilian/tesis `8280ef033b0c95391578a110bb89f0f680596de6`, used read-only for `pipeline/src/case_study.py` (grid, SCL mask, NDVI). Nothing in the repo was changed.
- **Environment:** Python 3.13.18, numpy 2.2.2, rasterio 1.5.0 (GDAL 3.12.1), pystac-client 0.8.6, pyproj 3.8.0, shapely, Pillow. NDVI run 41 s; orthophoto fetch for 36 fields (144 map requests) a few minutes.

Labels: **[obs]** observation-derived (NDVI values, what a photo shows), **[unv]** unverified interpretation.

## Headline

| Verdict (rule in `T40_rule.md`) | Target fields | ha | Share of 250.9 ha |
|---|---|---|---|
| **Explained**: green summer crop in Aug 2018 (S), August 2025 lower (L), no trees in the 2018 photo, tree rows in the 2025 photo | **22** | **206.2** | **82%** |
| Cover not lower (fails L, see below) | 5 | 44.7 | 18% |
| No orchard seen in 2025 / trees already in 2018 / not a green summer crop in 2018 / unclear | 0 | 0 | 0% |

**All 27 fields have the full summer-crop-to-orchard pattern [obs].** The 5 "cover not lower" fields fail only one part of L. Their August NDVI did drop by at least 0.15 (by 0.28-0.42), but their August 2025 median is 0.505-0.70, just at or above the < 0.50 cap the rule sets for "young-tree" cover. They pass every other test, so by the rule they are not counted as explained.

**The "young trees" part of the guess holds for only 8 of the 27 fields (44.0 ha) [obs].** In those 8 the 2025 photo shows small, separate canopies with mostly bare soil between them. The other 19 fields are continuous hedgerow rows. The decrease is mainly caused by the 2018 baseline, not by the age of the trees. In mid-August 2018 these fields were at the peak of an irrigated summer crop (median NDVI 0.91), which is higher than any orchard reaches in August. Mature orchards that OSM already mapped before 2018 (the controls) sit at 0.49-0.65 in August (both end scenes).

So, in short: the "summer crop replaced by orchard" part explains all 27 fields (22 under the strict rule), and "young trees" adds to the explanation for 8 of them.

## 1. NDVI evidence for the 27 targets [obs]

Per-field medians, published end scenes (18 Aug 2018, 21 Aug 2025), after a 10 m inward buffer. Full table: `T40_data/T40_field_verdicts.csv`.

| | Median over the 27 fields | Range |
|---|---|---|
| May 2018 (15 May) | 0.15 | 0.12-0.25 |
| August 2018 (18 Aug) | 0.91 | 0.66-0.94 |
| May 2025 (23 May) | 0.62 | 0.25-0.76 (the 3 lowest, 0.25-0.34, are young-looking 2022 plantings) |
| August 2025 (21 Aug) | 0.45 | 0.33-0.70 |

- **All 27 meet S** (August 2018 ≥ 0.50), and **all 27 get the sub-label "spring-sown summer crop"** (May 2018 ≤ 0.30). They were bare in May and very green in August, the signature of an irrigated summer crop. The crop type (maize or similar) is **[unv]**.
- **All 27 lost at least 0.15 NDVI in August** between the two end scenes, so the drop is not small.
- **The year of change matches the photos.** The first year that August NDVI fell 0.15 below August 2018 (T20 scene picks) was 2019 for 13 fields, 2020 for 7, 2021 for 1 and 2022 for 6. After the drop, August NDVI climbs back slowly each year (e.g. W34: 0.15 in 2020 → 0.42 in 2025), which is what a planted orchard filling in would do **[unv]**. Of the 8 fields that look young in the photos, 6 changed in 2022, 1 in 2021 and 1 in 2019 (W16). All 19 continuous-hedgerow fields changed in 2019 (12) or 2020 (7). Older plantings look like closed hedgerows, and later ones look young.
- In 25 of 27 fields the drop is persistent (it holds every later year). The 2 exceptions have one year back above the line: W21 (0.87 in August 2020) and W19 (0.535 in August 2024, against a 2018 value of 0.489 on the T20 scene). For W21 this looks like a summer crop grown once more before planting **[unv]**.

## 2. Orthophoto evidence [obs]

36 sheets (27 targets + 9 controls), shuffled codes W01-W36, labelled in one pass before the code→group key (`T40_answer_key/T40_chip_key.json`) was opened. Label file sha256 `36fcc41e…8077a20`, locked at 15:19 UTC.

| Group | Fields | Trees 2018 | Trees 2025 | Young look in 2025 | 2018 photo |
|---|---|---|---|---|---|
| Targets | 27 | 0 / 27 | 27 / 27 | 8 / 27 | pivot circle 24, other field 3 |
| Control: detected new orchards | 5 | 0 / 5 | 5 / 5 | 2 / 5 | dry pasture or stubble |
| Control: OSM orchards mapped before Aug 2018 | 4 | 4 / 4 | 4 / 4 | 0 / 4 | mature orchard rows |

- **The controls came out as expected**: the four pre-2018 orchards show trees in both years, and the five detected new orchards show trees only in 2025. So the labels separate the cases they are meant to separate.
- **24 of the 27 targets sit under centre-pivot irrigation circles in 2018.** In 2025 the same circles are hedgerow orchards with new tracks and blocks.
- In the 2018 photos the pivots look bare or stubbled, while Sentinel-2 shows NDVI 0.9 on 18 Aug 2018. This fits a photo flown before the summer crop came up (May NDVI 0.15). The flight dates are still unverified (T35).
- Two targets partly overlap an older olive grove (W19 about 40%, W01 about a quarter). Most of each field is pivot land, so both count as "no trees in 2018".

## 3. Why the detected new orchards differ [obs]

The five control fields that were detected as *increase* were dry in August 2018 (NDVI 0.16-0.27, green only in May). After planting, they rose to 0.43-0.58 by August 2025. The targets started at 0.91 and fell to a median of 0.45. **Both groups end in the same August NDVI range. The sign of the change depends on what the land was in August 2018, not on the orchard.** A one-sided "NDVI increase = new orchard" test misses orchards planted on irrigated summer cropland, and reports them as decreases.

## 4. What this means for box 2 against Alqueva

- T38 found that 39% of the box 2 decrease area sits on OSM orchards (Alqueva 4%). T40 shows that, for the 27 largest cases (250.9 ha), these are planting events on irrigated pivot land, not orchard losses.
- This also explains why box 2 finds fewer new orchards than Alqueva at the same threshold (T38). Part of box 2's new planting was on land that was greener in August 2018 than the orchard it became.

## 5. Files

- `T40_rule.md`: pre-registered rule.
- `T40_data/T40_field_verdicts.csv`: one row per field (36). Group, OSM id, area, flags, COS shares, every NDVI value (May and August 2018-2025, published ends), S/L tests, first drop year, photo labels, verdict.
- `T40_data/T40_fields_ndvi.csv`: the NDVI part alone. `T40_data/T40_summary.json`: the counts in the headline.
- `T40_data/T40_ortho_labels.csv`: blind photo labels, with notes.
- `T40_data/T40_ndvi_run.json`: scene ids, box valid shares, box medians, timings, versions. `T40_data/T40_spring_candidates.csv`: every May candidate and the pick.
- `T40_data/T40_fields.geojson`: the 36 field outlines (OSM, ODbL; keep the attribution) with zoom points.
- `T40_data/T40_chip_requests.json`: every DGT map URL with the PNG's sha256 and Content-Bbox.
- `T40_chips/W01-W36.jpg`: photo sheets (DGT orthophotos, CC BY 4.0, "© Direção-Geral do Território").
- `T40_answer_key/T40_chip_key.json`: code → group and OSM id.
- `T40_scripts/`: `t40_ndvi.py`, `t40_chips.py`, `t40_verdict.py`.

## Commands

```
python -I T40_scripts/t40_ndvi.py <repo at 8280ef0> /mnt/project-files/sentinel-handover out
python -I T40_scripts/t40_chips.py out/T40_fields.geojson out
# label out/chips/W*.jpg blind into T40_ortho_labels.csv, then:
python -I T40_scripts/t40_verdict.py out/T40_fields_ndvi.csv T40_ortho_labels.csv out/key/T40_chip_key.json out
```

## Caveats

- **The photo labels are one AI analyst's reading.** They were blind to group, but not blind to the fact that most sheets were targets. "Young" is the softest label: 5 hedgerow fields with about half the soil visible (W03, W10, W24, W26) were called "not young". A second labeller could change the 8 / 19 split, but not the trees-in-2025 or no-trees-in-2018 labels, which were clear in every sheet.
- **The < 0.50 cap in L is the reason 5 fields are not counted.** With only "August 2025 at least 0.15 lower" (no cap), all 27 would be explained. I report the rule as written: 22 / 27.
- The NDVI medians use a 10 m inward buffer. All 36 fields kept ≥ 39 pixels, so the unbuffered fallback was never used.
- The crop type, the irrigation and the planting year are **[unv]**. There was no field visit and no LPIS data. The planting years come from the first August drop in a one-scene-per-year series.
- The T20 August picks mix processing baselines (02.08 in 2018). The headline S/L tests use the published end scenes, so the mix does not affect them.
- No thesis prose was written.
