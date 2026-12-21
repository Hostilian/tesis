# T46 result: irrigation water demand of the mapped 2018–2025 orchard expansion

**Status: done** (20 Dec 2026). Deterministic: a rerun gives a byte-identical `T46_water.json`.

Labels: **[obs]** computed here from public data, **[pub]** published figure read from a public document, **[asm]** assumption (tagged A-xx, full list in section 7 and in `T46_water.json`), **[unv]** not verified.

## 1. Headline [obs, using the assumptions in section 7]

Water is **gross irrigation (supply at the hydrant), in hm³ per year, with trees at full size**. The 95 % ranges come from a 1 km block bootstrap of the areas. In the FAO column they also include the weather year (2018–2025) and drip efficiency.

| Box | New orchard area that the map detects (ha) | EDIA allocation (hm³/yr) | EDIA dry-year allocation | FAO-56 full demand (hm³/yr) |
|---|---|---|---|---|
| Alqueva (t = 0.30) | 1,055 (721–1,415) | **5.1 (3.5–7.0)** | 5.8 (3.9–7.9) | 10.1 (6.5–14.4) |
| Box 2 (t = 0.15) | 1,075 (745–1,445) | **5.6 (4.0–7.6)** | 6.3 (4.5–8.5) | 10.8 (7.0–15.1) |

- "Detected new orchard" = mapped NDVI increase **∩** COS new permanent crop (not 2.2.x in COS2018v4, 2.2.x in COS2025v1). This is 47 % of the mapped increase at Alqueva and 63 % in box 2.
- Per hectare, that is about 4,900 m³/ha (Alqueva) and 5,200 m³/ha (box 2) under EDIA allocations. FAO-56 full demand is about 9,600 and 10,000 m³/ha.
- Spread over each whole ~102 km² box, the EDIA figure equals a layer of about 50–55 mm of water a year.
- **How much of the real expansion the map captures:** COS shows 2,391 ha (Alqueva) and 1,698 ha (box 2) of new permanent crop in total. Under EDIA rates that is 12.0 hm³/yr (9.0–15.1) and 9.1 hm³/yr (6.6–12.0). The map-detected share of that water is **43 % at Alqueva and 62 % in box 2**. The rest is new orchard that the map misses, mainly fields that were already green in August 2018 and some young trees (section 4).

## 2. Data and code

| Item | Value |
|---|---|
| Area masks | Rebuilt with the repo's own functions (`pipeline.src.case_study`) at Hostilian/tesis `8280ef03`, at the published thresholds. Asserted equal to the published areas: Alqueva 2,260.19 / 372.39 ha, box 2 1,696.80 / 928.17 ha |
| COS | Alqueva: repo `reference_cos2018v4/2025v1.geojson`. Box 2: fetched from `ogcapi.dgterritorio.gov.pt` (418 / 461 polygons, saved in `T46_data/`). COS Série 2 level-4 labels are read from the `n4_l` field, e.g. 2.2.3.3 "Olival em sebe", 2.2.2.2 "Pomares em copa de alta densidade" |
| Weather | NASA POWER v10 zarr on AWS (`s3://nasa-power`, anonymous HTTPS). MERRA-2 daily Tmax/Tmin/Tdew/WS2M, SYN1deg all-sky shortwave, IMERG daily rain, 2015–2025 |
| Station check | NOAA GSOD Beja, WMO 08561 + 08562 (`s3://noaa-gsod-pds`), 2018–2024 |
| EDIA | PAUA 2025 rev2 (edia.pt, Aug 2025) Annex I/IV/V, read through WebFetch. edia.pt is blocked for curl, so there is no PDF hash [pub] |
| FAO-56 | Allen et al. 1998, Tables 12 and 22 read from fao.org (x0490e0b, x0490e0e). The almond row of Table 11 was not found in the fetched page text (A-05) |
| Python | 3.13.18, numpy 2.5.3, pandas 3.0.5, xarray 2026.12.0, zarr 3.4.2, rasterio 1.5.2 |
| Run | `scripts/reproduce.sh` (fetch about 6 s, area rebuild about 30 s, water model about 1 s) |

## 3. Reference ET0 and rainfall [obs]

| Year | ET0 PM, bias-corrected (mm) | ET0 raw MERRA-2 | Hargreaves | IMERG rain (mm) | Olive net irrigation, FAO (mm) | Almond net (mm) |
|---|---|---|---|---|---|---|
| 2018 | 1,255 | 1,366 | 1,341 | 759 | 558 | 834 |
| 2019 | 1,454 | 1,576 | 1,433 | 437 | 893 | 1,058 |
| 2020 | 1,332 | 1,445 | 1,391 | 593 | 683 | 932 |
| 2021 | 1,373 | 1,491 | 1,399 | 412 | 782 | 1,004 |
| 2022 | 1,423 | 1,540 | 1,448 | 550 | 775 | 948 |
| 2023 | 1,506 | 1,623 | 1,486 | 349 | 893 | 1,069 |
| 2024 | 1,414 | 1,536 | 1,444 | 568 | 777 | 1,015 |
| 2025 | 1,378 | 1,493 | 1,424 | 792 | 784 | 1,063 |

