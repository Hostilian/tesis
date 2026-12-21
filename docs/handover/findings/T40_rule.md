# T40 pre-registered rule (written 20 Dec 2026, before any T40 imagery read)

Question: in the second box (T10/T33, −8.384, 37.907 to −8.270, 37.997, threshold 0.15), T38 found 27 new OSM
orchards (250.9 ha) that are flagged decrease. T38 guessed: annual summer crop in 2018, young orchard in 2025 with
less August green cover. How many of the 27 does this guess explain?

Inputs already in hand when this was written: the T38 per-field table (`T38_box2_t015_osm_fields.csv`: OSM ids,
areas, flag shares, COS permanent-crop shares) and the T38 summary (COS 2018 mostly 2.1.1.1, COS 2025 2.2.2.3 /
2.2.3.3). No Sentinel-2 value, spring scene or orthophoto had been looked at for these fields.

## Fields
- Target set (27): OSM orchard, area in box ≥ 1 ha, `status_2018 = not_permanent_crop_in_cos2018`,
  `frac_flag_increase < 0.10`, `frac_flag_decrease ≥ 0.50` in `T38_box2_t015_osm_fields.csv`.
- Controls for the visual check (so the labels are not all of one kind), drawn with seed 20261240:
  - 5 detected new orchards (same status, `frac_flag_increase ≥ 0.50`, ≥ 1 ha);
  - 4 orchards already mapped by OSM before the 2018 scene (`mapped_before_2018_scene = True`, ≥ 1 ha).
- Geometry: the OSM polygon clipped to the box, then buffered 10 m inward (one S2 pixel) to keep edge pixels
  out. If the inward buffer leaves < 10 pixels, the unbuffered polygon is used, and this is reported.

## Scenes (Earth Search sentinel-2-l2a, tile 29SNC, relative orbit 037)
- August 2018-2025: the T20 picks exactly (same items as `T20_data/T20_run.json`), plus the published box-2 end
  scenes (2018-08-18, 2025-08-21) as the main end pair, because those are the scenes that made the flag.
- May 2018-2025: T37 spring rule, applied on box 2: window 15 Apr - 15 Jun, scene cloud < 1 % and box valid share
  ≥ 0.95 (SCL 4/5/6), closest to 15 May, ties to the earlier date; fall back to cloud < 10 % with the same test.
- Field value per scene = median NDVI over valid pixels (SCL 4/5/6), only if ≥ 50 % of field pixels are valid.

## NDVI criteria (main end pair: published 2018-08-18 and 2025-08-21)
- S (summer crop in 2018): August 2018 median ≥ 0.50 ("high", T37 level). Sub-label from May 2018:
  May ≤ 0.30 → "spring-sown summer crop" (bare in May, green in August, e.g. irrigated maize);
  May > 0.30 → "green in May and August" (could be a long crop, pasture, weeds; not a clean summer crop signature).
- L (less August cover in 2025): August 2025 median ≤ August 2018 median − 0.15 and August 2025 median < 0.50.
- Young-tree NDVI range: August 2025 median in 0.20-0.45 reported, not a criterion.
- Year of change (T20-style): first year Y in 2019-2025 with August(Y) ≤ August 2018 − 0.15 (T20 picks), and
  "persistent" if every later year also meets it.

## Orthophoto criteria (DGT ortos2018-rgb / ortos2025-rgb, 25 cm, CC BY 4.0, served by ogcapi.dgterritorio.gov.pt)
One sheet per field: full field (outline drawn) and a 120 m × 120 m zoom at the point of the inward-buffered
field closest to its centroid, 2018 above, 2025 below. Sheets get shuffled codes (W01…); the code→group key is
written to a file I do not open until all labels are saved.
Per sheet I record:
- `trees_2018`: rows/tree canopies visible over most of the field in 2018: yes / no / unclear.
- `trees_2025`: same for 2025.
- `young_2025`: if trees in 2025: canopies small with most soil between them visible (yes), closed or near-closed
  rows (no), unclear.
- `crop_2018`: visible in 2018 ortho: field crop or stubble / bare soil / pivot circle / other.
- `usable_2018`, `usable_2025`, `note`.
Flight dates are not known (T35), so season is not read from the photos.

## Verdict per target field (first match wins)
1. **Explained** = S and L and `trees_2018 = no` and `trees_2025 = yes`. Report `young_2025` alongside;
   "fully explained" if also `young_2025 = yes`.
2. **No orchard seen in 2025**: `trees_2025 = no`.
3. **Trees already in 2018**: `trees_2018 = yes`.
4. **Not a green summer crop in 2018**: S fails (orchard planted on land that was not green in Aug 2018;
   then the decrease has another cause).
5. **Cover not lower**: L fails.
6. **Unclear**: any needed photo unusable or labelled unclear.

Headline: count and area of targets in each verdict, with the 9 controls' labels as a sanity check
(expected: detected new orchards trees_2018 no / trees_2025 yes; pre-2018 orchards trees in both years).

## Labels
Observation-derived: NDVI values, what the photo shows. Unverified interpretation: crop type, planting year,
irrigation. The visual labels are one AI analyst's reading of the photos, not field truth.
