# T39_result: two-year persistence rule on the full Alqueva box and the second box

- **Status:** done. The rule, the comparators, the scores and the decision rule were fixed in `T39_rule.md` (sha256 `11eaef7c98589418e43636ffc4293136a869c675e55d79090414706f9e206611`, written 15:06 UTC on 20 Dec 2026) before any T39 feature was computed. The file was not changed afterwards.
- **Commit:** `8280ef033b0c95391578a110bb89f0f680596de6` (Hostilian/tesis, clean clone). No repo code was edited. The box 2 config is `T10_data/alentejo_box2.json`, copied into `pipeline/case_studies/`. `run` and `evaluate-cos` were rerun for box 2 to get its COS geojsons: 1,696.8 / 928.2 ha, threshold 0.15, the same as T10/T33.
- **Environment:** Python 3.13.18 venv; numpy 2.2.2, scipy 1.15.3, rasterio 1.5.0 (GDAL 3.12.1), shapely 2.2.0, pyproj 3.8.0, unpinned. Run on 20 Dec 2026 (UTC). Earth Search and the DGT OGC API were reachable.
- **Commands** (from a work dir with `out/`):
  ```
  python -I T39_scripts/t39_fetch.py <repo> <repo>/pipeline/case_studies/<case>.json sentinel-handover/T20_data/T20_run.json out   # ~17 s per box
  python -I -W ignore T39_scripts/t39_score.py <repo> alqueva_olive sentinel-handover/T34_data/osm_land_use.geojson out sentinel-handover/T36_data/T36_masks.npz   # 7 s
  python -I -W ignore T39_scripts/t39_score.py <repo> alentejo_box2 sentinel-handover/T38_data/osm_land_use_box2.geojson out   # 5 s
  ```
  The NDVI stacks (`<case>_stack.npz`, about 35 MB each) were not copied here. The first command rebuilds them.
- **Data:** public Sentinel-2 L2A only. The 10 scenes per box are the published pair (2018-08-18 / 2025-08-21) and the eight T20 annual rule scenes (2018-08-13 … 2025-08-13). Both boxes are in tile 29SNC, relative orbit 037, so the items are the same. Ids, baselines, offsets, hrefs and valid shares are in `T39_data/<case>_fetch.json`. Labels: COS 2018 v4 / 2025 v1 (DGT, CC BY) and OSM via Overture 2026-12-16.0 (T34 and T38 snapshots, ODbL, © OpenStreetMap contributors).
- **Privacy:** no parcels, cadastre or owner data. OSM fields appear only by OSM id and in aggregate.

Labels: **[obs]** = observation-derived result (public imagery scored against public maps). **[unverified]** = interpretation that was not checked.

## 1. What was tested

| id | Rule | Origin of the number |
|---|---|---|
| **P2** | g(2024) > 0.08 **and** g(2025) > 0.08, where g(y) = NDVI(Aug y) − NDVI(13 Aug 2018) | T36 R3b, tuned on Alqueva half A, not re-tuned |
| C1 | d_pub > the box's own control_p99 threshold (Alqueva 0.30, box 2 0.15) | published rule |
| C2 | d_pub > 0.12 | T36 R2, tuned on Alqueva half A, not re-tuned |
| P2 (0.05) | as P2 at 0.05 | T36 swap value, sensitivity only |

All rules use SCL water exclusion on the published pair and 1 ha patches (8-connected). Domain D = jointly valid pixels, minus COS 2018 permanent crop and COS 2018 water. **Box 2 is the out-of-sample test.** For Alqueva, half A was used to tune 0.08 and 0.12, so Alqueva is reported as a consistency check only, both for the full box and for T36 half B.

**Checks [obs]:**
- C1 reproduces the published increase pixels exactly in both boxes: Alqueva 226,019 px, 0 px different from `ndvi_mask.npz`; box 2 169,680 px, equal to `increase_pixels_in_patches` in `results.json`.
- On Alqueva, P2, C2 and D match T36 R3b, R2 and D with 0 px different. The half-B scores reproduce T36 table 2.

## 2. Pixel scores [obs]

P / R / F1. The intervals come from a 1 km block bootstrap over D (1,000 replicates, seed 39; 119 blocks in box 2, 117 in Alqueva, 58 in half B).

**Box 2 (out of sample; target shares on D: COS 21.1%, OSM 19.6%)**

| Rule | COS P / R / F1 | F1 95% CI | OSM P / R / F1 | F1 95% CI | Flagged (ha) |
|---|---|---|---|---|---|
| **P2** | **0.762** / 0.657 / **0.706** | 0.611–0.783 | **0.670** / 0.622 / **0.645** | 0.542–0.732 | 1,725.1 |
| C1 (0.15) | 0.747 / 0.633 / 0.685 | 0.596–0.759 | 0.670 / 0.612 / 0.639 | 0.535–0.727 | 1,696.8 |
| C2 (0.12) | 0.725 / 0.663 / 0.692 | 0.602–0.766 | 0.645 / 0.634 / 0.639 | 0.538–0.726 | 1,826.0 |
| P2 (0.05) | 0.701 / 0.682 / 0.691 | 0.599–0.767 | 0.611 / 0.640 / 0.625 | 0.526–0.711 | 1,977.6 |

