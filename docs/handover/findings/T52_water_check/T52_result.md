# T52 result: satellite evapotranspiration check of the T46 water estimate

**Status: done for the two boxes, with the limits in section 5** (21 Dec 2026).
Labels: **[obs]** computed here from public data, **[unv]** not verified, **[asm]** assumption.

## 1. Question

T46 gives net-new irrigation demand on the M1 new orchards: **9.7 hm³/yr (Alqueva)** and **6.1 hm³/yr (box 2)** at EDIA allocations, about 4,950 and 5,200 m³/ha. The check asks whether open satellite evapotranspiration (ET) shows an extra water use of that size on the same land, measured against unchanged land in the same box.

## 2. Answer in one line

On the M1 new-orchard land, satellite ET rose about **115–120 mm/yr more than on unchanged land at Alqueva**, and about **75–80 mm/yr more in box 2**. Over the M1 net-new area, that is about **2.3–3.0 hm³/yr at Alqueva** and **0.9–1.3 hm³/yr in box 2**. The EDIA-based figures (9.7 and 6.1) are **about 3 to 5 times higher**. So this check does **not** confirm the T46 allocation-based number at maturity. It is closer to the EDIA figure for young trees (section 4).

## 3. Method [obs]

- **Satellite data:** MODIS MOD16A3GF (Terra) and MYD16A3GF (Aqua) yearly ET, 500 m, tile h17v05, years 2018 and 2025. Read as clipped GeoTIFFs through the Planetary Computer Data API (`/item/crop`, host `planetarycomputer.microsoft.com`). The ET values are in mm/yr (raw × 0.1).
- **Why MOD16 and not OpenET or WaPOR:** OpenET (`openet.dri.edu`), FAO WaPOR (`data.apps.fao.org`) and Copernicus EODATA are blocked in this session. The MODIS blob storage that serves the same tiles is blocked too, so the crop endpoint was used. OpenET or WaPOR, if they can be reached, would be the better check; see section 6.
- **Masks:** frozen LightGBM M1 (T45) keys `alq_M1_lgbm_F1` and `box2_M1_lgbm_F1`. A 10 m pixel is **new orchard** if M1 flags it, COS shows new permanent crop (`cchg == 0`), and it was not green in August 2018 (`green18` false). A pixel is **unchanged** if M1 does not flag it, there is no NDVI increase or decrease flag, and it is not permanent crop in either year.
- **Grid:** 10 m pixels were placed on the Sentinel-2 tile 29SNC grid (UTM 29N, origin 499 980 E, 4 300 020 N, from the STAC item) and then converted to lon/lat. Each MODIS value is the nearest-neighbour cell of the clipped WGS84 raster. Cells are about 0.42 × 0.53 km, not the native 500 m sinusoidal pixel. Cells with fewer than 100 mask pixels (box edge) are dropped.
- **Contrast:** mean ΔET (2025 − 2018) over cells with at least 60 % new orchard, minus the mean ΔET over unchanged cells (at least 90 % unchanged). The unchanged group is trimmed at the 95th percentile of its own 2018 ET to drop the reservoir (the reservoir is not masked; the sensitivity in section 3.1 shows this matters little). Rain is the same on both groups, so the difference is mostly irrigation, under the assumption that the other terms are small [asm, A-T52-1].
- **Regression check:** ΔET = a + b·f_new + c·f_stable over all valid cells, where b is the ET change for a fully converted cell.
- **Uncertainty:** bootstrap over cells, 2,000 draws. This is **optimistic**, because neighbouring cells are spatially correlated.

### 3.1 Sensitivity (MOD16 and MYD16, from `T52_sensitivity.csv`)

| Box | Product | Threshold f_new ≥ | Trim | Contrast (mm/yr) | Contrast (m³/ha) |
|---|---|---|---|---|---|
| Alqueva | MOD | 0.5 / 0.6 / 0.8 | yes / no | 109–126 | 1,090–1,260 |
| Alqueva | MYD | 0.5 / 0.6 / 0.8 | yes / no | 112–133 | 1,120–1,330 |
| Box 2 | MOD | 0.5 / 0.6 / 0.8 | yes / no | 71–82 | 710–820 |
| Box 2 | MYD | 0.5 / 0.6 / 0.8 | yes / no | 78–92 | 780–920 |

The trim and threshold choices move the result by at most about 10 %.

## 4. Results [obs]

