# T16_result: stratified accuracy sample for the Alqueva change map

**Status: done (design and tools). No points have been labelled.**

- Method: Olofsson et al. 2014, *Good practices for estimating area and assessing accuracy of land change*, RSE 148:42-57, doi:10.1016/j.rse.2014.02.015.
- Map: Alqueva NDVI change 2018-08-18 to 2025-08-21, published grid (EPSG:32629, 10 m, 1014 x 1012 px), threshold 0.30, patches of at least 1 ha, water excluded. Read from `ndvi_mask.npz` (written by `scripts/t03.py`, SHA-256 `b97d8874...ab9e`). Its counts match `T01_data/results.json` exactly (226,019 / 37,239 px).
- Repo commit the mask comes from: `8280ef03` (Hostilian/tesis).
- Python 3.13.18, numpy, pyproj 3.8.0. Seed **20261219**. Re-running the generator gives byte-identical files (checked).
- Labels: [OBS] observation-derived, [CONJ] conjectured planning value, [VER] checked against a published example.

## 1. Strata

Population = the 1,024,579 joint-valid pixels (1,589 pixels with no valid pair are outside the population). One assessment unit = one 10 m pixel.

| Stratum (map class) | Pixels N_h | Weight W_h | Mapped area (ha) | Sample n_h |
|---|---:|---:|---:|---:|
| increase | 226,019 | 0.2206 | 2,260.19 | 75 |
| decrease | 37,239 | 0.0363 | 372.39 | 75 |
| no_change (incl. flags outside 1 ha patches) | 761,321 | 0.7431 | 7,613.21 | 200 |
| **total** | 1,024,579 | 1 | 10,245.79 | **350** |

## 2. Sample size (Olofsson 2014, eq. 13)

n = (Σ W_i S_i / S(Ô))², with S_i = √(U_i (1 − U_i)).

Conjectured user's accuracies [CONJ]: increase 0.80 (from the map's COS precision, 0.807), decrease 0.60, no_change 0.85 (low, because COS recall is only about 0.44, so a lot of real change probably sits in the no-change stratum).

| Target SE of overall accuracy | n |
|---|---:|
| 0.02 | 345 |
| 0.015 | 613 |
| 0.01 | 1,379 |

Used: **n = 350** (0.02 target, rounded up).

## 3. Allocation

Expected SEs for n = 350 under a conjectured reference composition of each stratum [CONJ]: increase stratum 80/2/18 % (inc/dec/no change), decrease 2/60/38 %, no_change 13/2/85 %.

| Allocation inc/dec/no_change | SE OA | SE UA inc | SE UA dec | SE area inc (ha) | SE area dec (ha) |
|---|---:|---:|---:|---:|---:|
| proportional 77/13/260 | 0.020 | 0.046 | 0.141 | 191 | 92 |
| equal 117/117/116 | 0.026 | 0.037 | 0.045 | 253 | 105 |
| 100/100/150 | 0.024 | 0.040 | 0.049 | 229 | 95 |
| **75/75/200 (chosen)** | 0.022 | 0.046 | 0.057 | 210 | 87 |
| 100/50/200 | 0.021 | 0.040 | 0.070 | 203 | 86 |
| 50/50/250 | 0.021 | 0.057 | 0.070 | 208 | 85 |

Why 75/75/200: proportional allocation leaves only 13 decrease points (UA SE 0.14, useless). Moving points into the rare strata helps their user's accuracy but costs area precision, because the SE of the change areas is driven by omitted change inside the large no-change stratum. 75/75/200 keeps both UA SEs below 0.06 and gives an increase-area SE (210 ha) within 4 % of the best option that keeps at least 50 points in each rare stratum (203 ha). It is also the rare-stratum size used in Olofsson's own worked example.

