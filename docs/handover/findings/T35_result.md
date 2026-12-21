# T35_result: blind visual check of Alqueva change patches on orthophotos

**Status: done (sample, chips, protocol and empty sheet). No units have been labelled.** The labelling itself is for a human interpreter (uE), following `T35_labelling_protocol.md`.

- Repository: Hostilian/tesis, commit `8280ef033b0c95391578a110bb89f0f680596de6` (`git rev-parse HEAD` on a fresh clone, 19 Dec 2026).
- Command (run from a folder holding copies of the three inputs):
  `python -I T35_scripts/t35.py --mask ndvi_mask.npz --patches patches.geojson --manifest manifest.json --out OUT --cache CACHE`
- Python 3.13.18; numpy 2.5.5, scipy 1.18.1, rasterio 1.5.2 (GDAL 3.12.2), pyproj 3.8.0, shapely 2.2.0, pillow 13.0.0.
- Run time: 276 s for the run that fetched the images, most of it orthophoto requests; 10.6 s re-run from the image cache. Seed **20261235**.
- Labels: [OBS] observation-derived result (computed from public imagery or the published map), [PUB] public observation (published or served by a provider), [UNV] unverified.

## 1. Inputs (public only)

| Input | SHA-256 | Label |
|---|---|---|
| `ndvi_mask.npz`: published Alqueva NDVI change map on the 10 m grid (from T03; 226,019 increase and 37,239 decrease pixels, same as `T01_data/results.json`) | `b97d8874…36ab9e` | [OBS] |
| `docs/case-study/data/alqueva_olive/patches.geojson`: 182 increase and 26 decrease patches (2,260.19 / 372.39 ha) | `4e714235…957fc4` | [OBS] |
| `docs/case-study/data/alqueva_olive/manifest.json`: S2 asset hrefs, scale, grid | `3a7c2818…d2d927` | [PUB] |
| Sentinel-2 L2A `S2A_29SNC_20180818_1_L2A` and `S2C_29SNC_20250821_0_L2A`, B02/B03/B04/B08 COGs from sentinel-cogs (Earth Search) | n/a | [PUB] |
| DGT orthophotos 25 cm, `ortos2018-rgb` and `ortos2025-rgb`, OGC API Maps at `ogcapi.dgterritorio.gov.pt` | n/a | [PUB] |

Connected components of the mask (8-connectivity, ≥ 100 px) give exactly 182 and 26 patches, and every sampled point falls inside the polygon of the same class in `patches.geojson` (0 unmatched) [OBS].

**Not used:** farm boundaries, parcels, cadastre, owner names or any private file. The same DGT server also offers a `cadastro` (land register) collection; it was not queried.

## 2. Imagery and licence

- DGT orthophotos: both collections carry the "HVD" keyword (EU high-value dataset). DGT's open-data webinar of 26 Sep 2025 says HVD data must be published under CC BY 4.0 and that DGT's HVD data on SNIG already carry CC-BY-4.0 [PUB]. So the chips may be shown with the credit "Ortofotos 2018 / 2025, © Direção-Geral do Território (DGT), CC BY 4.0". I could not open the SNIG metadata record itself (host blocked here), so the record-level licence and the **flight dates** are [UNV]. One chip I looked at suggests the 2025 flight was in a greener season than the 2018 one; the protocol warns about this.
- Esri and Bing imagery were not used: their terms do not allow redistributing chips like these, and the open DGT photos are better anyway (25 cm, both years).
- Sentinel-2: "Contains modified Copernicus Sentinel data 2018, 2025" [PUB].
- Geometry check [OBS]: for all 120 orthophoto requests, the server's `Content-Bbox` header equals the requested EPSG:3857 box to 0.01 m. All 120 images have under 1 % blank or no-data pixels (actually 0 flagged). Roads and field edges line up between the orthophoto and S2 panels on the chips I checked.

## 3. Sample design