All rows are Alqueva. Box 2 is within 1 % on ET0, because both boxes fall in the same MERRA-2 cell. Its IMERG rain is 1–10 % higher. Means over 2018–2025: ET0 1,392 mm, rain 558 mm.

- **Station check (`T46_station_check.json`):** over 2,544 days, MERRA-2 Tmax runs 1.84 °C above the Beja station, while Tmin, Tdew and wind agree to within 0.35 °C and 0.04 m/s. ET0 from station inputs is 0.907 × the MERRA-2 ET0, so Tmax is bias-corrected (A-01b). Station-input ET0 per year is 1,275–1,462 mm.
- IMERG and MERRA-2 rain agree on which years are wet and dry. The 1971–2000 IPMA normal for Beja is 571.8 mm [pub], close to the 558 mm IMERG mean.
- GSOD rainfall is not usable: station 08562 reports 0 mm for 2023. It is not used.

## 4. Area split [obs]

| ha | Alqueva | Box 2 |
|---|---|---|
| Mapped increase (published) | 2,260.19 | 1,696.80 |
| … on COS new permanent crop | **1,054.94** | **1,075.16** |
| … on orchards already in COS2018 ("canopy growth") | 938.65 | 252.55 |
| … on land that is not permanent crop in 2025 | 266.60 | 369.09 |
| Detected new orchard by type: olive hedgerow (2.2.3.3) | 597.11 | 463.66 |
| … orchard canopy, high density (2.2.2.2) | 423.84 | 235.41 |
| … orchard hedgerow (2.2.2.3) | 33.87 | 376.09 |
| … olive canopy, high density (2.2.3.2) | 0.12 | 0 |
| All COS new permanent crop (mapped or not) | 2,394.78 | 1,698.31 |
| … of which green in Aug 2018 (NDVI ≥ 0.50, A-11) | 227.80 | 389.05 |
| … of which flagged *decrease* by the map | 58.05 | 377.84 |
| Detected new orchard that was green in Aug 2018 | 0.0 | 0.4 |
| Detected new orchard first crossing +0.30 in 2022–25 (young in 2025, T20) | 595.98 | n/a |

What this means for water:
- **The detected area is almost all net-new demand.** By construction (ΔNDVI > threshold), the map only picks up orchards planted on land that was dry in summer 2018: 0 of 1,055 ha and 0.4 of 1,075 ha were green in August 2018. So gross and net extra demand are the same for the detected area.
- The conversions it misses include fields that were already irrigated, such as maize, and then became orchards. In box 2, 378 ha of COS new orchard is flagged as *decrease*. T40 checked 27 of these fields (251 ha) on orthophotos: most are hedgerows planted in 2019–20 on pivot-irrigated summer crops, and only 8 look young. On such fields the net extra demand is smaller than the orchard allocation, because the land was already irrigated. The prior crop's water use is not known, so no net figure is given for them.

## 5. Other terms [obs]

| hm³/yr (95 %) | Alqueva | Box 2 |
|---|---|---|
| Maturation of orchards already present in 2018 (A-14, upper bound), EDIA | 2.0 (1.3–2.8) | 0.4 (0.2–0.8) |
| … FAO-56 | 4.5 (2.8–6.4) | 1.1 (0.4–2.2) |
| Detected new + maturation, EDIA | 7.1 (5.5–9.0) | 6.1 (4.3–8.0) |
| Detected new + maturation, FAO-56 | 14.6 (10.1–19.6) | 11.9 (7.8–16.4) |
| Detected new, **2025 state** (young trees at young rates, A-15), EDIA | 3.6 (2.2–5.1) | n/a (no annual series for box 2) |
| … FAO-56 | 7.0 (4.2–10.3) | n/a |
| All COS new permanent crop, FAO-56 | 23.3 (16.0–31.0) | 17.2 (11.5–23.8) |

Sensitivity tests (point values):
- **Orchards treated as olives (A-09):** if every COS "Pomares" area were olive hedgerow (3,700 m³/ha) instead of almond, the EDIA figure falls from 5.14 to 3.90 hm³/yr at Alqueva (−24 %) and from 5.63 to 3.98 hm³/yr in box 2 (−29 %).
- **FAO-56 without the Kc climate adjustment (eq. 62/65):** net irrigation falls from 768 to 669 mm for olive and from 990 to 893 mm for almond (Alqueva).
- **FAO-56 with raw MERRA-2 Tmax (no bias correction):** net irrigation rises to 853 mm for olive and 1,087 mm for almond.

