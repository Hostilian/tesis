# T38_result: second Alentejo box checked against OpenStreetMap orchards and vineyards

- **Status:** done. This repeats the T34 OpenStreetMap (OSM) check on the T10/T33 second box (−8.384, 37.907 to −8.270, 37.997), once at the box's own threshold of 0.15 and once with the threshold fixed at 0.30, the Alqueva value. I also ran Alqueva at a fixed 0.15, so all four cells of the comparison (two boxes × two thresholds) are scored with the same code. The T34 Quintela point check is repeated too (section 6). No orthophoto check was done for this box.
- **Commit:** `8280ef033b0c95391578a110bb89f0f680596de6` (Hostilian/tesis), unchanged code. Configs: `T10_data/alentejo_box2.json` as published (0.15, `control_p99`). Two extra configs differ only in `case_id` and in a fixed `primary_threshold`: `T38_data/alentejo_box2_t030.json` (0.30) and `T38_data/alqueva_olive_t015.json` (0.15). Nothing in the repo was committed or pushed.
- **Check on inputs:** the regenerated 0.15 `patches.geojson` has the same 142 patches as `T10_data/patches.geojson`: same ids, classes, areas and geometry. The file bytes differ only in the run id. COS pixel F1 is 0.684, as in T10. My Alqueva 0.30 rerun of the T34 script reproduces `T34_data/T34_osm_summary.json` exactly.
- **Environment:** Python 3.13.18 venv, `pipeline/requirements.txt` installed unpinned, plus shapely 2.2.0, pyproj 3.8.0, pyarrow 26.0.1, rasterio 1.5.0, numpy 2.2.2. Run on 20 Dec 2026 (UTC). Earth Search, the DGT OGC API, the Overture S3 bucket and zenodo.org could all be reached live.
- **Run times:** pipeline run plus evaluate-cos about 36 s per case, Overture fetch 10 s, overlap analysis about 30 s per case, Quintela points about 4 s per case.
- **Privacy:** same as T34. Only public map features are used (OSM land-use polygons via Overture, keyed by OSM id), plus the public COS maps and the public Quintela points. No cadastre, parcels or owner data. All results are aggregates, or are keyed by our own patch ids or by OSM ids.

## Commands

From the repo root at 8280ef0, with the two extra configs copied into `pipeline/case_studies/`:
```
python pipeline/run_case_study.py run          pipeline/case_studies/alentejo_box2.json        # then evaluate-cos
python pipeline/run_case_study.py run          pipeline/case_studies/alentejo_box2_t030.json   # then evaluate-cos
python pipeline/run_case_study.py run          pipeline/case_studies/alqueva_olive_t015.json   # then evaluate-cos
```
Then, from a work dir:
```
python -I T38_scripts/fetch_overture.py 2026-12-16.0 data/osm_land_use.geojson -8.384,37.907,-8.270,37.997
python -I -W ignore T38_scripts/t38_osm.py <repo>/docs/case-study/data/<case_id> data/osm_land_use.geojson out_<case_id>
python -I T38_scripts/t38_quintela.py dataset_plots_land_cover.csv <repo>/docs/case-study/data/<case_id> out_<case_id>/T38_masks.npz out_<case_id>
```
`fetch_overture.py` is the T34 script with an optional fourth argument for the box; with no fourth argument it still uses the Alqueva box. `t38_osm.py` and `t38_quintela.py` are the T34 scripts with only the output file names changed; the method is the same line for line. For Alqueva, use `T34_data/osm_land_use.geojson`.

## Sources