| | Alqueva (MOD / MYD) | Box 2 (MOD / MYD) |
|---|---|---|
| Cells: new orchard / unchanged (after trim) | 72 / 74 | 38 / 130 |
| ET 2018, new-orchard cells (mm) | 333 / 330 | 375 / 371 |
| ET 2025, new-orchard cells (mm) | 465 / 473 | 438 / 444 |
| ET 2018 → 2025, unchanged cells (mm) | 343 → 360 / 341 → 364 | 408 → 399 / 405 → 397 |
| **Contrast, mm/yr (95 % CI)** | **115 (97–133) / 119 (101–136)** | **73 (55–91) / 82 (67–97)** |
| Contrast, m³/ha (95 % CI) | 1,150 (970–1,330) / 1,190 (1,010–1,360) | 730 (550–910) / 820 (670–970) |
| Regression, mm per fully converted cell (95 %) | 147 (125–166) / 153 (132–174) | 103 (82–124) / 112 (95–130) |
| **Implied volume on M1 net-new area (contrast / regression), hm³/yr** | **2.3 / 2.9** (MOD); **2.3 / 3.0** (MYD) | **0.9 / 1.2** (MOD); **1.0 / 1.3** (MYD) |
| T46 net-new, EDIA allocations (hm³/yr) | 9.7 (1,960 ha, ≈4,950 m³/ha) | 6.1 (1,167 ha, ≈5,200 m³/ha) |

Both products give the same answer within about 5 %. The 2018 values show that the new-orchard cells were not greener than unchanged land before planting (333 vs 343 mm), which fits the M1 selection.

Note that the volume rows multiply the cell-level contrast by the whole M1 net-new area. That is a scaling check, not a map result.

## 5. What this does and does not show

**Shows:** on the M1-flagged land, open satellite ET rose by a clear amount relative to unchanged land in the same box. The rise is stable to the threshold and trim choices and matches between two MODIS products.

**Does not show:**
1. **It does not measure irrigation.** MOD16 is a model: Penman–Monteith driven by reanalysis weather and MODIS leaf area and land cover. It does not observe applied water. The ΔET is a model's estimate of extra evaporation, which follows the vegetation signal. It is not an independent measure of the EDIA volume [unv].
2. **Young canopies.** About 56 % of the Alqueva detected new orchard first crossed the flag threshold in 2022–25 (T46 section 4). The 2025 new-orchard ET of 465–473 mm is well below the 700–1,000 mm that FAO-56 implies for irrigated olive or almond. So the satellite sees partly grown trees. The mature demand is not measured here.
3. **Scale.** A 500 m cell mixes orchard, dry land, roads and water. The contrast is not per-hectare truth. MOD16's accuracy over irrigated Mediterranean orchards is not verified here [unv].
4. **Box 2 is weaker.** Only 38 cells are mostly new orchard. Box 2 has no annual EDIA-state comparison because it has no annual series in T46.
5. **Bootstrap is optimistic** (section 3), so the intervals are too narrow.

## 6. Comparison with the T46 numbers

| Estimate | Alqueva, hm³/yr | Box 2, hm³/yr |
|---|---|---|
| T46 EDIA, mature (net-new M1) | 9.7 | 6.1 |
| T46 EDIA, young trees in 2025 (Alqueva only) | 3.6 (2.2–5.1) | n/a |
| T46 FAO-56, mature (net-new M1) | 20.9 gross | 14.3 gross |
| **T52 satellite ET contrast, MOD / MYD** | **2.3 / 2.3** (range 2.3–3.0) | **0.9 / 1.0** (range 0.9–1.3) |

At Alqueva the satellite value is within the EDIA young-tree range. At both boxes it is well below the mature EDIA figure.

**Suggested wording for the paper (for the owner to decide):** "A satellite ET check (MODIS MOD16 and MYD16, 2018 vs 2025) found an extra evapotranspiration of about 75–120 mm/yr on the new orchards against unchanged land. That is about 15–30 % of the mature EDIA allocation-based estimate and is consistent with young trees in 2025. The check does not measure irrigation and does not confirm the mature figure." This text is a draft for the owner to check; it is not paper text.

## 7. Files

- `scripts/t52_et_check.py`: main run. `python -I scripts/t52_et_check.py <sentinel-handover> <crops_dir> <out_dir>`. Needs the masks and pixel files from T45 and T46.
- `scripts/t52_sensitivity.py`: writes `T52_sensitivity.csv` from the cell tables.
- `data/crops/`: the eight clipped MODIS GeoTIFFs (2 boxes × 2 products × 2 years), from `planetarycomputer.microsoft.com/api/data/v1/item/crop`. Item IDs: `MOD16A3GF.A2018001.h17v05.061.2021364170904`, `MYD16A3GF.A2018001.h17v05.061.2021365124405`, `MOD16A3GF.A2025001.h17v05.061.2026036041638`, `MYD16A3GF.A2025001.h17v05.061.2026036095348`.
- `data/out/T52_et_check.json`: all numbers in section 4. `data/out/T52_<case>_cells.csv`: one row per valid cell.
- Environment: Python 3.13, numpy, rasterio 1.5.2, pyproj in a temporary venv. Run with `-I`.

## 8. Next steps (not done)

- OpenET or WaPOR ET, which would be a better independent check. Both hosts are blocked here. Needs the owner to allow `openet.dri.edu`, `data.apps.fao.org` or a mirror.
- Landsat-based ET (for example SSEBop-style) on Planetary Computer, which is allowed. Not done here.
- A mature-canopy comparison: an ET change for orchards planted before 2022 only, if enough such cells exist in box 2.