## 6. EDIA context [pub]; not computed from the map

- **PAUA 2025 irrigation volumes:** 562.4 hm³ planned for irrigation (419.3 benefited area + 68.6 precarious + 27.0 direct + 47.5 neighbouring schemes). The concession allows 590 hm³/yr for irrigation. The 2023 client report gives 552.8 hm³ consumed by all client groups.
- **The two boxes against that total:** their detected new orchards need about 10.8 hm³/yr under EDIA rates (5.1 + 5.6), or 1.9 % of the 2025 planned irrigation volume. All COS new orchards in both boxes need 21.1 hm³/yr (3.8 %).
- **Rough upscaling (context only, not a map result):** EDIA's Anuário 2025 reports permanent crops growing from 59,172 ha (2018) to 98,162 ha (2025), +38,990 ha (read by hand earlier, see project memory). At the boxes' EDIA-weighted rate of 4,900–5,400 m³/ha, that is about 190–210 hm³/yr at maturity, roughly a third of the 590 hm³ concession. This assumes the boxes' olive/almond mix holds across EFMA [unv].
- **EDIA allocations against FAO-56:** they are 43 % of FAO-56 full demand for hedgerow olive (3,700 vs 8,535 m³/ha) and 58 % for almond (6,400 vs 11,003). That fits the Agro.Ges study for OLIVUM and Portugal Nuts (reported by Agroportal / Vida Rural, 27 Dec 2024), which says current EFMA allocations are below what olive and almond need. That article gives no numbers [pub].
- **Which figure to use:** the EDIA column is the realistic supply figure. FAO-56 is a no-stress upper limit.

## 7. Assumptions (also in `T46_water.json`)

- A-01: ET0 is computed with FAO-56 Penman-Monteith (eq. 6), daily. Inputs are NASA POWER grid cells, not station data.
- A-01b: MERRA-2 Tmax is lowered by 1.84 °C, the 2018–2024 mean difference to the Beja GSOD station.
- A-02: Elevation 150 m, albedo 0.23, soil heat flux G = 0.
- A-03: Rain comes from IMERG. Days with P < 0.2 ET0 count as zero effective rain. No runoff.
- A-04: Olive Kc 0.65 / 0.70 / 0.70, stages 30/90/60/90 days from 1 March. Kc is 0.65 outside the season. Hedgerow and canopy olives use the same curve.
- A-05: Almond Kc 0.40 / 0.90 / 0.65, stages 20/70/120/60 days from 1 March. The stage lengths are recalled from Table 11 and not re-read [unv]. Kc is 0.20 after leaf fall.
- A-06: Kc mid and Kc end are adjusted with the eq. 62/65 form, h = 4 m for olive and 5 m for almond. The equations are images on the FAO page, so the formula is the standard published form; the page text confirms the inputs and the (h/3)^0.3 term.
- A-07: Soil water holding capacity is 140 mm/m. Root depth Zr is 1.2 m for olive and 1.0 m for almond. Depletion fraction p is 0.65 for olive and 0.40 for almond. Each irrigation refills the soil to field capacity once depletion passes RAW. The balance spins up from 1 January 2015.
- A-08: Drip efficiency is 0.90 (point values) and uniform 0.85–0.95 in the bootstrap.
- A-09: COS "Pomares" (2.2.2.x) are treated as almond.
- A-10: The EDIA column uses PAUA 2025 allocations. These are supply caps, not metered use.
- A-11: Aug-2018 NDVI ≥ 0.50 counts as a summer-irrigated crop before planting.
- A-12: The block bootstrap uses the T06/T33 method (1 km blocks, 2,000 replicates, seed 1, sum form). Its RNG stream also draws the weather year and efficiency, so its replicates are not the same draws as T06. It covers spatial sampling only, not classification error, so it is a lower bound.
- A-13: Vineyards (≤ 4 ha per box) are left out.
- A-14: Maturation is the adult rate minus the young rate on increase pixels over orchards already mapped in 2018. It is an upper bound.
- A-15: Pixels that first crossed +0.30 in 2022–2025 count as young trees in 2025 (Alqueva only).

## 8. Limits

- **Classification error is not in the intervals.** The intervals cover where in the box the change falls, the weather year and drip efficiency. Map omission is shown separately as the detected-vs-COS ratio (43 % / 62 %). The T16 and T35 labelling sheets are still unlabelled, so there is no area estimate corrected for map error yet. Once uE labels them, the Olofsson estimate could replace the COS-based split.
- **COS is a reference map, not ground truth.** Its minimum mapping unit is 0.5 ha.
- **Species is assumed, not observed.** No public layer gives the orchard species, so "Pomares" = almond is an assumption (A-09); the sensitivity in section 5 shows its weight.
- **Allocations are caps, not metered use.** EDIA's per-parcel metered consumption is not public. Real use can be below the allocation in wet years. Section 6 gives the dry-year caps.