| Source | What it is | Licence |
|---|---|---|
| OSM `landuse=orchard / vineyard / farmland` via Overture Maps release 2026-12-16.0, `base/land_use` | Box 2 snapshot `T38_data/osm_land_use_box2.geojson`, sha256 `c3dccea347e5a5f0…`. 541 land-use features: **419 orchard, 0 vineyard, 91 farmland**, plus 31 other. | ODbL 1.0, "© OpenStreetMap contributors" |
| COS 2018v4 / 2025v1 (DGT OGC API, fetched by evaluate-cos, retrieved 2026-12-20T00:24:48Z) | Box 2 polygon counts: 418 / 461, as in T33 | CC BY |
| Quintela, Campagnolo & Figueira, Zenodo 10.5281/zenodo.17077905, `dataset_plots_land_cover.zip` (sha256 `39ba6db53d069d28…`, the same zip as T34) | Labelled points, 2018 land cover | CC BY 4.0. Not copied here; download it from Zenodo |

Labels: **[obs]** observation-derived result (our patches compared with a public map), **[pub]** public observation (OSM, COS or Quintela as published), **[unv]** unverified interpretation.

## Headline comparison [obs]

| | Box 2 @ 0.15 (own rule) | Box 2 @ 0.30 | Alqueva @ 0.30 (own rule, T34) | Alqueva @ 0.15 |
|---|---|---|---|---|
| Increase / decrease area (patches ≥ 1 ha) | 1,696.8 / 928.2 ha | 1,025.6 / 798.9 ha | 2,260.2 / 372.4 ha | 3,560.1 / 567.2 ha |
| Increase patches ≥ 50% in OSM orchard (count) | 43 / 86 (50.0%) | 87 / 116 (75.0%) | 160 / 182 (87.9%) | 73 / 88 (83.0%) |
| Same, by area | 75.5% | 71.3% | 83.3% | 93.1% |
| Increase area in OSM orchard / farmland only / no OSM land use | 69.3 / 16.9 / 13.8% | 68.0 / 22.8 / 9.2% | 83.6 / 13.4 / 3.0% | 80.9 / 12.5 / 6.6% |
| Unflagged area in OSM orchard (background) | 21.7% | 26.1% | 43.6% | 37.4% |
| Lift (increase share ÷ background) | 3.20 | 2.61 | 1.92 | 2.16 |
| Decrease patches ≥ 50% in OSM orchard (count; area) | 16 / 56 (28.6%; 39.3%) | 9 / 36 (25.0%; 37.1%) | 5 / 26 (19.2%; 4.2%) | 10 / 37 (27.0%; 10.3%) |
| New OSM orchards (not COS 2018 permanent crop) detected ≥ 50% | 157 / 201 (78.1%) | 76 / 201 (37.8%) | 105 / 176 (59.7%) | 143 / 176 (81.2%) |
| OSM orchards already mapped before Aug 2018 (version 1) flagged ≥ 50% | 0 / 84 | 0 / 84 | 0 / 51 | 3 / 51 (5.9%) |
| OSM vineyards detected ≥ 50% | no OSM vineyards in box | no OSM vineyards in box | 0 / 54 | 9 / 54 (16.7%) |
| **Pixel F1 vs OSM orchard** (published domain), P / R | **0.637** (0.666 / 0.611) | **0.418** (0.624 / 0.315) | **0.587** (0.747 / 0.483) | **0.715** (0.717 / 0.713) |
| Pixel F1 vs COS 2025 permanent crop, same domain, patch polygons | 0.687 | 0.415 | 0.573 | 0.738 |
| Published-style pixel F1 from `reference_cos.json` (pixel flags) | 0.684 | 0.413 | 0.570 | 0.735 |
| OSM orchard vs COS 2025 permanent crop, map vs map, whole box (P / R) | 0.860 (0.928 / 0.801) | same | 0.903 (0.973 / 0.843) | same |

"Published domain" means the same domain as `reference_cos.json`: pixels that are not permanent crop in COS 2018, with COS 2018 water left out. The predicted mask is the increase patch polygons rasterised on the 10 m grid.