**P2 minus comparator, box 2 (95% CI):**

| | ΔP vs C2 | ΔF1 vs C2 | ΔP vs C1 | ΔF1 vs C1 |
|---|---|---|---|---|
| COS | **+0.017 to +0.062** | −0.002 to +0.028 | −0.006 to +0.040 | +0.006 to +0.034 |
| OSM | **+0.007 to +0.049** | −0.010 to +0.021 | −0.020 to +0.023 | −0.008 to +0.019 |

**Alqueva (consistency check, not out of sample)**

| Rule | Subset | COS P / R / F1 | OSM P / R / F1 | ΔP vs C2, COS / OSM (95% CI) | ΔF1 vs C2, COS / OSM (95% CI) |
|---|---|---|---|---|---|
| P2 | full box | 0.827 / 0.687 / 0.751 | 0.736 / 0.718 / 0.727 | +0.001 to +0.088 / +0.002 to +0.082 | −0.022 to +0.028 / −0.019 to +0.034 |
| C1 (0.30) | full box | 0.807 / 0.442 / 0.571 | 0.750 / 0.482 / 0.587 | | |
| C2 | full box | 0.787 / 0.714 / 0.749 | 0.698 / 0.744 / 0.720 | | |
| P2 | half B | 0.802 / 0.696 / 0.745 | 0.717 / 0.723 / 0.720 | +0.002 to +0.151 / **−0.001** to +0.132 | −0.023 to +0.065 / −0.025 to +0.068 |
| C1 (0.30) | half B | 0.750 / 0.442 / 0.556 | 0.702 / 0.480 / 0.570 | | |
| C2 | half B | 0.732 / 0.724 / 0.728 | 0.657 / 0.754 / 0.702 | | |

## 3. New fields and false-flag controls [obs]

"New" OSM fields are orchards or vineyards of at least 1 ha that are under 50% COS 2018 permanent crop. A field is detected when at least 50% of its pixels are flagged and missed when under 10% are. The control shares are the flagged share of pixels in each control class.

| | Box 2 P2 | Box 2 C1 | Box 2 C2 | Alq P2 | Alq C1 | Alq C2 |
|---|---|---|---|---|---|---|
| New fields detected / partly / missed | 157 / 13 / 30 (of 200) | 157 / 13 / 30 | 159 / 15 / 26 | 144 / 11 / 21 (of 176) | 105 / 16 / 55 | 148 / 6 / 22 |
| Share of new-field area flagged | 61.7% | 60.8% | 62.9% | 71.7% | 47.7% | 74.2% |
| OSM farmland (not orchard), in D | **17.5%** | 18.6% | 19.0% | **14.2%** | 11.9% | 18.9% |
| COS annual crop in 2018 and 2025, in D | **8.5%** | 10.0% | 10.8% | **10.0%** | 7.8% | 14.1% |
| COS permanent crop in 2018 and 2025 | 13.2% | 12.9% | 13.7% | **50.6%** | 25.6% | 46.1% |
| COS vineyard in 2018 and 2025 | 0.0% | 0.0% | 0.0% | 11.3% | 0.1% | 4.7% |
| OSM vineyards: share flagged / fields ≥ 50% | no OSM vineyards | | | 34.5% / 18 of 54 | 0.5% / 0 | 26.5% / 13 |
| OSM orchards mapped before Aug 2018 (v1): share / fields ≥ 50% | **0.1% / 0 of 84** | 0.2% / 0 | 1.3% / 0 | 10.6% / 6 of 51 | 0.0% / 0 | 9.3% / 7 |

Per-field fractions for every rule are in `T39_data/T39_<case>_fields.csv`.

## 4. Pre-registered decision (P2 against C2) [obs]

| Criterion | Box 2 | Alqueva full | Alqueva half B |
|---|---|---|---|
| (i) precision above C2 for both targets, CI > 0 | yes | yes | no (OSM lower end −0.001) |
| (ii) F1 no worse than C2 by more than 0.03 (CI lower end ≥ −0.03) | yes | yes | yes |
| (iii) false flags no higher than C2: farmland / annual crop / pre-2018 COS permanent crop | yes / yes / yes | yes / yes / **no** (50.6 vs 46.1%) | yes / yes / **no** (59.9 vs 56.9%) |
| **Result** | **holds up** | does not pass | does not pass |

Under the rule fixed in advance, the out-of-sample test (box 2) is the evidence, so **P2 holds up**. The Alqueva rows are consistency checks only.

## 5. What this shows [obs unless marked]

