# T23_result: effect of the 2018 provider / processing baseline on the Alqueva run

- **Status:** done
- **Commit:** `8280ef033b0c95391578a110bb89f0f680596de6` (Hostilian/tesis, main, clean clone; nothing in the repo was edited).
- **Commands:** `sh T23_scripts/fetch_pc_crops.sh <crops>` then `python -I T23_scripts/t23.py <tesis checkout> <outdir> <crops>`.
- **Python:** 3.13.18. numpy 2.2.2, scipy 1.15.3, rasterio 1.5.0 (GDAL 3.12.1), pystac 1.11.0, pyproj 3.8.0. **Run time:** 4.5 s with the imagery cached; first run about 1 min.
- **Labels:** [OBS] observation-derived result, [PUB] published repo file, [DOC] external documentation, [UNV] unverified.
- **Files:** T23_result.md, T23_data/T23_run.json (all numbers), T23_data/T23_masks.npz (increase/decrease masks per variant), T23_scripts/.

## Data path and one deviation
- Earth Search STAC and the `sentinel-cogs` COGs were read directly through the repo's own `run_sensitivity.Loader` / `run_variant`. The baseline reproduces `results.json` exactly: threshold 0.30, increase 2,260.19 ha, decrease 372.39 ha (`reproduces_published_results_json = true`).
- The Planetary Computer (PC) item was found with the repo's `provider_pc.find_pc_match` on the PC STAC search. Item ID: `S2A_MSIL2A_20180818T112111_R037_T29SNC_20201011T032718`, PB 02.12, the only PC item for that day and tile.
- **Deviation:** the PC blob host (`sentinel2l2a01.blob.core.windows.net`) is blocked in this sandbox, so `provider_pc.load_pc_ndvi` could not run. B04, B08 and SCL came instead from PC's own data API (`planetarycomputer.microsoft.com/api/data/v1/item/crop`), asked for on the exact run grid (EPSG:32629, 584100–594240 E, 4195920–4206040 N, 1014 × 1012 px, nearest). The script checks the CRS, transform and shape. The result is **identical to the repo's own interop run**. Valid PC pixels are 1,023,324 [PUB 1,023,324]. The SCL identical share is 0.988817 [PUB 0.988817]. The ES−PC NDVI median difference is 0.000504 [PUB 0.000504]. Increase at 0.30 is 2,255.52 ha [PUB `pipeline_like_flag` 2,255.52]. The crop SHA-256 values are in T23_run.json.
- The PC MTD_MSIL2A.xml is on the same blocked host. The calibration for 02.12 (no BOA_ADD_OFFSET, quantification 10000) is therefore taken from `interop_planetary_computer.json` [PUB], which read that XML.
- COS: from the repo's `reference_cos2018v4/2025v1.geojson`, as in T02–T17.

## What the two 2018 products are
| | Earth Search (ES) | Planetary Computer (PC) |
|---|---|---|
| Product | `…_N0500_R037_T29SNC_20230810T181646.SAFE` | `…_N0212_R037_T29SNC_20201011T032718.SAFE` |
| Processing | baseline 05.00, ESA Collection-1 reprocessing (2023) | baseline 02.12, ESRI-run Sen2Cor processing (2020) |
| Cloud cover | 0.007 % | 0.073 % |
| Offset in data | already removed by ES (`earthsearch:boa_offset_applied = true`) | none (pre-04.00) |

Both are the same acquisition (S2A, 2018-08-18 11:21:11, orbit 037). The 2025 scenes are the same 05.11 product on both providers. The published max |NDVI ES−PC| is 3 × 10⁻⁷ [PUB], so only the 2018 scene can differ.

## Results
Variants A and B are the real question. D and E show what happens if the offset is handled wrong (see the next section).

| variant | threshold (p99 \|control Δ\|) | 2018 NDVI median | Δ median | increase ha | decrease ha | inc. Jaccard vs A | dec. Jaccard vs A | COS pixel F1 | COS polygon F1 |
|---|---|---|---|---|---|---|---|---|---|
| **A** ES 2018 (05.00) + ES 2025, published | 0.30 (0.2803) | 0.2014 | 0.0693 | 2,260.19 | 372.39 | 1 | 1 | 0.5700 | 0.387 |
| **B** PC 2018 (02.12) + ES 2025 | 0.30 (0.2803) | 0.2011 | 0.0713 | 2,255.52 | 371.47 | 0.969 | 0.963 | 0.5686 | 0.387 |
| D (error) PC 2018 + PC 2025 read **without** BOA_ADD_OFFSET | 0.25 (0.2105) | 0.2011 | −0.0146 | 597.97 | 774.10 | 0.265 | 0.480 | 0.2313 | 0.154 |
| E (error) ES, STAC offset −0.1 applied **again**, all scenes | 0.30 (0.2984) | 0.3857 | 0.0885 | 3,332.71 | 537.00 | 0.613 | 0.587 | 0.6924 | 0.714 |

All values are [OBS]. Row A also matches [PUB].