## 9. Files

- `T46_result.md` (this note)
- `T46_scripts/`
  - `fetch_climate.py`, `t46_areas.py`, `t46_station_check.py`, `t46_water.py`
  - `reproduce.sh`
- `T46_data/`
  - Weather: `T46_daily_<case>.csv`, `T46_climate_fetch.json`, `gsod/` (station CSVs 2018–2024)
  - Areas and cross-check: `T46_area_split.json`, `T46_<case>_blocks.csv` (per-block pixel counts), `T46_<case>_pixels.npz` (masks), `T46_station_check.json`
  - Water: `T46_et0_annual.csv`, `T46_rates.csv`, `T46_water.json` (all quantities, point + 2.5/50/97.5 %, assumptions), `T46_bootstrap_draws.csv.gz` (2,000 draws per box)
  - COS: `T46_alentejo_box2_cos2018v4.geojson` and `T46_alentejo_box2_cos2025v1.geojson` (DGT, CC BY)

SHA-256:
- `T46_water.json`: `2dc8a3b153853b68e7e6697d9768e9c60716537256df39fc6148d2b03c9ed9bc (rerun after adding the `mask` key and the dry/green-2018 split; earlier values unchanged)`
- `T46_area_split.json`: `8dfba23e2b45c3f0e56caad4e5f6df14f4b8fd4c8d3aa235336895b3265b5d68`
- `T46_et0_annual.csv`: `e5f6dbb9c0d7711a3fc130c6fc3e36c2ef64c13824a1c8175fc72926bbced479`

## 10. Add-on: Alqueva demand by establishment year [obs]

Added 20 Dec for the manuscript's water figure. Script: `T46_scripts/t46_by_year.py`. Outputs: `T46_data/T46_alqueva_by_first_year.csv` and `T46_alqueva_cumulative_by_year.csv`.

**How the year is defined.** It is the first year in which a pixel's August NDVI crossed +0.30 against 2018 (T20 annual series, published end scenes). This is a proxy for when an orchard became established, and it usually comes one to three years after planting.

**Which area.** Detected new orchard only (mapped increase ∩ COS new permanent crop), 1,054.94 ha in total. 21.64 ha never crossed in the annual series. Box 2 has no annual series. T47's establishment-year output wasn't finished when this was written, so it isn't used here.

**What the numbers mean.** Demand is for full-grown trees, using EDIA adult allocations or FAO-56 mean gross rates (2018–2025 weather, 0.90 efficiency). Intervals are a 1 km block bootstrap of area only (2,000 replicates, seed 1). Weather and efficiency are not drawn in this add-on.

Cumulative, for orchards established up to each year:

| Up to year | Area (ha) | EDIA (hm³/yr, 95 %) | FAO-56 (hm³/yr, 95 %) |
|---|---|---|---|
| 2019 | 15.1 | 0.09 (0.01–0.21) | 0.16 (0.03–0.36) |
| 2020 | 112.4 | 0.48 (0.21–0.81) | 1.01 (0.42–1.76) |
| 2021 | 437.3 | 2.26 (1.09–3.60) | 4.32 (2.21–6.66) |
| 2022 | 651.3 | 3.06 (1.72–4.55) | 6.16 (3.59–8.87) |
| 2023 | 771.2 | 3.59 (2.12–5.16) | 7.26 (4.41–10.34) |
| 2024 | 901.8 | 4.34 (2.84–6.00) | 8.61 (5.73–11.81) |
| 2025 | 1,033.3 | 5.03 (3.41–6.79) | 9.93 (6.74–13.30) |

The 2021 cohort is the largest: 324.9 ha, 1.78 hm³/yr under EDIA rates.

## 11. Addendum: demand on the persistence-rule map P2 [obs]

Added 20 Dec. The paper's primary map is now T39's frozen rule P2: g2024 > 0.08 and g2025 > 0.08 against the 13 Aug 2018 annual scene, joint-valid, not SCL water, patches ≥ 1 ha.

**Method.** The masks are read from `T39_data/T39_<case>_masks.npz` (key `P2_0p08`). The same grid is confirmed: T39's `C1_own` mask equals the T46 published increase mask pixel for pixel in both boxes. Everything else is unchanged from sections 1–7: COS split, rates, assumptions A-01 to A-14, and the bootstrap (2,000 replicates, seed 1).

**Files.**
- Scripts: `T46_scripts/t46_p2.py`, then `T46_MASK=_P2 python -I t46_water.py T46_data`.
- Outputs: `T46_P2_area_split.json`, `T46_<case>_P2_blocks.csv`, `T46_water_P2.json`, `T46_bootstrap_draws_P2.csv.gz`.