Planning note [CONJ]: under these guesses, the 95 % CI on the adjusted increase area is about ±410 ha. The only cheap way to cut that a lot is an extra "buffer" stratum of no-change pixels next to change patches (Olofsson et al. 2020, RSE 236:111492). It is not included here, because the brief asked for three strata. Adding it means re-drawing the sample, so decide before labelling starts.

## 4. Files

| File | What it is |
|---|---|
| `T16_sample_points.geojson` | 350 points (WGS84 lon/lat), with `point_id`, `map_stratum`, raster `row`/`col`, and UTM 29N pixel-centre `x_utm29n`/`y_utm29n`. This is the answer key: do not look at `map_stratum` while labelling. |
| `T16_labelling_sheet.csv` | Blind sheet, 350 rows, shuffled order. IDs ALQ001-ALQ350 say nothing about the stratum. Columns to fill: `ref_class`, `confidence`, `ref_source_2018`, `ref_date_2018`, `ref_source_2025`, `ref_date_2025`, `interpreter`, `label_date`, `notes`. |
| `T16_design.json` | Strata sizes, eq. 13 numbers, allocation table, conjectured values, seed, input and output SHA-256. |
| `T16_scripts/T16_make_sample.py` | Builds the three files above from `ndvi_mask.npz`. `python -I T16_make_sample.py ndvi_mask.npz <outdir> [--seed 20261219]` |
| `T16_scripts/T16_estimate.py` | Estimator. `python -I T16_estimate.py T16_labelling_sheet.csv T16_sample_points.geojson T16_design.json --out T16_estimates.json`. `--selftest` runs the Olofsson worked example. |

## 5. Labelling rules (response design)

These are defaults to confirm before starting.

- **Unit:** the 10 m pixel containing the point. Label what happened to that pixel between August 2018 and August 2025.
- **ref_class:** exactly one of `increase` (real gain of green vegetation cover, for example a new irrigated orchard or olive grove), `decrease` (real loss, for example clearing, removal, or a field that dried out or was abandoned), `no_change`. Label real change even if it lies in a patch smaller than 1 ha; the map will then count it as an omission, which is what the area correction needs.
- **Sources:** imagery independent of the map, such as DGT orthophotos near both dates and the Sentinel-2 time series around each date. Do not use COS 2018/2025 as the reference, because it is the comparison map. Record the source and image date for each point.
- **confidence:** 1 = sure, 2 = probable, 3 = guess. Do not skip hard points: dropping them biases the estimates. The script refuses blank labels unless you pass `--allow-missing`, and then lists the dropped IDs.
- Keep the GeoJSON closed while labelling (blind interpretation).

## 6. Estimator checks

- **Olofsson 2014 worked example [VER]:** the script reproduces the published figures: OA 0.947 ± 0.018; UA deforestation 0.88 ± 0.07 and PA 0.75 ± 0.21; deforestation area **21,158 ± 6,158 ha**; forest gain 11,686 ± 3,756 ha.
- Variance: every quantity is a ratio of stratified totals, with the general stratified ratio variance (Stehman 2014, *Int. J. Remote Sens.* 35:4923-4939, eq. 27). Without the finite population correction this is the same as Olofsson's eqs. (`--fpc` turns the correction on; with N in the hundreds of thousands it makes no visible difference).
- **Monte Carlo coverage** (2,000 simulated samples from the conjectured composition, 75/75/200): 95 % CIs cover the true value 92-95 % of the time. Lowest is the decrease area at 92.4 %, because only about 4 of the 200 no-change points are expected to be real decreases, so the normal approximation is rough there. Flag this when reporting the decrease area.
- End-to-end run on a simulated filled sheet works; the blank sheet is rejected with a clear message.

## Failures / deviations

- None in the run. Every planning value marked [CONJ] is a guess. The real precision will only be known once the labels are in.


**SUPERSEDED 20 Dec 2026:** the author chose to add an omission-buffer stratum before labelling. Label `T16b_buffer/T16b_labelling_sheet.csv` (425 points) instead of this sheet. See `T16b_buffer/T16b_result.md`.
