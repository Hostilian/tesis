# T34_result: Alqueva change patches checked against public field-level data

- **Status:** done, with one gap: no 2018 or 2025 orthophoto (DGT service errors). Three public field-level sources are used: OpenStreetMap fields, the Quintela et al. 2018 labelled points (added 20 Dec after zenodo.org was allowed), and the 2023 orthophoto.
- **Commit:** `8280ef033b0c95391578a110bb89f0f680596de6` (Hostilian/tesis). Inputs are the published `docs/case-study/data/alqueva_olive/` files: `patches.geojson` (182 increase and 26 decrease patches, min 1 ha), `results.json` (grid), and `reference_cos2018v4/2025v1.geojson`. Nothing was regenerated and no manifest or results file was touched.
- **Environment:** Python 3.13.18 in a venv (shapely, pyproj, rasterio, numpy, pyarrow, requests). Run on 19-20 Dec 2026 (UTC). Run times: OSM fetch 13 s, overlap analysis 4 s, chip fetch 115 s.
- **Commands** (run from a work dir that has `data/` and `out/`):
  ```
  python -I T34_scripts/fetch_overture.py 2026-12-16.0 data/osm_land_use.geojson
  python -I -W ignore T34_scripts/t34_osm.py <repo>/docs/case-study/data/alqueva_olive data/osm_land_use.geojson out
  python -I -W ignore T34_scripts/t34_chips.py <repo>/docs/case-study/data/alqueva_olive out
  ```
- **Privacy:** only public map features (OSM land-use polygons, identified by their OSM way or relation id) and the public orthophoto service are used. No farm boundaries from private sources, no cadastre (`cadastro` collection on the DGT server deliberately not used), no owner names or holding details. All results are aggregated or keyed by our own patch ids or by OSM ids.

## Sources and licences

| Source | What it is | Licence | Used for |
|---|---|---|---|
| OpenStreetMap `landuse=orchard / vineyard / farmland` polygons, via Overture Maps release 2026-12-16.0, `base/land_use` (S3, `overturemaps-us-west-2`) | Field polygons drawn by volunteers, mostly traced from aerial imagery. 519 orchard, 73 vineyard and 143 farmland polygons intersect the box. Snapshot `T34_data/osm_land_use.geojson`, sha256 `2e3550d2…420ef`. | ODbL 1.0, "© OpenStreetMap contributors" (Overture base guide: land use "is a translation of the landuse tag from OpenStreetMap", theme "published under the ODbL license") | Automated overlap: hit rates, misses, per-field results |
| DGT OrtoSat 2023, 30 cm true colour (`ortos-rgb`, OGC API Maps, ogcapi.dgterritorio.gov.pt) | Satellite orthomosaic, Pléiades Neo | **Not open.** DGT's terms of use (Airbus DS licence, `Termo_de_utilizacao-OrtoSat2023.pdf`) allow derived products that contain no image data. Excerpts are allowed in reports only up to 2,048 × 2,048 px, without georeferencing, credited "© Airbus DS (2023)", and never as standalone files. | Visual labels only. The image chips were **not** saved to the project folder; only the labels and the request URLs are. |
| DGT orthophotos 2018 and 2025, 25 cm (`ortos2018-rgb`, `ortos2025-rgb`) | Aerial orthophotos | Not checked | **Not used.** Every map request returned HTTP 500 "query error" on 19-20 Dec 2026 (the 2015 and 2018/2025 IRG collections too). Only the 2023 collection answered. |
| Quintela, Campagnolo & Figueira, Zenodo 10.5281/zenodo.17077905, `dataset_plots_land_cover.csv` (zip sha256 `39ba6db5…aa9db`) and `map_classification_area.tif` (zip sha256 `fb7e2fda…dadc`) | 25,398 labelled sample points with the 2018 land cover class (vineyard, almond, three olive densities, other permanent, forest, other), plus their model map of 2018 | CC BY 4.0 (checked on the Zenodo record, published 2025-09-08). Cite the Zenodo record. | Section 5: 2018 status of flagged and unflagged points. Files not copied into the project; re-download from Zenodo. |
| Portuguese LPIS / iSIP parcels (IFAP), EDIA irrigation blocks | Parcel and block maps | No open download found; edia.pt blocked | Not used. Parcels are also outside the handover rules. |