**What this says:**
- **At the same threshold, Alqueva agrees with OSM better than box 2.** At 0.30, Alqueva's pixel F1 against OSM is 0.587 and box 2's is 0.418. At 0.15 they are 0.715 and 0.637. Box 2's higher COS F1 in T10 (0.684 against 0.570) comes from its lower threshold, not from the box, which is what T33 found against COS. Against OSM, an independent map, the conclusion is the same.
- **Against OSM, box 2 scores much the same as against COS** (0.637 against 0.687 at 0.15; 0.418 against 0.415 at 0.30). In box 2, as in Alqueva, the two maps agree closely (F1 0.86), so they are not fully independent checks.
- **Lift is higher in box 2** (3.2 at 0.15) because orchards are rarer there (OSM orchard covers 31% of the box, against about half of Alqueva). The increase patches still fall on orchards far more often than chance.
- **Patch hit rate by count is low at 0.15 (50%)**, while the hit rate by area is 75.5%. At 0.15 many flagged pixels join into large patches. Many of the smaller and mid-size patches sit on OSM farmland (section 2).

## 1. Box 2 increase patches on OSM orchards (patch level) [obs]

| Quantity | @ 0.15 | @ 0.30 |
|---|---|---|
| Increase patches ≥ 50% in OSM orchard | 43 / 86; 1,281.1 of 1,696.8 ha | 87 / 116; 731.7 of 1,025.6 ha |
| Increase patches ≥ 10% in OSM orchard | 44 / 86 (51.2%); 1,282.7 ha (75.6%) | 87 / 116 (75.0%); 731.7 ha (71.3%) |
| Increase patches < 50% in OSM orchard | 43 patches, 415.7 ha | 29 patches, 294.0 ha |
| Increase area with no OSM land use | 235.5 ha, of which 49.4% is COS 2025 permanent crop | 95.1 ha, 20.1% COS 2025 permanent crop |

Per-patch values are in `T38_data/T38_box2_t0{15,30}_patches_vs_osm.csv`.

The biggest low-OSM increase patches at 0.15 are almost all OSM farmland, with no COS permanent crop in 2018 or in 2025:
- increase-75: 55.5 ha, 99.5% farmland
- increase-36: 54.2 ha, 92.8% farmland
- increase-37: 37.6 ha, 92.7% farmland
- increase-31: 30.8 ha, 87.7% farmland
- increase-2: 26.3 ha, 84.3% farmland

As at Alqueva (increase-17, -109), these look like annual crops that were green in August 2025 and bare in August 2018 [unv; no image check for this box].

The exception is increase-16 (26.0 ha). It has no OSM land use but is 100% COS 2025 permanent crop, so it is most likely an orchard that OSM has not mapped. At 0.30 the pattern is the same: the largest is increase-103, 54.1 ha, 99.8% farmland.

## 2. Are the OSM orchards found? (fields ≥ 1 ha inside the box) [obs]

"Detected" means at least 50% of the field is flagged increase. "Missed" means less than 10% is flagged.

| Field group | Fields | Area (ha) | @ 0.15 detected / partly / missed (rate; area flagged) | @ 0.30 detected / partly / missed (rate; area flagged) |
|---|---|---|---|---|
| All OSM orchards | 364 | 3,140.0 | 176 / 13 / 175 (48.4%; 37.4%) | 95 / 23 / 246 (26.1%; 22.3%) |
| New since COS 2018 | 201 | 1,580.1 | 157 / 13 / 31 (78.1%; 60.7%) | 76 / 23 / 102 (37.8%; 31.4%) |
| Already permanent crop in COS 2018 | 163 | 1,559.9 | 19 / 0 / 144 (11.7%; 13.9%) | 19 / 0 / 144 (11.7%; 13.2%) |
| OSM version 1, last edited before 18 Aug 2018 | 84 | 998.1 | 0 / 0 / 84 (0%; 0.2%) | 0 / 0 / 84 (0%; 0.0%) |

Per-field values are in `T38_data/T38_box2_t0{15,30}_osm_fields.csv`.