| | Alqueva, P2 | Alqueva, published 0.30 | Box 2, P2 | Box 2, published 0.15 |
|---|---|---|---|---|
| Flagged area (ha) | 3,856.31 | 2,260.19 | 1,725.07 | 1,696.80 |
| … on COS new permanent crop (ha) | **1,635.99** | 1,054.94 | **1,115.70** | 1,075.16 |
| … on orchards already in COS2018 (ha) | 1,858.12 | 938.65 | 259.98 | 252.55 |
| … on other land (ha) | 362.20 | 266.60 | 349.39 | 369.09 |
| Detected new orchard that was green in Aug 2018 (ha) | 24.61 | 0.0 | 1.63 | 0.4 |
| **Detected new orchard, EDIA (hm³/yr, 95 %)** | **8.2 (6.0–10.7)** | 5.1 (3.5–7.0) | **5.9 (4.1–7.9)** | 5.6 (4.0–7.6) |
| Detected new orchard, FAO-56 | 15.9 (10.7–21.9) | 10.1 (6.5–14.4) | 11.2 (7.3–15.7) | 10.8 (7.0–15.1) |
| Maturation term (A-14, upper bound), EDIA | 4.2 (3.0–5.5) | 2.0 (1.3–2.8) | 0.45 (0.17–0.82) | 0.4 (0.2–0.8) |
| Share of all-COS-new-orchard water captured (EDIA) | **69 %** | 43 % | **64 %** | 62 % |

Notes:
- The area that enters the water calculation (1,634.17 ha at Alqueva) is 1.82 ha smaller than the COS new-orchard row, because vineyard is left out (A-13).
- **Box 2:** P2 gives almost the same answer as the calibrated 0.15 flags (+4 % water).
- **Alqueva:** P2 detects 55 % more new orchard than the 0.30 flags, and the captured share rises from 43 % to 69 %. P2 also flags twice as much existing-orchard area (1,858 ha). That is canopy growth, so the maturation term doubles. As before, the maturation term is an upper bound and is not part of the headline.
- **Not done for P2:** the 2025-state and establishment-year breakdowns (sections 5 and 10) use T20's first-crossing year, which exists only for the published patches. T47 defines an establishment year for P2 flags, but T47 had no result when this was written. The T47 window has not been run yet.

## 12. Addendum: demand on the LightGBM map M1 (T45), with formerly irrigated land kept separate [obs]

Added 20 Dec. T45's frozen LightGBM model M1 is now the paper's primary map.

**Masks.** From `T45_data/T45_masks.npz`, keys `alq_M1_lgbm_F1` and `box2_M1_lgbm_F1`.
- Alqueva uses out-of-fold cross-validation predictions. Box 2 is the unchanged transfer.
- Same grid: the npz's `alq_B030` and `box2_B015` equal the T46 published increase masks pixel for pixel.

**Method.** Same COS split, rates and bootstrap as sections 1–7, plus one new split. Detected new orchard is divided by Aug-2018 NDVI (A-11):
- **dry in summer 2018** (< 0.50): net-new demand;
- **green in summer 2018** (≥ 0.50): an irrigated summer crop before planting.

For the green land, gross demand is reported alongside a net range (A-16). The net subtracts the prior crop's EDIA allocation, from sunflower (4,900 m³/ha) to maize (8,200 m³/ha), PAUA 2025 Annex I [pub].

**Files.**
- Scripts: `T46_scripts/t46_mask.py` (works for any mask npz), then `T46_MASK=_M1 python -I t46_water.py T46_data`.
- Outputs: `T46_M1_area_split.json`, `T46_<case>_M1_blocks.csv`, `T46_water_M1.json`, `T46_bootstrap_draws_M1.csv.gz`.
- The published and P2 runs were repeated with the new split, so `T46_water.json` and `T46_water_P2.json` now also hold the Q1a/Q1b keys.

All water figures are hm³/yr with 95 % intervals.

