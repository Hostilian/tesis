# T37 pre-registered rules (written 20 Dec 2026, before any T37 imagery read or class count)

Inputs already in hand when this was written: the T34 per-patch table (OSM and COS permanent-crop shares) and the
T34 orthophoto labels for 15 decrease patches. Those were looked at before writing. No NDVI series, spring scene,
SCL water share or pivot metric for decrease patches had been computed.

## Scenes
- August series 2018-2025: reuse the T20 picks exactly (T20_selection_rule.md; same items).
- Spring series 2018-2025 (new): Earth Search sentinel-2-l2a, tile 29SNC, relative orbit 037, window 15 Apr - 15 Jun,
  scene cloud < 1 % and box valid share >= 0.95 (SCL 4/5/6), closest to 15 May; ties -> earlier date.
  If none passes, cloud < 10 % with the same valid-share test. Otherwise the year has no spring value.
- Published end scenes (2018-08-18, 2025-08-21) used for the SCL water check as well as the T20 picks.

## Per-patch values
- Patch median NDVI per scene, on the published 10 m grid, if >= 50 % of patch pixels are valid.
- High = median >= 0.50; low = median <= 0.30; between = mid.
- SCL water share = share of patch pixels with SCL 6 in each August end scene (rule picks and published).
- COS 2018 v4 / 2025 v1 dominant level-4 class and share (area overlap); OSM shares from T34.
- Pivot geometry, per polygon part >= 1 ha: fill = part area / minimum bounding circle area; hull circularity
  = 4*pi*A_hull / P_hull^2. Pivot-like if fill >= 0.60 and hull circularity >= 0.85 (full circle ~ 1/1; a
  square gives fill 0.64, circularity 0.785, so squares fail). Also: radius of that circle (pivots here are
  roughly 200-500 m radius; reported, not used as a filter). Patch is pivot-like if parts that pass hold >= 50 % of its area.

## Classes (first match wins)
1. Water: SCL water share >= 50 % in any August end scene, or COS 2018 or 2025 dominant class starts with 5.
2. Orchard removal: COS 2018 permanent crop (2.2.*) share >= 50 % and COS 2025 permanent crop share < 50 %.
3. Orchard still mapped, canopy lower: COS 2018 and 2025 permanent crop shares both >= 50 %.
4. Annual crop to young orchard: COS 2018 permanent crop share < 50 % and COS 2025 permanent crop share >= 50 %.
5. Annual crop rotation (2018 summer green, 2025 not): COS 2018 dominant 2.1.* (temporary crop) and
   August 2018 high and August 2025 not high.
   Sub-labels from the series (descriptive, not classes):
   - 2025 spring: high -> "winter/spring crop harvested before August 2025"; low -> "no green crop seen in
     spring or August 2025 (fallow-like)"; mid -> "unclear".
   - August switches: number of high<->low changes across 2018-2025 (mid years skipped). >= 2 = "alternating".
6. Other: everything else (report COS class and T34 orthophoto label).

## Labels
- Observation-derived: values read from Sentinel-2, SCL, COS, OSM (what the map or image shows).
- Unverified interpretation: any reading of why (irrigated maize, fallow, removal by grubbing, pivot rotation).
  No field visit, no LPIS, no farmer data. The T34 orthophoto labels are one AI analyst's visual reading.

## Deviation recorded after the first run (20 Dec 2026)
- Rule 1 said "COS dominant class starts with 5" for water. That is the CORINE numbering. In COS 2018/2025
  level 1 code 5 is forest ("Florestas") and water is code 9 ("Massas de água superficiais", e.g. 9.1.2.3
  Albufeiras de barragens), checked against the `_n4_l` labels in the repo's reference_cos geojsons.
  The first run therefore put one eucalyptus patch (5.1.1.6) in "water" and three COS 9.* patches in "other".
  Rule 1 was corrected to "starts with 9" and the run repeated. No other rule was changed.
- Added after the first run (not a class input): patch medians on the published end scenes (2018-08-18,
  2025-08-21), as a sensitivity column.