- **The negative control holds at both thresholds:** none of the 84 orchards that OSM already showed before the 2018 scene is flagged. At Alqueva it holds at 0.30 (0/51) but leaks a little at 0.15 (3/51).
- **Few established orchards are flagged.** Only 11.7% of the box 2 fields that were already permanent crop in COS 2018 are flagged, against 35% at Alqueva @ 0.30. The canopy-growth effect T27 saw at Alqueva is much weaker here.
- **New orchards are found at 0.15 (78%) but not at 0.30 (38%).** The box 2 orchards gain less August NDVI than the Alqueva ones, so a threshold of 0.30 misses most of them.

### The misses

- **@ 0.15:** 31 new fields are missed (464.2 ha). In 29 of them, COS 2025 also shows permanent crop, so both maps agree they are orchards now.
- **27 of those 31 (250.9 ha) are flagged *decrease*** over at least 50% of their area. COS 2018 maps them almost entirely as annual crop (2.1.1.1, 242 ha). COS 2025 maps them as orchard (2.2.2.3, 202 ha) or olive grove (2.2.3.3, 48 ha).
- **Reading [unv]:** these are annual summer crops, green in August 2018, replaced by young orchards whose August 2025 cover is lower. A one-sided "NDVI increase = new orchard" test cannot find these. They show up in the decrease class instead, which also explains why 39% of the box 2 decrease area sits on OSM orchards (Alqueva @ 0.30: 4%). At Alqueva this pattern is rare: 1 such field at 0.30, 2 at 0.15. T37 found 5 decrease patches of this kind there (80 ha).
- **@ 0.30:** 102 new fields are missed (809.0 ha). In 97 of them, COS 2025 shows permanent crop. 30 (287.9 ha) are flagged decrease. Most of the rest gained NDVI, but by less than 0.30.

## 3. Vineyards [obs, pub]

**Box 2 cannot test vineyards.** OSM has no vineyard polygons in the box, and COS 2025 maps only 17.4 ha of vineyard (2.2.1.1), of which 1.4 ha is new since 2018. No COS 2025 vineyard pixel is flagged increase at either threshold. 12.8% is flagged decrease at 0.15 and 1.0% at 0.30, but 17 ha is too small an area to draw a conclusion from.

**Alqueva at 0.15 changes the T34 vineyard result.** At 0.30, 0 of the 54 OSM vineyards were flagged. At 0.15, 9 of 54 are detected (16.7%) and 17.7% of vineyard area is flagged. Over COS 2025 vineyard (56 ha), 0.1% is flagged at 0.30 and 5.8% at 0.15. So "vineyards are never flagged" depends on the threshold: it holds at 0.30, not at 0.15. Vineyards are still flagged far less often than orchards at the same threshold (63.5% of Alqueva OSM orchard fields are detected at 0.15).

## 4. COS 2025 classes in box 2 [pub]

COS 2018 mapped almost all permanent crop in box 2 as olive grove (2.2.3.x, about 1,950 ha) and almost no other orchard (2.2.2.x, 7 ha). COS 2025 adds about 1,090 ha of 2.2.2.2 and 2.2.2.3, and olive grove grows to about 2,550 ha. I did not check the class names for these subcodes, so I am not saying which tree species they are [unv]. Most of the decrease-flagged "new orchards" in section 2 are 2.2.2.3.

## 5. Box 2 against Alqueva, in short

- At its own threshold (0.15), box 2 matches OSM at pixel F1 0.637, against 0.587 for Alqueva at its own 0.30. With the threshold held fixed, Alqueva is better: 0.715 against 0.637 at 0.15, and 0.587 against 0.418 at 0.30.
- The negative control (orchards mapped before 2018) holds in both boxes at 0.30, and in box 2 at 0.15 too.
- Box 2 has a type of change that Alqueva mostly lacks: summer annual crops turned into young orchards. It lowers August NDVI and lands in the decrease class.
- Box 2 cannot test vineyards. At Alqueva, the T34 vineyard statement holds only at 0.30.

## 6. Quintela et al. 2018 labelled points [pub vs obs]

306 points fall inside the box 2 grid (Alqueva: 234). The labels describe 2018 land cover. Box 2 has no vineyard or almond points.