| | Alqueva, M1 | Alqueva, P2 | Alqueva, 0.30 | Box 2, M1 | Box 2, P2 | Box 2, 0.15 |
|---|---|---|---|---|---|---|
| Flagged area (ha) | 3,876.27 | 3,856.31 | 2,260.19 | 1,766.18 | 1,725.07 | 1,696.80 |
| … on COS new permanent crop (ha) | **2,135.17** | 1,635.99 | 1,054.94 | **1,407.87** | 1,115.70 | 1,075.16 |
| …… dry in Aug 2018 (ha) | 1,960.12 | 1,611.38 | 1,054.94 | 1,167.10 | 1,114.07 | 1,074.76 |
| …… green in Aug 2018 (ha) | 175.05 | 24.61 | 0.0 | 240.77 | 1.63 | 0.40 |
| … on orchards already in COS2018 (ha) | 1,670.01 | 1,858.12 | 938.65 | 291.29 | 259.98 | 252.55 |
| … on other land (ha) | 71.09 | 362.20 | 266.60 | 67.02 | 349.39 | 369.09 |
| **New orchard on dry land, EDIA (net-new)** | **9.7 (7.3–12.4)** | 8.1 (5.8–10.5) | 5.1 (3.5–7.0) | **6.1 (4.3–8.2)** | 5.9 (4.1–7.9) | 5.6 (4.0–7.6) |
| New orchard on dry land, FAO-56 | 19.0 (13.0–25.6) | 15.7 (10.5–21.6) | 10.1 (6.5–14.4) | 11.7 (7.6–16.4) | 11.2 (7.3–15.7) | 10.8 (7.0–15.1) |
| New orchard on formerly green land, gross EDIA | 1.1 (0.3–2.1) | 0.16 | 0 | 1.5 (0.7–2.4) | 0.01 | 0.002 |
| … net EDIA, prior sunflower / prior maize | +0.25 / −0.33 | +0.04 / −0.05 | 0 | +0.30 / −0.50 | ~0 | ~0 |
| All detected new orchard, gross EDIA | 10.8 (8.0–13.7) | 8.2 (6.0–10.7) | 5.1 (3.5–7.0) | 7.6 (5.5–10.0) | 5.9 (4.1–7.9) | 5.6 (4.0–7.6) |
| All detected new orchard, gross FAO-56 | 20.9 (14.4–28.1) | 15.9 (10.7–21.9) | 10.1 (6.5–14.4) | 14.3 (9.5–19.7) | 11.2 (7.3–15.7) | 10.8 (7.0–15.1) |
| Maturation term (A-14, upper bound), EDIA | 3.6 (2.6–4.6) | 4.2 (3.0–5.5) | 2.0 (1.3–2.8) | 0.56 (0.25–0.96) | 0.45 (0.17–0.82) | 0.4 (0.2–0.8) |
| Share of all-COS-new-orchard water captured (gross EDIA) | **90 %** | 69 % | 43 % | **83 %** | 64 % | 62 % |

Notes:
- Water areas leave out vineyard (A-13): Alqueva M1 is 2,132.2 ha, not 2,135.17.
- **Net-new demand on the M1 map:** 9.7 hm³/yr at Alqueva and 6.1 hm³/yr in box 2, under EDIA allocations, with trees at full size.
- **Formerly green land:** 175 ha (Alqueva) and 241 ha (box 2). Of the 27 T40 fields, M1 flags 17, per T45. Gross demand on this land is 1.1 and 1.5 hm³/yr. Its net change against the prior summer crop is close to zero: −0.5 to +0.3 hm³/yr depending on the prior crop. Under EDIA allocations, converting maize to olive or almond lowers the allocation per hectare. Converting sunflower to almond raises it.
- **Alqueva caveat:** M1 at Alqueva is out-of-fold, but it was trained against the same COS that defines "new orchard" here. The 90 % captured share is therefore not independent of the training labels. Box 2's 83 % is a pure transfer.
- **Not done yet:** the T47 window. T47_result.md did not exist when this was written.

## 13. Addendum: demand on the T47 pilot window (P2, 2,977 km²) [obs]

Added 20 Dec, once `T47_result.md` existed.

**Inputs.**
- Map: T47's P2 flags in domain D (new land: not COS2018 permanent crop, not water), on COS 2025 permanent crop. Source: `T47_data/T47_masks.npz`.
- Crop type: COS 2025 level-4 classes rasterised on W. They agree with T47's `c25perm` mask on 100.0000 % of pixels.
- Aug-2018 greenness: read from the P2 baseline scene, S2B 2018-08-13.
- Rates: Alqueva rates from sections 3 and 7. Most of W is in the same MERRA-2 cell, and nothing was refetched for W [asm].

**Uncertainty.** 2 km block bootstrap (750 blocks, the T47 CI block size), 2,000 replicates, seed 1. Weather year and efficiency are drawn as before.

**Coverage.** W contains both 10 km boxes. M1 (T45) was not run on W, so this section is P2 only.

**Files.** `T46_scripts/t46_t47window.py` writes `T46_data/T46_T47window_water.json`. COS 2025 for W comes from `T47_scripts/t47_cos_fetch.py` (cos2025v1 only, about 40 s) and is not copied.