1. **The two-year persistence rule carries over to a box it was not tuned on.** In box 2, P2 at 0.08 has higher precision than the transferred single-pair threshold (+0.7 to +6.2 points, by target) with the same F1. Against stable annual cropland, its false flags are about a fifth lower (8.5% against 10.8%). It flags almost nothing in the 84 orchards mapped before 2018 (0.1%).
2. **The gain is small and depends on the comparator.** Against box 2's own published threshold (C1, 0.15), P2 is not distinguishable on precision for either target. Against COS, its F1 is 0.6 to 3.4 points higher; against OSM, the interval includes 0. In box 2, 0.12 and 0.15 are close, so the three rules flag almost the same fields (157–159 of 200 new fields detected). A paper can claim "persistence raises precision at equal recall"; it cannot claim "persistence finds more young orchards".
3. **In Alqueva, P2 gives the large gain over the published 0.30 threshold** (+0.13 to +0.23 F1 against COS; 144 against 105 new fields detected), and it matches C2 in F1. That gain comes mostly from the lower threshold level, as T36 found, not from the two-year requirement. Alqueva is in sample for 0.08, so this is not independent evidence.
4. **The failure in Alqueva is on orchards that already existed.** Half of the area mapped as permanent crop in both 2018 and 2025 is flagged by P2 (50.6%), against 46.1% for C2 and 25.6% for C1. P2 also flags more of the vineyards (OSM 18 of 54 fields against 13). These are canopies that keep getting greener over two years. That growth is real, but it is not new planting. Box 2 has few young orchards from before 2018 and no OSM vineyards, which is a plausible reason why the problem does not show there [unverified]. Without a planting-date source, the rule cannot tell an orchard planted around 2017 apart from one planted in 2019.
5. **The sweep is descriptive and was not used for the decision** (`T39_data/T39_<case>_sweep.csv`). In box 2, the best COS F1 for P2 is 0.706 at exactly 0.08, and 0.649 against OSM at 0.10. For the single pair, the best values are 0.692 at 0.12 and 0.640 at 0.14. With each rule at its own best threshold, P2 is ahead by 0.002 to 0.014 F1 and 2 to 4 points of precision, in both boxes and against both maps.
6. **The sensitivity value 0.05 is worse in box 2.** Precision falls below C2 (ΔP −0.047 to −0.001 against COS), and 2 pre-2018 orchards cross 50%. So the result depends on using 0.08 (the half-A value) rather than 0.05 (the half-B value), and T36's two halves did not agree on the threshold.

**For the paper:** the strongest honest statement from T39 is the following. A pre-registered two-year persistence rule, tuned on one half of one box and moved unchanged to a second box, held its precision advantage over a single-pair threshold, by a few points with intervals that exclude zero, at no cost in F1. It did not raise recall. Its known failure mode is canopy growth in orchards planted before 2018. This is a modest, robust result, not a dramatic one. A small p-value here would not mean much: the bootstrap intervals above are the right uncertainty statement (see the project stats stance: block bootstrap, no pixel p-values).

## 6. Caveats

- **Baseline mismatch.** g(y) uses the T20 2018 scene (13 Aug, PB 02.08), and d_pub uses the published scene (18 Aug). The domain and the water mask come from the published pair.
- **Box 2 has no OSM vineyards.** The vineyard control there rests on COS 2.2.1 only, and that class is small.
- **The comparators are close in box 2.** C1 (0.15) and C2 (0.12) differ little, so "beats C2" is a narrow test there.
- **Maps are not independent.** COS and OSM agree at F1 0.86–0.90 (T34, T38).
- **Two boxes in one tile and one orbit.** This says nothing about other regions, sensors or years.
- **One August scene per year.** Harvest or irrigation timing on those dates can move a pixel.

## 7. Files

- `T39_rule.md`: the pre-registration.
- `T39_scripts/t39_fetch.py`, `T39_scripts/t39_score.py`.
- `T39_data/T39_<case>_scores.json`: every score, interval, control share and decision flag, plus the checks.
- `T39_data/T39_<case>_masks.npz`: D and each rule's flag mask on the published grid (`P2_0p08`, `C1_own`, `C2_0p12`, `P2_0p05_sens`).
- `T39_data/T39_<case>_fields.csv`: OSM orchard/vineyard fields (≥ 1 ha), with the flagged fraction under each rule.
- `T39_data/T39_<case>_sweep.csv`: the descriptive threshold sweep.
- `T39_data/<case>_fetch.json`: scene ids, baselines, offsets, hrefs and valid shares.

## Deviations and failures

- The first scoring call failed before any score was computed: the script read `threshold.chosen`, but `results.json` names it `threshold.value`. I fixed the key and reran. No rule changed.
- The rule file said C1 should match the published increase mask "within a few pixels". It matched exactly in both boxes. The check uses the pixel flags, not the patch polygons: rasterising the polygons differs by 10,067 px in Alqueva and 5,362 px in box 2, which is a polygon-to-raster effect. Both numbers are logged in the scores JSON.
- No thesis prose was written.