Label convention below: **[obs-derived]** = computed from our public-imagery patches; **[public obs]** = OSM or COS as published; **[visual, AI analyst]** = my interpretation of the 2023 orthophoto, not a field survey; **[unverified]** = not checked.

## 1. Do the increase patches fall on orchards? (OSM, automated)

| Quantity | Value | Label |
|---|---|---|
| Increase patches with ≥ 50% of their area inside OSM orchard/vineyard | 160 of 182 (87.9%); 1,882.9 of 2,260.2 ha (83.3%) | obs-derived vs public obs |
| Increase patches with ≥ 10% inside OSM orchard/vineyard | 162 of 182 (89.0%); 2,110.4 ha (93.4%) | obs-derived vs public obs |
| Increase area inside OSM orchard/vineyard / OSM farmland only / no OSM land use | 83.6% / 13.4% / 3.0% | obs-derived vs public obs |
| Unflagged box area inside OSM orchard/vineyard (background rate) | 43.6% | obs-derived vs public obs |
| Lift (83.6% / 43.6%) | 1.92 | obs-derived |
| Decrease patches with ≥ 50% inside OSM orchard/vineyard | 5 of 26 (19.2%); 15.6 of 372.4 ha (4.2%) | obs-derived vs public obs |
| Decrease area inside OSM farmland only | 79.9% | obs-derived vs public obs |

The 22 increase patches below 50% OSM orchard cover 377 ha. One patch makes up 208.5 ha of that: increase-92, two thirds OSM farmland and 7% COS 2018 permanent crop. Most of the rest are 100% OSM farmland (for example increase-109 at 43.6 ha and increase-17 at 21.7 ha). The 2023 image shows increase-17 as a centre-pivot annual crop (chip 25). These are likely annual-crop false positives: green in August 2025, bare in August 2018.

## 2. Are the OSM orchards found? (per field, fields ≥ 1 ha inside the box)

"Detected" = at least 50% of the field's area flagged increase; "missed" = under 10% flagged. "New" = under 50% COS 2018 permanent crop (2.2.x).

| Field group | Fields | Area (ha) | Detected | Partly (10-50%) | Missed | Detection rate | Share of area flagged |
|---|---|---|---|---|---|---|---|
| All orchard + vineyard | 522 | 5,226.8 | 226 | 25 | 271 | 43.3% | 36.6% |
| New since COS 2018 | 176 | 2,051.8 | 105 | 16 | 55 | 59.7% | 47.8% |
| Already permanent crop in COS 2018 | 346 | 3,175.0 | 121 | 9 | 216 | 35.0% | 29.4% |
| OSM version 1, last edited before 18 Aug 2018 (mapped as orchard before the "before" scene and never edited since) | 51 | 450.9 | 0 | 0 | 51 | 0% | 0.0% |
| Orchard only | 468 | 4,807.4 | 226 | 25 | 217 | 48.3% | 39.8% |
| Vineyard only | 54 | 419.4 | 0 | 0 | 54 | 0% | 0.5% |

All labelled obs-derived vs public obs. Per-field values are in `T34_data/T34_osm_fields.csv`.

What this shows:
- **Negative control holds.** The 51 fields that OSM already showed as orchard before August 2018 have no increase flags at all. Mature orchards that did not change are not flagged.
- **Vineyards are never flagged** (0 of 54). August NDVI over vines evidently does not rise past the 0.30 threshold. Any claim about "permanent crops" from this run therefore covers orchards (mostly olive and almond, not checked by species), not vineyards.
- **About 35% of the fields that were already permanent crop in COS 2018 are flagged.** This fits T27's reading that orchards planted around 2017-2018 were still small in August 2018 and grew canopy afterwards. It is not "new orchard" in the COS sense.
- **About 40% of the new orchards are missed or only partly flagged** (71 of 176). See the orthophoto check of the misses in section 4.