| Window W | Value (95 %) |
|---|---|
| P2 new orchard on COS new permanent crop (ha, vineyard excluded) | **18,436 (16,163–20,622)** |
| … dry in Aug 2018 / green in Aug 2018 (ha) | 18,393 / 43 |
| … by COS 2025 type (ha) | hedgerow olive 9,255; canopy orchard 7,121; hedgerow orchard 1,356; canopy olive 680; low-density 23 |
| **Demand, EDIA allocations (hm³/yr, full-size trees)** | **90.7 (79.2–102.5)** |
| Demand, FAO-56 full demand | 178.3 (132.7–216.4) |
| Formerly green land: gross / net EDIA, prior sunflower to maize | 0.26 / −0.09 to +0.05 |
| All COS new permanent crop in D (ha / EDIA hm³/yr) | 31,894 / 153.1 (136.8–170.0) |
| Share of COS-new-orchard water that P2 captures | **59 %** |
| Maturation on P2 flags over COS2018 orchards (A-14, upper bound), EDIA | 37.6 (32.3–43.2) |

Cumulative demand by T47 establishment year (first year the gain stays above 0.08), EDIA / FAO-56 in hm³/yr:

| Established up to | Area (ha) | EDIA | FAO-56 |
|---|---|---|---|
| 2019 | 1,416 | 5.9 (4.1–7.8) | 12.7 (7.8–18.0) |
| 2020 | 5,222 | 22.1 (17.6–26.2) | 47.2 (31.9–61.6) |
| 2021 | 7,987 | 34.1 (28.2–39.8) | 72.5 (50.5–92.5) |
| 2022 | 10,439 | 46.6 (39.3–53.4) | 96.5 (69.0–121.3) |
| 2023 | 13,426 | 62.8 (54.5–71.6) | 126.9 (92.9–156.3) |
| 2024 | 18,436 | 90.7 (79.2–102.5) | 178.3 (132.7–216.4) |

P2 has no flags in a 2025 cohort or without a year. For the P2 window, `T46_T47window_water.json` was rerun with a `map` key and a 2025/no-year cohort added; earlier values are unchanged.

Notes:
- **EDIA context [pub]:** 90.7 hm³/yr is about 16 % of the 2025 planned irrigation volume (562.4 hm³) and 15 % of the 590 hm³ concession. That applies to full-size trees on P2-detected new orchards in this window only.
- **Comparison with T47's canopy estimate:** T47 section 6 puts the window's still-to-come demand at about 34–67 hm³/yr. That is a different quantity: the extra demand from canopy growth of trees already planted, based on a linear canopy-to-water assumption. The demand figures here assume all trees are full-size and do not depend on that assumption.
- **Why almost no green land here:** P2's baseline is the 13 Aug 2018 scene. Orchards planted on fields that were green then rarely reach a gain above 0.08, so P2 hardly ever flags them (43 ha). This is the same blind spot as the published flags. M1 is what recovers these fields in the boxes (section 12).

## 14. Addendum: regional demand on the T47 window with M1 (the paper's headline map) [obs]

Added 20 Dec.

**Inputs.**
- Flags: frozen T45 M1 applied to W by T47. Source: `T47_data/T47_ml_masks.npz`, keys `M1` and `est_M1`; rule in `T47_ml_rule.md`.
- New land: T47 domain D on COS 2025 permanent crop.
- Everything else as in section 13: COS 2025 types, Aug-2018 greenness from the 13 Aug 2018 scene, Alqueva rates, 2 km block bootstrap (2,000 replicates, seed 1, weather year and efficiency drawn).

**Command.** `python -I t46_t47window.py <handover> <cos_dir> T46_data M1` writes `T46_data/T46_T47window_water_M1.json`.

| Window W, M1 | Value (95 %) | P2, for comparison |
|---|---|---|
| M1 new orchard on COS new permanent crop (ha, vineyard excluded) | **23,453 (20,775–26,133)** | 18,436 |
| … dry in Aug 2018 (ha) | 21,497 (18,947–24,006) | 18,393 |
| … green in Aug 2018, already irrigated (ha) | 1,956 (1,415–2,594) | 43 |
| … by COS 2025 type (ha) | hedgerow olive 11,486; canopy orchard 8,969; hedgerow orchard 1,825; canopy olive 1,114; low-density 59 | |
| **Net-new demand: new orchard on dry land, EDIA (hm³/yr, full-size trees)** | **105.8 (92.5–119.2)** | 90.4 |
| New orchard on dry land, FAO-56 full demand | 208.1 (155.0–252.5) | 177.8 |
| Formerly green land: gross EDIA | 9.5 (6.7–12.8) | 0.26 |
| … net EDIA, prior sunflower / prior maize (A-16) | −0.1 (−0.9 to +0.7) / −6.5 (−8.9 to −4.7) | ~0 |
| All detected new orchard, gross EDIA | 115.3 (101.2–129.3) | 90.7 |
| All detected new orchard, gross FAO-56 | 226.9 (169.1–275.4) | 178.3 |
| All COS new permanent crop in D, EDIA | 153.1 (136.8–170.0) | same |
| Share of COS-new-orchard water captured (gross EDIA) | **75 %** | 59 % |
| Maturation on M1 flags over COS2018 orchards (A-14, upper bound), EDIA | 32.1 (27.5–36.6) | 37.6 |