**A vs B (the provider effect), [OBS]:**
- **Threshold: no effect, by construction.** The control pair is 2025-08-01 → 2025-08-21. The 2018 scene does not enter it, so p99 = 0.2803 and the threshold stays 0.30.
- **Increase:** −4.67 ha (−0.21 %). 37.45 ha flagged only with ES, 32.78 ha only with PC. Patches: 182 → 184.
- **Decrease:** −0.92 ha (−0.25 %). 7.56 ha only ES, 6.64 ha only PC. Patches: 26 → 25.
- **Valid pixels:** 2018 valid 1,025,191 (ES) vs 1,023,324 (PC). Joint valid 1,024,579 vs 1,022,872. SCL agrees on 98.9 % of pixels. Water (SCL 6): 10,432 vs 10,532 px.
- **NDVI 2018, ES − PC** (1,023,223 joint pixels): mean +0.00056, median +0.00050, median |diff| 0.0049, p95 |diff| 0.039, p99 |diff| 0.084. |diff| > 0.10 on 0.58 % of pixels, > 0.30 on 0.004 %.
- **By ES NDVI class**, the median difference grows with vegetation: bare/water < 0.2 −0.0003, 0.2–0.4 +0.0010, 0.4–0.6 +0.0025, ≥ 0.6 +0.0032. p95 |diff| is largest in the 0.4–0.6 class (0.061).
- **Reflectance, ES − PC:** red median +0.0001, NIR median +0.0008. In DN, PC − ES is −1 (red) and −8 (NIR) at the median. There is no 1000-DN step, so the two products are on the same reflectance scale.
- **COS agreement:** pixel F1 −0.0014. Polygon F1 is unchanged.

**What this means:** switching the 2018 product moves the change areas by about 0.2 % and leaves the threshold alone. That is far smaller than the threshold-rule spread (T15: 0.20 to > 0.40) and the block-bootstrap ranges (T06: increase 1,817–2,708 ha). Per pixel, though, the products are not interchangeable: 27 % of pixels differ by more than 0.01 NDVI [PUB `share_abs_diff_gt_tolerance` 0.269]. The two processings differ in more than the offset (Sen2Cor version, auxiliary data, L1C reprocessing). That cause is [UNV]: I did not trace which step produces the per-pixel noise.

## The harmonisation offset (baseline 04.00 and later)
- **What it is [DOC]:** from 25 January 2022 (PB 04.00), ESA L2A products store `DN = reflectance × 10000 + 1000`. The metadata gives `BOA_ADD_OFFSET = −1000` per band and `BOA_QUANTIFICATION_VALUE = 10000`, so `reflectance = (DN + BOA_ADD_OFFSET) / 10000`. ESA did this so that slightly negative reflectances over dark surfaces, which used to be clipped to 0, can be stored. Products before 04.00 (such as PC's 02.12) have no offset. The Collection-1 reprocessing (05.xx, such as ES's 2018 05.00) has it. Sources: [ESA STEP forum, PB04.00 offset notice](https://forum.step.esa.int/t/info-introduction-of-additional-radiometric-offset-in-pb04-00-products/35431); [Copernicus Collection-1 L2A](https://sentinel.esa.int/web/sentinel/sentinel-data-access/sentinel-products/sentinel-2-data-products/collection-1-level-2a); [PC baseline-change notebook](https://nbviewer.org/github/microsoft/PlanetaryComputerExamples/blob/main/datasets/sentinel-2-l2a/baseline-change.ipynb).
- **How each provider handles it:**
  - PC serves ESA's DN unchanged. The offset must be read from MTD_MSIL2A.xml, and `provider_pc.band_calibration` does this. The repo's interop run shows that for 2025-08-21, PC DN = ES DN + 1000 at 100 % of pixels [PUB].
  - ES re-encodes the COGs with the offset already removed (`earthsearch:boa_offset_applied = true`). Its STAC `raster:bands` still lists offset −0.1, which the repo deliberately does **not** apply (`offset 0`, `offset_in_stac_metadata −0.1` in `manifest.json`).
  - This sandbox confirms ES's DN are already corrected [OBS]: ES 2018 05.00 DN equal PC 02.12 DN to within a few DN, and a 02.12 product has no offset. Third-party confirmation of the ES convention [DOC]: [eoreader discussion #120](https://www.github.com/sertit/eoreader/discussions/120).
- **Why the published run is consistent:** ES 2018 (05.00) and ES 2025 (05.11) are both offset-corrected DN. PC 2018 (02.12) never had an offset, and PC 2025 is corrected by the repo from the XML. All four inputs therefore sit on one reflectance scale.
- **What goes wrong if it is mishandled [OBS]:**
  - **D, offset ignored on the post-2022 scenes.** 2025 reflectance comes out 0.1 too high in red and NIR. NDVI shrinks towards 0, so Δ is biased down (median +0.069 → −0.015). The control p99 falls to 0.21, so the threshold drops to 0.25. Increase collapses from 2,260 to 598 ha (−74 %) and decrease doubles (372 → 774 ha). This is the error the 04.00 change creates in any 2018-vs-2025 comparison that ignores the offset.
  - **E, offset applied twice** (ES STAC −0.1 on top of already-corrected DN). Reflectance comes out 0.1 too low, so dark pixels go negative and NDVI is inflated (2018 median 0.20 → 0.39). Increase grows to 3,333 ha (+47 %). COS F1 *rises* (pixel 0.69, polygon 0.71). This is a warning that a higher COS score is not a check on radiometry: E is physically wrong.

## Limits
- One scene pair and one 10 × 10 km box. The Neves-Corvo run uses the same 2018 date, but it was not re-run here.
- PC 2025 was not re-read. It is identical to ES by the published interop file, and variant D uses that exact relation (PC DN = ES DN + 1000) instead of a fresh read.
- The PC 02.12 calibration comes from the repo's earlier XML read, not a fresh one (blocked host). Allowing `sentinel2l2a01.blob.core.windows.net` would let `provider_pc.load_pc_ndvi` run unmodified.