## 3. Pixel scores in the published domain (to compare with reference_cos.json)

Same domain as `reference_cos.json` (pixels that are not permanent crop in COS 2018, excluding COS 2018 water). The predicted mask is the increase patch polygons, rasterised on the 10 m grid.

| Target | Precision | Recall | F1 | Label |
|---|---|---|---|---|
| COS 2025 permanent crop (published style; published value 0.807 / 0.441 / **0.570** from pixel flags) | 0.807 | 0.444 | 0.573 | obs-derived vs public obs |
| OSM orchard/vineyard (independent of COS) | 0.747 | 0.483 | **0.587** | obs-derived vs public obs |
| OSM orchard/vineyard vs COS 2025 permanent crop (map vs map, whole box) | 0.973 | 0.843 | 0.903 | public obs vs public obs |

The 0.573 against 0.570 difference is down to the patch polygons versus the published pixel flags (min 1 ha patches). Against OSM, the result is about the same as against COS: F1 0.587, with lower precision and higher recall. The two maps agree with each other at F1 0.90, so they are **not fully independent**. OSM mappers may have traced the same orchards from similar imagery. Neither map is a field survey.

## 4. Visual check on the 2023 orthophoto [visual, AI analyst]

The sampling rule was written before any chip was viewed (`T34_data/T34_ortho_sample_rule.md`): seed 34, four strata, chips shuffled. Labels and request URLs are in `T34_data/T34_ortho_check.csv`. Label: are tree or vine rows visible inside the outline in the 2023 image?

| Stratum | n | Rows | None | Unclear | Rows share (95% Wilson) |
|---|---|---|---|---|---|
| A. Random increase patches | 30 | 28 | 1 | 1 | 93% (79-98%) |
| B. Random decrease patches | 15 | 4 | 11 | 0 | 27% (11-52%) |
| C. Random "missed new" OSM fields (not permanent crop in COS 2018, < 10% flagged) | 20 | 12 | 2 | 6 | 60% (39-78%) |
| D. Random unflagged pixels (100 m squares, not water) | 20 | 8 | 10 | 2 | 40% (22-61%) |

- **A.** 28 of 30 sampled increase patches show orchard rows in 2023, many of them young. The one "none" is increase-17, a centre-pivot annual crop. The "unclear" one (increase-40) is bare soil with faint lines.
- **B.** Most sampled decrease patches are centre pivots or annual fields, green or bare depending on the year (8 of 15), plus pasture, riparian scrub and a drainage line. Four show orchard rows; those are likely gaps, pruning or a different phenology in one of the two August scenes [unverified].
- **C.** In 12 of the 20 sampled "missed" fields, orchard rows are clearly visible in 2023, so these are real omissions by the 0.30 threshold, not OSM errors. The 6 unclear ones show only faint lines, consistent with very young plantings whose canopy would still be small in August 2025 [unverified]. This agrees with T05: the COS F1 peaks at a threshold of 0.11, not 0.30.
- **D.** 8 of 20 random unflagged squares are orchard, close to the 43.6% OSM background rate.

Limits: one interpreter (an AI), one image date (2023, between our two scenes), no 2018 image, so "before" status comes only from COS 2018. Orchards planted in 2024-2025 cannot show in a 2023 image. These labels should be spot-checked by Eren before any of them is quoted.

## 5. Quintela et al. 2018 labelled points [public obs] vs our patches [obs-derived]

234 of the 25,398 points fall inside the Alqueva grid (197 separate clusters at 60 m, so they are mostly separate sites). Their labels describe **2018** land cover. Command: `python -I T34_scripts/t34_quintela.py dataset_plots_land_cover.csv <case_dir> T34_data/T34_masks.npz out` (3.5 s).