Cumulative demand by M1 establishment year (`est_M1`, T47 definition applied to M1 flags), all detected new orchard, in hm³/yr:

| Established up to | Area (ha) | EDIA | FAO-56 |
|---|---|---|---|
| 2019 | 1,368 | 5.7 (3.9–7.6) | 12.3 (7.4–17.4) |
| 2020 | 5,148 | 21.8 (17.3–25.9) | 46.5 (31.3–60.8) |
| 2021 | 7,912 | 33.8 (28.0–39.4) | 71.8 (50.0–91.7) |
| 2022 | 10,371 | 46.3 (39.0–53.1) | 95.9 (68.4–120.4) |
| 2023 | 13,339 | 62.5 (54.1–71.2) | 126.1 (92.3–155.5) |
| 2024 | 18,147 | 89.2 (77.9–100.6) | 175.4 (130.4–213.0) |
| 2025 | 19,421 | 95.3 (83.3–107.4) | 187.7 (139.9–227.9) |
| No establishment year | 4,032 | 20.1 (16.5–24.2) | n/a |

Notes:
- **What "no establishment year" means.** These are M1 flags where NDVI never stayed above 2018 + 0.08. The split is 2,140 ha dry in 2018 and 1,892 ha green in 2018 (section 15). My earlier statement that most of this area was already-irrigated land was wrong. Their demand is gross.
- **Regional headline, model-based.** Net-new irrigation demand of the new orchards M1 detects on land that was dry in 2018 is about **106 hm³/yr (92–119) at EDIA allocations**, and about 208 hm³/yr at FAO-56 full demand. This assumes full-size trees and covers this 2,977 km² window of the Alqueva perimeter.
- **EDIA context [pub]:** 106 hm³/yr is about 19 % of the 2025 planned irrigation volume (562.4 hm³) and 18 % of the 590 hm³ concession.
- **What the intervals leave out:** map error. M1's held-out precision on W is 0.95 (T47 section 11), so false positives are small, but omission (25 % of COS-new water) is reported only as the capture share.

## 15. Gap check: 105.8 against 95.3 hm³/yr (M1, window W) [obs]

Added 21 Dec, in answer to a question from the paper thread. The headline dry-land demand (105.8) is larger than the cumulative total with a planting year by 2025 (95.3). Split of the M1 window demand (EDIA, full-size trees, point values; `T46_T47window_water_M1.json` keys `dry_dated_*`, `dry_undated_*`, `green_dated_*`, `green_undated_*`):

| Aug-2018 state | Dated (year 2019–2025) | Undated (no year) | Total |
|---|---|---|---|
| Dry | 94.90 hm³/yr (19,357 ha) | 10.94 (2,140 ha) | **105.83** (21,497 ha) |
| Green (irrigated) | 0.40 (64 ha) | 9.11 (1,892 ha) | 9.51 (1,956 ha) |
| **Total** | **95.29** (19,421 ha) | **20.05** (4,032 ha) | **115.34** (23,453 ha) |

**The gap.** 105.83 − 95.29 = 10.54 hm³/yr. This equals the undated dry-land demand (10.94) minus the dated green-land demand (0.40).

**Answers to the two questions.**
1. *Is the gap a bookkeeping error?* No. The 105.8 headline is dry land over all years. The 95.3 cumulative is all land, but only with a planting year. The two sets differ in both land type and whether a year is known.
2. *Does the cumulative include the 1,956 ha of formerly green land?* Only partly. The cumulative includes 64 ha of it (0.40 hm³/yr). The other 1,892 ha have no year and sit in the undated group.

**Corrections to earlier text.**
- Section 14 said the undated 4,032 ha was probably mostly already-irrigated land. That is wrong. The undated area is 2,140 ha dry in 2018 and 1,892 ha green in 2018, so it is split roughly evenly.
- Section 14 said the 1,956 ha of green land was a subset of the undated 4,032 ha, marked unverified. It is not a subset. Its 64 ha dated and 1,892 ha undated make up the 1,956 ha.

**What the undated dry land is.** The 2,140 ha of dry-2018 new orchard (10.9 hm³/yr) is flagged by M1 and is COS new permanent crop in 2025, but its NDVI gain never stayed above 2018 + 0.08 in every later valid year. That leaves no planting year under the T47 rule. Likely causes are young plantings whose canopy is not yet visible, or noise. I did not check which; an orthophoto check would be needed [unv].

**Implications for the figures.**
- The 105.8 headline (dry land, all years) includes 10.9 hm³/yr with no planting year.
- For a cohort chart, use either the all-land dated total (95.3) or the dry-land dated total (94.9). Say which one in the caption.
- No figure changes. Only the labelling of the cumulative table in section 14 needs clarifying.