| 2018 class | Points | @ 0.15: increase (95% Wilson) / decrease | @ 0.30: increase (95% Wilson) / decrease | In OSM orchard now | In COS 2018 / 2025 permanent crop |
|---|---|---|---|---|---|
| High-density olive | 98 | 0 (≤ 3.8%) / 12 | 0 (≤ 3.8%) / 0 | 99.0% | 100% / 100% |
| Super-high-density olive | 138 | 0 (≤ 2.7%) / 1 | 0 (≤ 2.7%) / 0 | 99.3% | 100% / 100% |
| Forest | 44 | 1 (0.4-11.8%) / 0 | 0 (≤ 8.0%) / 0 | 72.7% | 0% / 0% |
| Other occupations | 26 | 5 (8.5-37.9%) / 10 | 1 (0.7-18.9%) / 9 | 61.5% | 0% / 69.2% |

- **Field-labelled negative control:** none of the 236 points that were already olive in 2018 is flagged increase, at either threshold. That is the same result as Alqueva. At 0.15, 12 of the 98 high-density olive points are flagged decrease, and none are at 0.30.
- **New orchards:** 16 points were "other" in 2018 and lie inside an OSM orchard now. At 0.15, 3 of the 16 are flagged increase (19%, 95% CI 7-43%); at 0.30, 0 of 16. At Alqueva @ 0.15, 5 of 5 are flagged (3 of 5 at 0.30). Ten of the 26 "other" points in box 2 are flagged decrease at 0.15, which fits the annual-crop-to-orchard reading in section 2.
- **COS 2018 agrees with Quintela on every point:** all 236 permanent-crop points are inside COS 2018 permanent crop, and none of the 26 "other" points is.
- **Open question:** 32 of the 44 "forest" points lie inside OSM orchard polygons, but none is COS permanent crop. This could be OSM tagging (for example wooded or agroforestry land mapped as orchard) or a real change. Not checked [unv].

## 7. Files

All in `T38_data/`:
- `T38_<run>_osm_summary.json`: every number in sections 1-3, one file per run, where `<run>` is `box2_t015`, `box2_t030` or `alqueva_t015`. Alqueva @ 0.30 is `T34_data/T34_osm_summary.json`, which my rerun reproduced exactly.
- `T38_<run>_patches_vs_osm.csv`, `T38_<run>_osm_fields.csv`, `T38_<run>_masks.npz`: the same layout as the T34 files.
- `T38_<run>_quintela_points.json`: section 6.
- `osm_land_use_box2.geojson`: the box 2 OSM snapshot (ODbL; keep the attribution with it).
- `alentejo_box2_t030.json`, `alqueva_olive_t015.json`: the two fixed-threshold configs.
- `*_results.json`, `*_reference_cos.json`, `*_patches.geojson`: the pipeline outputs of those two runs. The box 2 @ 0.15 outputs are the T10 files.
- `run_*.log`, `cos_*.log`: the pipeline logs.

Scripts are in `T38_scripts/`.

## Failures and caveats

- My first Overture fetch passed the box argument wrongly (it was joined to the output path), so the script fell back to the Alqueva box. I found this, deleted the file and ran the fetch again correctly. Only the corrected snapshot was used.
- The 0.30 run on box 2 and the 0.15 run on Alqueva use thresholds that neither box's own rule picks. They are only for comparison and are not alternative published results.
- The pipeline at 8280ef0 still computes control p99 with water included (box 2: 0.1363). T33 showed that the water fix gives 0.1308, with the same 0.15 threshold and the same areas, so nothing here changes.
- No orthophoto check was done for box 2. The annual-crop and young-orchard readings rest on COS classes only [unv]. A small T34-style visual sample of the decrease-flagged "new orchards" (section 2) would test this.
- The limits of OSM are the same as in T34. Completeness is unknown (13.8% of the increase area @ 0.15 has no OSM land use), OSM last-edit dates are not planting dates, and Overture drops the `trees=*` tag.
- No thesis prose was written.