| Stratum (from the published map) | Population | Drawn | Unit |
|---|---:|---:|---|
| increase patches | 182 patches | 24 (simple random, equal chance per patch) | 30 m circle at a seeded random pixel whose circle is ≥ 75 % inside the patch |
| decrease patches | 26 patches | 16 | same |
| no-change controls | joint-valid, unflagged, not water | 20 | 30 m circle with no flagged, invalid or water pixel in it, ≥ 300 m from other controls, ≥ 150 m from the box edge |
| **total** | | **60** | |

[OBS] Sampled increase patches range 1.62 to 162.86 ha (median 7.83 ha); sampled decrease patches 1.27 to 76.88 ha (median 5.03 ha). All 40 patch points use the random-interior rule; none needed the fallback.

Water for the control rule = NDVI < 0 on both S2 dates. I excluded it because open water is a trivially easy "no change" and would inflate agreement.

**Blinding.** Units are shuffled and renamed V01 to V60. The labelling sheet holds only ID, coordinates and the chip path. Every chip has the same circle, window and labels, with no patch outline, so a chip does not show whether its unit was flagged. The stratum, patch id, patch area and mean ΔNDVI are only in `T35_answer_key/T35_answer_key.csv`.

**Reproducibility [OBS].** Re-running with the same seed gives a byte-identical answer key and sheet (checked twice), and with the cache, byte-identical chips.

## 4. Files (in `sentinel-handover/`)

| File | What it is |
|---|---|
| `T35_labelling_protocol.md` | What the chips show, the classes, the blind rules and how to score. |
| `T35_labelling_sheet.csv` | Blind sheet, 60 rows, empty label columns. Nothing pre-filled. |
| `T35_chips/V01.jpg` … `V60.jpg` | One 2 × 3 image sheet per unit: DGT orthophoto, S2 true colour and S2 false colour, for 2018 (top) and 2025 (bottom); 300 m square, yellow 30 m circle, 100 m scale bar. |
| `T35_answer_key/T35_answer_key.csv` | Stratum, patch id, area, mean ΔNDVI, pixel row/col, UTM and lon/lat. **Do not open before labelling.** |
| `T35_run.json` | Seed, rules, input hashes, scene ids, and the exact orthophoto request URL and returned bbox for every chip. |
| `T35_scripts/t35.py` | Builds the sample, sheet, key and chips. |
| `T35_scripts/t35_score.py` | Scores a filled sheet against the key (confusion table, agreement per stratum, all and confidence 1-2). It refuses blank or invalid labels. Tested on a simulated filled sheet. |

## 5. How this relates to T16

T16 is the probability sample (Olofsson design, 350 points) for unbiased areas and accuracies. T35 is smaller and purposive: it answers "when the map flags a patch, is there a change you can see on the ground, and what kind?" (for example, new hedgerow olive versus an annual crop that was irrigated one year and not the other). Its shares are not area or map-accuracy estimates. The chip builder works for any point list, so the same chips could be made for the 350 T16 points if wanted.

## 6. Failures and deviations

- No run failures in the final runs. The first run used a weaker S2 contrast stretch (washed-out chips). I changed the stretch to fixed reflectance limits (R 0-0.40, G 0-0.35, B 0-0.30, NIR 0-0.50) and re-ran. The sample did not change (byte-identical key and sheet).
- `cartografia.dgterritorio.gov.pt` and `ortos.dgterritorio.gov.pt` (DGT WMS hosts) and `server.arcgisonline.com` are blocked here. They were not needed, because the same orthophotos are served by the allowed `ogcapi.dgterritorio.gov.pt`.
- The OGC API `map` endpoint returns HTTP 500 unless `crs=EPSG:3857` is given; requests in EPSG:4326 or EPSG:32629 fail. Chips are therefore requested in EPSG:3857, and the circle is projected into that frame.
- Orthophoto flight dates and the record-level licence: [UNV] (SNIG metadata host blocked).
- Transparency note: while checking image quality I looked at two chips, one of them with its stratum known. I am not the interpreter, so this does not affect blinding, but the interpreter should not take hints from this file.