| 2018 class (Quintela) | Points | Flagged increase | Rate (95% Wilson upper) | Flagged decrease | In OSM orchard/vineyard now | In COS 2018 permanent crop |
|---|---|---|---|---|---|---|
| Super-high-density olive | 181 | 0 | 0% (≤ 2.1%) | 0 | 96.7% | 100% |
| Vineyard | 23 | 0 | 0% (≤ 14.3%) | 0 | 95.7% | 100% |
| Almond | 20 | 0 | 0% (≤ 16.1%) | 0 | 95.0% | 100% |
| Forest | 2 | 0 | - | 1 | 0% | 0% |
| Other occupations | 8 | 3 | 37.5% (13.7-69.4%) | 0 | 62.5% | 0% |
| Traditional / high-density olive, other permanent | 0 | - | - | - | - | - |

- **Negative control, from field-labelled data:** none of the 224 points that were already orchard or vineyard in 2018 is flagged, in either direction (95% upper bound 1.7% for the pooled 224). So, on this sample, the method does not flag established orchards as new.
- **New orchards:** 5 points were "other" in 2018 and lie inside an OSM orchard now. 3 of those 5 are flagged increase (60%, 95% CI 23-88%). The 3 "other" points that are not orchard now are not flagged (0 of 3). Too few points for a rate worth quoting, but it agrees with sections 2 and 4.
- **COS 2018 agrees with Quintela on every point** (224 of 224 permanent-crop points inside COS 2018 permanent crop, 0 of 8 "other").
- The Quintela sample seems to favour established plantations (no young-orchard class). It cannot measure how many young orchards are missed; sections 2 and 4 cover that.

The Quintela **model map** (`T34_data/T34_quintela_map.json`, nearest-neighbour onto our grid) has no data over 65% of the box and 83% of the increase area, and calls 11% of the increase area "forest". It is a model output, not field truth, so it is reported only for completeness and not used for any conclusion.

## 6. Files

- `T34_data/T34_osm_summary.json`: every number in sections 1-3.
- `T34_data/T34_patches_vs_osm.csv`: one row per patch (208), with the share of each patch in OSM orchard/vineyard, OSM farmland, COS 2018 and COS 2025 permanent crop.
- `T34_data/T34_osm_fields.csv`: one row per OSM orchard/vineyard polygon in the box (OSM id, version, last edit, class, area, flagged shares, COS 2018 status).
- `T34_data/T34_masks.npz`: the rasterised masks on the 1014 × 1012 grid.
- `T34_data/osm_land_use.geojson`: the OSM snapshot used (ODbL, keep the attribution with it).
- `T34_data/T34_ortho_sample_rule.md`, `T34_data/T34_ortho_check.csv`: the visual check.
- `T34_data/T34_quintela_points.json`, `T34_data/T34_quintela_map.json`: section 5.
- `T34_scripts/`: `fetch_overture.py`, `t34_osm.py`, `t34_chips.py`, `t34_quintela.py`, `t34_quintela_map.py`. The chip script expects `data/osm_land_use.geojson` next to `out/`, and `out/T34_osm_fields.csv` and `out/T34_masks.npz` from the analysis step.

## Failures and caveats

- DGT 2018 and 2025 orthophotos: HTTP 500 on every request, for example `GET https://ogcapi.dgterritorio.gov.pt/collections/ortos2018-rgb/map?f=png&bbox=-7.94,37.99,-7.93,38.00&width=256&height=256` returns `{"code":"NoApplicableCode","description":"query error (check logs)"}`. The same request on `ortos-rgb` (2023) works. A before/after visual check is still to do.
- OSM completeness is unknown. The background rate and the 0.90 agreement with COS 2025 suggest good coverage in this box, but areas with no OSM land use (3% of increase area) cannot be scored. OSM last-edit dates are not planting dates; only the "version 1, before Aug 2018" subset gives any timing.
- OSM `orchard` does not say olive, almond or other; Overture drops the `trees=*` tag.
- The DuckDB route to Overture failed (extension download blocked); pyarrow row-group reads were used instead, with the same release and bbox filter.
- No thesis prose was written.
