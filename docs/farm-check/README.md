# Farm check (prototype)

Page: [`index.html`](index.html). Open it locally or on the project site at `farm-check/`.

## What it does

For any point the user picks on a map, the page shows:

1. **Satellite view.** Esri World Imagery (current), and EOX Sentinel-2 cloudless mosaics for 2018 and 2024. Visual only. The page does not score change.
2. **Official land use.** DGT COS Série 2 classes for 2018 and 2025 at the point, read with a WMS GetFeatureInfo call. Portugal only.
3. **Modelled soil.** ISRIC SoilGrids 2.0 predictions for the 0–5 cm mean: pH, organic carbon, total nitrogen, clay, sand, silt, bulk density, CEC.

Each panel names its source and its status. Each feed fails on its own. A dead feed shows a message, and the other panels keep working.

4. **Vegetation over time (NDVI).** One value per calendar month, 2018–2025, from the best Sentinel-2 L2A scene per month under 30 % cloud (Element84 Earth Search). Clouds, shadows and no-data pixels are masked with the scene classification layer. NDVI is the median of valid pixels in a 3 × 3 window. Method and code: `ndvi.js`. Libraries vendored in `vendor/`: geotiff.js 3.0.5 (MIT). UTM projection in `vendor/gev-utm.js`, copied from God's Eye View (MIT), checked against proj4js to nanometres on five test points; proj4js is no longer used.

## Labels

| Panel | Label | Meaning |
|---|---|---|
| Satellite view | public observation | Imagery as published by the provider. Not interpreted by this page. |
| Land use | official reference map | DGT photo-interpreted classes. Not field truth. |
| Soil | modelled (third party) | Global model prediction at about 250 m. Not a measurement. No local validation. |

## What it does not do

- No richness or value score. The soil model is not validated for any field, so a combined score would be an unverified interpretation.
- No change detection at the point. The thesis change method runs only on the study areas, through `pipeline/run_case_study.py`.
- No farm boundaries, owner data or coordinates from any private project. The default view is all of mainland Portugal.

## Reuse and licences

- geotiff.js 3.0.5 (MIT), licence in `vendor/LICENSE-geotiff.txt`.
- God's Eye View UTM (MIT): `vendor/gev-utm.js`.
- Leaflet 1.9.4 (BSD-2-Clause), loaded from jsDelivr with the same SRI hashes as `docs/soil5.html`.
- Sentinel-2 cloudless mosaics: EOX, CC BY-NC-SA 4.0. Non-commercial use only.
- SoilGrids: ISRIC, CC BY 4.0.
- COS: DGT, reuse under the provider's terms.
- Code copied from God's Eye View (MIT, Bilawal Sidhu): the degrees-minutes-seconds formatter in `vendor/gev-dms.js`, copied with the upstream commit and blob recorded in that file. See [`../v6/SOURCES.md`](../v6/SOURCES.md). The globe ideas (dark console, heads-up readouts, flying camera) are also from that project; no other code is copied from it.

## NDVI testing (6 Dec 2026)

- Synthetic test only. A local server (range requests) served GeoTIFFs written by the test script, with known reflectance. The catalogue call was mocked.
- Expected and got: Jun–Sep median for 2019 = 0.48 (hand calculation from the set reflectances: 0.477). A cloud-masked month was dropped; 11 of 12 months had a value.
- Not checked: live Earth Search and live COG reads. The build sandbox cannot reach them. Their asset names (red, nir, scl) and the STAC fields are assumed from the public v1 catalogue and need one live check.
- The screenshot of the chart is from this synthetic data. It is not a result for any place.

## Testing (6 Dec 2026)

Command used: headless Chromium through the pre-installed Playwright, page loaded from `file://`, external feeds mocked, Leaflet served from the npm package `leaflet@1.9.4`.

Checked:
- A URL with `?lat=&lon=` restores the point and shows both panels.
- Points outside Portugal show "not covered" for the land-use panel.
- Invalid coordinates show an error.
- A map click sets the point and updates the URL.
- Feeds that fail (offline) show a message, not a blank panel.

Not checked: the live services. The build sandbox has no route to ISRIC, DGT, EOX or Esri, so the real JSON shapes are unverified. The parsing follows the public SoilGrids 2.0 REST format (`properties.layers[].depths[].values.mean`, divided by `unit_measure.d_factor`). Check it against one live response before relying on it.

## Open decisions for the owner

1. Keep or drop the EOX layers, given their non-commercial licence, if the site is ever used commercially.

## Thesis note (fact list, for the author)

- Future-work application: a public-data point check for farm land, combining a Sentinel-2 imagery view, official DGT land use and modelled SoilGrids values.
- Source: `docs/farm-check/index.html`, with labels as in the table above.
- Status: prototype. No validation of the soil model at any field. The thesis claim is limited to the method and its study areas.
