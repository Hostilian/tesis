# T16b pre-registered rule: omission-buffer stratum for the Alqueva accuracy sample

Written 20 Dec 2026 (UTC) before any point of the new sample was drawn or labelled. The T16 sample was never labelled, so replacing it costs nothing in integrity. The author chose "add the strip" on 20 Dec 2026.

Design info looked at before writing this rule (reference maps only, no labels): share of COS new-permanent-crop pixels and OSM new orchard pixels that the published map calls no change and that lie within 30 / 50 / 100 m of a mapped change patch (COS 31 / 40 / 56 %; OSM 23 / 31 / 46 %). The 100 m width was chosen from that table.

## Strata (published map `ndvi_mask.npz`, SHA-256 b97d8874…ab9e, population = joint-valid pixels)
1. increase: map increase (patches >= 1 ha), as T16.
2. decrease: map decrease, as T16.
3. buffer: map no-change pixels whose Euclidean distance (pixel centres, 10 m grid) to the nearest increase or decrease pixel is <= 100 m.
4. no_change_rest: all other map no-change pixels.

Map class of strata 3 and 4 is no_change. Strata are not the same as map classes, so estimation uses the Stehman (2014) general stratified estimators (ratio of stratified totals), not the strata = map classes shortcut.

## Allocation and draw
- n = 75 / 75 / 75 / 200 = 425. Simple random sampling without replacement within strata.
- Seed 20261220, numpy default_rng (PCG64). Point IDs shuffled (ALQ001-ALQ425), carrying no stratum information.
- Unit and response design unchanged from T16 section 5 (10 m pixel, label Aug 2018 -> Aug 2025 change, independent imagery, COS not used as reference, confidence 1-3, no skipping).

## Outputs
Blind sheet, answer key (map_stratum + map_class), design JSON with hashes. The T16 files stay untouched as the superseded design.
