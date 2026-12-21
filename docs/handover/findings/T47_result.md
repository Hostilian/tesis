# T47_result: is a region-wide orchard-expansion map new, and does the open pipeline scale? (pilot, 2,977 km² of the Alqueva perimeter)

- **Status:** done, 20 Dec 2026 (UTC). The design was fixed in `T47_rule.md` (sha256 `e424e226cc07d3bf29f36abacfa6eb03d63b7f3e29308484f53e1d0a48080a77`) before any T47 imagery or COS feature was read. Deviations are listed in section 8.
- **Commit:** Hostilian/tesis `8280ef033b0c95391578a110bb89f0f680596de6`, clean clone, read-only. Repo functions used: `fetch_items`, `item_metadata`, `Grid`, `load_observation`, `keep_patches_ge`, `sha256_file`.
- **Environment:** Python 3.13.18, numpy 2.5.5, scipy 1.18.1, rasterio 1.5.2 (GDAL 3.12.2), shapely 2.x, pyproj 3.8.0, matplotlib (venv, unpinned). 4 CPU cores, 15 GB RAM, no GPU.
- **Commands** (from a work dir; `<sh>` = `/mnt/project-files/sentinel-handover`):
  ```
  python -I <sh>/T47_scripts/t47_fetch.py <repo> <sh>/T20_data/T20_run.json work                                  # 137 s, 8 scenes, 29.8 M px
  python -I <sh>/T47_scripts/t47_cos_fetch.py work/cosW "-8.33,37.84,-7.73,38.41" W cos2018v4,cos2025v1             # ~60 s
  python -I <sh>/T47_scripts/t47_cos_fetch.py work/cosW "-8.33,37.84,-7.73,38.41" W cos2023v1                        # ~30 s
  python -I -W ignore <sh>/T47_scripts/t47_score.py <repo> work work/cosW W work/out                                # 35 s
  python -I -W ignore <sh>/T47_scripts/t47_extra.py work/out work/cosW W work/out                                   # ~40 s
  python -I <sh>/T47_scripts/t47_cohorts.py work/out/T47_scores.json work/out                                       # 2 s
  python -I <sh>/T47_scripts/t47_cos_region.py work/cosR                                                            # ~4.5 min (3 COS editions, 6 threads)
  python -I -W ignore <sh>/T47_scripts/t47_cos_region_stats.py work/cosR work/cosW/nuts2.geojson work/out            # 160 s
  ```
  The NDVI stack (`T47_stack.npz`, 411 MB) and the COS polygon files (~450 MB) were not copied. The commands rebuild them.
- **Data:** public only. Sentinel-2 L2A from Earth Search v1 (COGs on sentinel-cogs). The scenes are the eight T20 annual rule scenes for tile 29SNC, relative orbit 037 (2018-08-13 … 2025-08-13), with valid shares of 0.985–0.999 over the window (`T47_data/T47_fetch.json`). COS 2018 v4, 2023 v1 and 2025 v1 and CAOP 2025 NUTS II come from the DGT OGC API (CC BY 4.0). No cadastre, parcels or private data were used.

Labels: **[obs]** = observation-derived (public imagery scored against public maps). **[pub]** = published figure. **[asm]** = assumption. **[unv]** = interpretation, not checked.

## 1. Headline

1. **The region-wide change map is not new. COS already is one.** DGT's official COS maps every permanent-crop polygon of at least 0.5 ha in all of Alentejo for 2018 and 2025, and it has separate classes for hedgerow ("em sebe") olive and orchards. Differencing the two editions gives **69,064 ha of new permanent crop in Alentejo, 2018→2025**. Hedgerow (super-intensive) olive went from **34,654 to 84,984 ha** (×2.45). High-density canopy orchards went from **11,408 to 34,391 ha** (×3.0) [obs, section 3]. A paper that says "first map of orchard expansion in Alentejo" would be wrong.
2. **The pipeline scales. The frozen rule transfers.** The P2 rule from T39 was applied unchanged to 2,977 km², about 29× the Alqueva box. On 2,187 km² of held-out farmland it scores **pixel F1 0.661 (95% CI 0.630–0.690), P 0.801, R 0.563, OA 0.922 (majority-class OA 0.865), κ 0.62** against COS new permanent crop [obs]. The 10 km block CV picks the frozen 0.08 as best in 4 of 5 folds and 0.06 in the fifth. A full-tile year of imagery reads in about 15 s per scene for this window.
3. **About half of the missed area is orchard planted after 2023, which is structurally invisible.** For new permanent crop that COS already mapped by 2023, recall is **0.708**. For new permanent crop that first appears in COS 2025, recall is **0.076**. When the rule is scored on fields established by 2023, the result is **F1 0.749 (0.726–0.773), OA 0.949 (0.943–0.955), κ 0.72** [obs, not in the rule, section 5].
4. **What is new, as far as the searches found:** an annual **year-of-establishment map** (2019–2024) for the Alentejo boom, together with each cohort's canopy trajectory. These show that the boom's canopy is still growing. In the pilot window, about **37%** of the eventual canopy of the 2019–2024 plantings had not yet appeared by August 2025 (range 32–40% over three reference choices). Section 6 states the assumptions. If the irrigated area stays the same and canopy-driven water use scales with canopy, demand from trees **already in the ground** rises by a factor of about **1.5–1.7** as they mature [obs for the canopy share; the water link is **[asm]/[unv]**]. This is the most novel and most policy-relevant result in T47. It needs the checks in section 9 before it can be a headline.

## 2. Literature check (Part 0)

Searches: Crossref (DOIs below checked), the open web, and the project research report (`research-report/`, G1 verdict). Scopus/WoS were not available.

| Source | What it maps | Relation to T47 |
|---|---|---|
| DGT COS 2018 v4 / 2023 v1 / 2025 v1 (official, CC BY) | All of mainland Portugal, ≥ 0.5 ha polygons, photo-interpreted. 2018/2025 have level-4 classes incl. 2.2.3.3 hedgerow olive and 2.2.2.3 hedgerow orchard. **COS 2023 has only 3 permanent-crop codes** (2.2.1.1 / 2.2.2.1 / 2.2.3.1) | **The existing region-wide map.** It gives snapshot years only, with no year of establishment and no canopy state |
| DGT COSc 2018, 2020–2025 (Sentinel-2, 10 m, annual) | Annual land cover. The product sheet gives accuracy ≥ 80% and lists no olive or orchard class (nomenclature not printed in the fetched sheet) **[unv]** | Annual, but not crop-specific as far as checked |
| Quintela, Campagnolo & Figueira 2025, *Remote Sensing* 17:3979, doi:10.3390/rs17243979 | Alqueva, S1/S2 random forest, **2018 only** | One year, not change |
| Martínez-Ruedas et al. 2025, *Comput. Electron. Agric.*, doi:10.1016/j.compag.2025.110311 | Andalusia, CNN on Sentinel-2, traditional / intensive / super-intensive per parcel, ~80% accuracy | Parcel-level system type, not a change or establishment-year map |
| Abubakar et al. 2023, *Remote Sensing* 15:2420, doi:10.3390/rs15092420 | Orchard / vineyard / olive from S2 phenology | Single-date class map |
| Chen, Jin & Brown 2019, *ISPRS J.*, doi:10.1016/j.isprsjprs.2019.03.012; Brinkhoff & Robson 2020, *Remote Sensing* 12:2245, doi:10.3390/rs12142245 | Planting year of tree crops from Landsat stacks (rubber; Australian macadamia, national scale) | **The method idea is not new.** Cite these as precedents |
| Muñoz-Rojas et al. 2024, Landscape Series ch. 28, doi:10.1007/978-3-031-57956-1_28 | Olive in Alentejo from CORINE 2018 | No multi-year satellite map |
| Darouich, Ramos & Pereira 2026, *Agric. Water Manag.* 325:110176, doi:10.1016/j.agwat.2026.110176 | Water use of intensive and super-intensive olive in the Roxo district (8,561 ha), using S2 for ground-cover fraction | The closest water study. It works at district scale for fixed orchard classes, with no establishment cohorts |
| Allen & Pereira 2009, *Irrig. Sci.*, doi:10.1007/s00271-009-0182-z | Kc from ground-cover fraction and height | The physical link for section 6 |

**Verdict (rule criterion "region-wide map is new"):** the change map itself fails the criterion because COS exists. The **establishment-year and canopy-maturity layer** passes, as far as these searches reach. No published map gives the year of establishment 2018–2025 at field scale for Alentejo or the Alqueva perimeter.

## 3. Official baseline: COS, all of Alentejo NUTS II [obs]

Polygons are clipped to the CAOP 2025 Alentejo NUTS II polygon (2,733,004 ha) and overlaid in EPSG:3763. File: `T47_data/T47_cos_alentejo.json`.

| COS level 4 | 2018 (ha) | 2025 (ha) | New on non-permanent land 2018→2025 (ha) |
|---|---|---|---|
| 2.2.3.3 Olival em sebe (hedgerow olive) | 34,654 | 84,984 | **34,492** |
| 2.2.2.2 Pomares em copa de alta densidade | 11,408 | 34,391 | **20,986** |
| 2.2.2.3 Pomares em sebe (hedgerow orchard) | 4,079 | 8,438 | 4,177 |
| 2.2.1.1 Vinhas | 29,751 | 31,726 | 3,226 |
| 2.2.3.2 Olival em copa de alta densidade | 62,273 | 53,106 | 3,170 |
| 2.2.2.1 Pomares em copa de baixa densidade | 4,299 | 6,526 | 2,275 |
| 2.2.3.1 Olival em copa de baixa densidade | 116,176 | 108,724 | 739 |
| **All permanent crop (2.2)** | **262,641** | **327,897** | **69,064** |

- Permanent crop in 2018 that is no longer permanent crop in 2025: 3,808 ha.
- COS 2023 total permanent crop: 319,639 ha (coarser codes only).
- Of the 69,064 ha, 32,713 ha (47%) lies in the pilot window's farmland domain D.
- Fetch check: the tiled fetch kept 55,375 / 56,858 / 31,846 unique features for 2018 / 2025 / 2023. The single-bbox `numberMatched` for 2018 was 56,472. A page-by-page check of the first 5,000 single-bbox features found 0 missing from the tiled set, so the gap looks like an over-count by the server's inexact bbox test (as T19 found) **[unv]**.

## 4. Pilot window W: P2 held-out scores [obs]

- W = 29SNC pixels x 560,000–609,780, y 4,190,220–4,250,000 (EPSG:32629). That is 4,978 × 5,978 px = 2,977 km².
- D = valid in 2018 and 2025, not COS 2018 permanent crop, not COS 2018 water, not SCL water. D covers 2,277 km².
- Held-out = D minus the Alqueva box and box 2. That leaves 2,187 km² (21.9 M px), none of it used for any choice.
- Target: COS 2025 permanent crop inside D.

| Rule | P | R | F1 (2 km block 95% CI, 722 blocks) | OA | OA majority | κ | Flagged (ha) | COS target (ha) |
|---|---|---|---|---|---|---|---|---|
| **P2** (g2024 & g2025 > 0.08) | 0.801 | 0.563 | **0.661 (0.630–0.690)** | 0.922 | 0.865 | 0.619 | 20,799 | 29,597 |
| C12 (g2025 > 0.12) | 0.796 | 0.563 | 0.659 (0.630–0.686) | 0.921 | 0.865 | 0.616 | 20,911 | 29,597 |

- P2 95% CIs: P 0.771–0.829, R 0.528–0.599, OA 0.913–0.930.
- **Rule criterion "scales": met.** Held-out F1 0.661 is within 0.10 of box 2's 0.706, and the CV-optimal threshold is within 0.06 of 0.08 (table below).
- **Threshold curve on the held-out set** (`T47_threshold_curve.csv`): F1 is 0.553 / 0.629 / 0.659 / **0.661** / 0.645 / 0.619 at t = 0.02 / 0.04 / 0.06 / **0.08** / 0.10 / 0.12, and 0.306 at 0.30. The published Alqueva 0.30 would lose half the F1 at region scale.
- **10 km block CV** (30 blocks, 5 folds, seed 47):

  | Fold | Best t on training folds | Test F1 at that t | Test F1 at frozen 0.08 |
  |---|---|---|---|
  | 0 | 0.08 | 0.752 | 0.752 |
  | 1 | 0.08 | 0.643 | 0.643 |
  | 2 | 0.06 | 0.621 | 0.641 |
  | 3 | 0.08 | 0.536 | 0.536 |
  | 4 | 0.08 | 0.631 | 0.631 |

  Pooled CV F1 = 0.658, OA 0.920.
- **F1 per 10 km cell** (30 cells with ≥ 50 ha of target; `T47_cells_10km.csv`): min 0.21, median 0.624, max 0.869. The weakest cells (row 1 col 4, F1 0.21; row 0 col 1, 0.32; row 0 col 4, 0.35) hold only 124–172 ha of target. The large-target cells score 0.62–0.87.
- **Object level** (held-out): 291 of 555 contiguous COS new-permanent regions ≥ 1 ha are ≥ 50% flagged, which is 66.4% of their area. 1,084 of 1,623 flagged patches ≥ 1 ha are ≥ 50% inside COS new permanent crop.
- **Canopy-growth false flags:** 27.4% of COS 2018 permanent-crop pixels are flagged by P2 (C12: 23.9%). These are older orchards that kept growing, so D must keep excluding COS 2018 permanent crop.

## 5. Why recall is 0.56: young orchards [obs]

Source: `T47_extra.json`, held-out D.

| COS new permanent crop | ha | Recall |
|---|---|---|
| Already permanent in COS 2023 | 22,798 | **0.708** |
| First permanent in COS 2025 (planted ~2023–2025) | 6,800 | **0.076** |

- 49% of the missed area is COS-2025-only. 97% of the hits were already permanent in COS 2023.
- **Score on fields established by 2023** (target = permanent in COS 2023 and 2025; COS-2025-only pixels removed from the domain): P 0.796, R 0.708, **F1 0.749 (0.726–0.773)**, **OA 0.949 (0.943–0.955)**, OA majority 0.892, κ 0.721. This was not in the rule (section 8). Report it as "for orchards at least about two seasons old", next to the main score, never instead of it.
- **Recall by COS 2025 class:**

  | COS 2025 class | ha | Recall |
  |---|---|---|
  | Hedgerow olive 2.2.3.3 | 15,152 | 0.536 |
  | High-density canopy orchard 2.2.2.2 | 9,598 | 0.646 |
  | Hedgerow orchard 2.2.2.3 | 2,152 | 0.568 |
  | High-density olive 2.2.3.2 | 1,600 | 0.417 |
  | Vineyard 2.2.1.1 | 815 | 0.517 |
  | Low-density orchard 2.2.2.1 | 166 | 0.037 |
  | Low-density olive 2.2.3.1 | 115 | 0.150 |

**On the 0.92 target:** OA is 0.922 on all held-out farmland and 0.949 on fields established by 2023. Both are honest numbers, but most of the OA comes from the large "no change" class. Always print OA next to its majority baseline (0.865 / 0.892) and κ, or reviewers will treat it as inflated. F1 is the metric that matters here. It is 0.66 overall and 0.75 for fields at least two seasons old.

## 6. Year of establishment and canopy maturity (the water link)

- **Definition** (rule): for P2 pixels, the first year Y in 2019–2024 with NDVI gain over Aug 2018 > 0.08 that stays > 0.08 in every later valid year. This is the **year the canopy became visible**, which lags planting by about 1–3 years **[unv]**.
- **Raster:** `T47_data/T47_establishment_year.tif` (EPSG:32629, 10 m, uint16, 0 = not flagged). It contains all P2 flags, including flags on COS 2018 permanent crop. Use `T47_masks.npz` `D` to keep new land only.
- **Cohorts in D** (`T47_cohorts.csv`, figure `T47_data/T47_cohort_trajectories.png`):

| First visible | ha flagged | of which COS 2025 perm (ha) | Share COS 2023 perm | Median gain 2025 | Canopy fraction 2025 (vs ref 0.445) |
|---|---|---|---|---|---|
| 2019 | 2,164 | 1,447 | 0.67 | 0.413 | 0.93 |
| 2020 | 4,621 | 3,884 | 0.85 | 0.359 | 0.81 |
| 2021 | 3,190 | 2,841 | 0.90 | 0.321 | 0.72 |
| 2022 | 2,950 | 2,542 | 0.86 | 0.287 | 0.64 |
| 2023 | 3,827 | 3,053 | 0.78 | 0.259 | 0.58 |
| 2024 | 6,737 | 5,093 | 0.69 | 0.174 | 0.39 |
| **Total** | **23,489** | 18,859 | | | mature-equivalent 14,780 ha |

- **Observation [obs]:** every cohort's median gain keeps rising for 3–4 years after it first crosses 0.08. Only the 2019 cohort levels off (0.46 in 2023–2024). All cohorts dip in 2025 (−0.02 to −0.05), which is probably a scene or weather effect, as in T25's negative scene shift **[unv]**. The 2024 cohort is the largest (6,737 ha), so the boom had not ended by the 2024 imagery.
- **Canopy not yet arrived:** reference = 2019 cohort's mean gain over 2023–2025 (0.445). The flagged area is 23,489 ha, but its canopy equals only 14,780 mature hectares, so **37.1%** of the canopy is still to come. The other two references give 39.7% (2019-cohort max, 0.465) and 32.1% (2019 cohort's 2025 value, 0.413). Multiplier at maturity: **×1.47–1.66**.
- **Water [asm/unv]:** if canopy-driven crop water use scales linearly with NDVI gain (A-T47-1), the canopy still to come on COS-confirmed new orchards is about 6,900 mature-equivalent ha. T46's per-ha full-size figures are about 4,900 m³/ha (EDIA allocation) to about 9,600 m³/ha (FAO-56 demand). On that basis, trees already planted in this window alone would add roughly **34–67 hm³/yr** of demand as they mature, with no new planting.
  - Caveat: Allen & Pereira 2009 give Kc as a concave function of ground cover, so young orchards use relatively more water than a linear rule implies. **The linear link overstates the increase still to come.**
  - Caveat: NDVI gain is not ground-cover fraction.
  - Treat the hm³ figure as an order of magnitude to be tested, not a result.

## 7. Feasibility and compute for all of Alentejo

- **Measured in the pilot:** 29.8 M px × 8 scenes took 137 s to read (10–30 s per scene). Scoring took 35 s. Peak RAM was about 8 GB with float32 arrays.
- **Alentejo NUTS II is 27,330 km², about 9.2× W.** It spans roughly 29SNB, 29SNC, 29SND, 29SPB, 29SPC, 29SPD and parts of 29SMC/29SMD/29PPC **[unv: exact tile list]**. Each tile needs its own annual scene picks under the T20 rule, because the T20 picks are validated only for 29SNC.
- **Estimate:** about 25 min of reads plus about 10 min of scoring on 4 cores, if processed in tile chunks (int16 storage, about 1.9 GB per full tile for 8 scenes). COS polygons for all of Alentejo are already fetched (section 3).
- This fits a GitHub Actions job (6 h limit, 7 GB RAM on a standard runner) if each tile is processed in 2 × 2 sub-windows.

## 8. Deviations from T47_rule.md

1. The rule named the Alentejo bounding-box COS files for W. The score used a W-only COS fetch (same filter, bbox −8.33, 37.84, −7.73, 38.41: 4,109 / 4,363 / 2,491 features for 2018 / 2025 / 2023), because the single-bbox regional fetch was too slow and once failed on a proxy reset. The labels are the same polygons.
2. Not in the rule, added after the main scores:
   - the score on fields established by 2023, plus recall split by COS 2023 status and by COS 2025 class (section 5);
   - the COS 2023 overlay;
   - the T46-based hm³ range (section 6).
3. OSM was not scored. The optional Overture read for W was skipped for time.
4. The `object_level_P2` note string in `T47_scores.json` is a leftover. The regions are scipy 4-connected components of target ∩ held-out D.

## 9. What would make the canopy-maturity result publishable

1. **Validate establishment years.** Check against orthophotos 2018 / 2021 (if served) / 2023 OrtoSat / 2025 on a stratified sample per cohort, or against the T35 protocol. Report the lag between planting and visibility.
2. **Replace "NDVI gain" with ground-cover fraction.** Use a published S2 relation for hedgerow olive (Santos 2023 EVI→fc; Darouich 2026), then Kc from fc with Allen & Pereira 2009.
3. **Split cohorts by COS 2025 class** (hedgerow olive vs canopy orchard, mostly almond **[unv]**), because the two crops have different mature canopy and water needs.
4. **Run all of Alentejo** (section 7) and compare the total with EDIA's yearly permanent-crop series (T27), as context.
5. **Check the 2025 dip** against a second late-August 2025 scene.

## 10. Files

- `T47_rule.md`: the rule, fixed before any data was read.
- `T47_scripts/`: `t47_fetch.py`, `t47_cos_fetch.py`, `t47_score.py`, `t47_extra.py`, `t47_cohorts.py`, `t47_cos_region.py`, `t47_cos_region_stats.py`.
- `T47_data/`: the scores and run files.
  - Scores and stats: `T47_scores.json`, `T47_extra.json`, `T47_cos_alentejo.json`.
  - Tables: `T47_cohorts.csv`, `T47_cohorts_summary.json`, `T47_cells_10km.csv`, `T47_threshold_curve.csv`.
  - Rasters and masks: `T47_establishment_year.tif`, `T47_masks.npz` (P2, D, HO, c25perm, c18perm, est).
  - Figure: `T47_cohort_trajectories.png`.
  - Run and fetch logs: `T47_fetch.json`, `t47_fetch.log`, `T47_cos_fetch_W_*.json`, `T47_cos_region_fetch.json`.

## 11. Frozen ML model (T45 M1) on the same window [obs]

- **Rule:** `T47_ml_rule.md` (sha256 `c6efda2017fdb12ee647c01ed53cb707ffefa6fc59db8e0aafc5b992dd96d746`).
  - Timing: it was written while `t47_ml.py` was already predicting, but before any M1 output on W was read or scored.
- **Model:** T45 M1 (LightGBM 4.7.0, T45 hyper-parameters), trained once on all of the Alqueva box exactly as in T45's box-2 transfer: T36 D, COS 2025 target, 200,000 px, rng 45.
  - Saved as `T47_data/T47_M1_frozen_lgbm.txt`, sha256 `e0aec65f645b9006d046130bf136233acb37c52d0d5e603f7e3823d9ac2939ad`.
  - Inputs: 44 features, 11 layers (published pair, May 2025, eight T20 annual scenes).
  - Flag rule: p > 0.5, jointly valid on the published pair, not SCL water, patches ≥ 1 ha.
  - Nothing was tuned on W.
- **Scoring:** same held-out D, target and 2 km blocks as section 4. P2 is re-scored on the same pixels.

| Scope | Rule | P | R | F1 (2 km block 95% CI) | OA | OA majority | κ | Flagged ha |
|---|---|---|---|---|---|---|---|---|
| All held-out farmland (2,187 km²) | **M1** | **0.946** | **0.708** | **0.810 (0.787–0.831)** | **0.955** | 0.865 | **0.785** | 22,157 |
| | P2 | 0.801 | 0.563 | 0.661 (0.630–0.690) | 0.922 | 0.865 | 0.619 | 20,799 |
| | M1 − P2 | | | **+0.133 to +0.165** | | | | |
| Fields established by 2023 | **M1** | **0.942** | **0.855** | **0.896 (0.879–0.910)** | **0.979** | 0.892 | **0.884** | 20,692 |
| | P2 | 0.796 | 0.708 | 0.749 (0.726–0.773) | 0.949 | 0.892 | 0.721 | 20,280 |
| | M1 − P2 | | | **+0.129 to +0.165** | | | | |

- COS target: 29,597 ha on all held-out farmland. On fields established by 2023 the target is 22,798 ha, with 6,800 ha of COS-2025-only new permanent crop left out.
- **Transfer holds at scale.** M1's held-out F1 is 0.810 on 2,187 km² it never saw, against 0.888 in box 2 (T45) and 0.932 in Alqueva CV. Precision stays at 0.95.
- **Recall by COS 2023 status:**

  | COS new permanent crop | ha | M1 recall | P2 recall |
  |---|---|---|---|
  | Already permanent in COS 2023 | 22,798 | **0.855** | 0.708 |
  | First permanent in COS 2025 only | 6,800 | **0.216** | 0.076 |

  The youngest plantings are still mostly missed.
- **F1 per 10 km cell** (30 cells, `T47_ml_scores.json`): min 0.556, median 0.775, max 0.945. The three weakest cells (row 0 col 3, row 0 col 1, row 1 col 4) hold only 124–174 ha of target.
- **On the targets the person set:**
  - F1 ≥ 0.92 is not reached on held-out land. The best honest figure is 0.896 (0.879–0.910) for fields established by 2023.
  - Accuracy ≥ 0.92 is reached: 0.955 on all held-out farmland and 0.979 on fields established by 2023. Always print it next to the majority baseline (0.865 / 0.892) and κ (0.785 / 0.884).
- **Caveat:** M1 is trained to reproduce COS, so high agreement with COS partly means "it learned COS". OSM (independent) was not scored on W. T45 found OSM F1 0.08–0.11 lower than COS F1, so expect a similar gap here **[unv]**.
- **M1 cohorts in D** (T47 establishment definition applied to M1 flags):

  | First visible | M1 ha | of which COS 2025 perm (ha) | Median gain 2025 |
  |---|---|---|---|
  | 2019 | 1,502 | 1,391 | 0.42 |
  | 2020 | 3,972 | 3,855 | 0.365 |
  | 2021 | 2,949 | 2,835 | 0.319 |
  | 2022 | 2,602 | 2,541 | 0.276 |
  | 2023 | 3,145 | 3,027 | 0.261 |
  | 2024 | 5,026 | 4,878 | 0.189 |
  | 2025 | 1,426 | 1,331 | 0.127 |
  | No persistent NDVI gain | 4,561 | 4,090 | −0.027 |

  - 90% of the "no persistent NDVI gain" flags are COS new permanent crop. These are most likely orchards planted on land that was already green in Aug 2018 (pivot land, T40) **[unv]**. The NDVI-gain cohort method cannot date them.
  - The canopy staircase seen for P2 (section 6) holds for M1 flags as well.
- **Files:**
  - `T47_scripts/t47_ml.py` (train, freeze, predict W; 581 s) and `t47_ml_score.py`.
  - `T47_data/T47_ml_scores.json`, `T47_ml_run.json`, `T47_ml_masks.npz` (M1 flags, joint, water, est_M1).
  - `T47_M1_probability_x250.tif` (p × 250, uint8) and `T47_M1_frozen_lgbm.txt`.
  - Commands:
    ```
    python -I <sh>/T45_scripts/t45_fetch.py <repo> <repo>/pipeline/case_studies/alqueva_olive.json <sh>/T20_data/T20_run.json work/t45
    python -I -W ignore <sh>/T47_scripts/t47_ml.py <repo> <sh> work/t45/alqueva_olive_bands.npz work work/ml
    python -I -W ignore <sh>/T47_scripts/t47_ml_score.py work/out/T47_masks.npz work/ml/T47_ml_W.npz work/T47_stack.npz work/cosW work/ml
    ```

## 12. Alentejo-wide run (GitHub Actions, no tokens needed)

- **Branch:** [`claude/alentejo-orchard-run`](https://github.com/Hostilian/tesis/tree/claude/alentejo-orchard-run), commit 15194c1. It is not merged and has no PR.
- **Contents:** `pipeline/regional/alentejo_run.py` (plan / tile / aggregate), the frozen model with its sha256, a README, and `.github/workflows/alentejo-orchard-run.yml`.
- **What the run does:**
  - It uses one job per tile, caches finished tiles, and uploads rasters as artifacts.
  - It commits `docs/regional/alentejo_summary.md` and its `.json` back to the branch.
  - It scores M1 and P2 against COS 2025 with 2 km block bootstraps over the whole region (Alqueva box and box 2 excluded).
- **Plan (checked here):** 6 tiles, all with complete scenes: 29SNB, 29SNC, 29SND, 29SPC and 29SPD on orbit 037, 29SPB on orbit 137. For 29SNC the plan picks exactly the T20 annual scenes and the published pair/seasonal scene.
- **Tile cores:** each tile is counted only inside its 100 km core clipped to Alentejo, so overlaps are not double-counted.
- **Smoke test:** one sixty-fourth of 29SNC (sub-window 55, 4,536 ha of D), run end to end.
  - Scores: M1 F1 0.867, P2 0.783. Fields established by 2023: M1 0.920.
  - These are a smoke test only, not results.
- **Timing:** this sandbox needs about 35–40 min per full tile.
- **Run 50658506756** started on push: https://github.com/Hostilian/tesis/actions/runs/50658506756
- **Differences from the W pilot:** scene picks for the other tiles use tile-level validity (`s2:nodata_pixel_percentage` < 5 %, cloud < 1 %) instead of the Alqueva-box validity test, and the May / published-date scenes follow the same date rules per tile.

### 12.1 Alentejo-wide result [obs]

GitHub Actions run 50658506756 finished at about 19:10 UTC on 20 Dec 2026. All 6 tiles and the aggregate step succeeded. Each tile took 23–42 min. The summary was committed to the branch as `docs/regional/alentejo_summary.md`, with a `.json` and per-tile `tile_*.json`. The rasters are workflow artifacts, kept 90 days; they can't be downloaded here because the artifact host is blocked by this sandbox's network.

**Coverage.** The run covers 27,304 km² of Alentejo cores. D (the farmland domain) is 23,420 km².

**Consistency check.** COS new permanent crop inside D comes to **68,459 ha**. The independent polygon overlay in section 3 gives 69,064 ha, so the two agree.

**Region-wide scores.** These are scored on the held-out area, with 2 km block 95% CIs:

| Scope | Rule | P | R | F1 (95% CI) | OA | OA majority | κ | Flagged ha |
|---|---|---|---|---|---|---|---|---|
| All new permanent crop | **M1** | 0.559 | 0.675 | **0.612 (0.591–0.634)** | 0.976 | 0.972 | 0.600 | 77,757 |
| | P2 | 0.293 | 0.519 | 0.375 (0.353–0.397) | 0.952 | 0.972 | 0.352 | 114,155 |
| | M1 − P2 | | | **+0.225 to +0.248** | | | | |
| Established by 2023 | **M1** | 0.543 | 0.828 | **0.656 (0.632–0.680)** | 0.982 | 0.979 | 0.647 | 75,015 |
| | P2 | 0.287 | 0.660 | 0.400 (0.377–0.424) | 0.958 | 0.979 | 0.382 | 113,192 |

**Reading.** Over all of Alentejo, M1's precision falls to 0.56. OA is 0.976, but that is almost the same as the majority-class OA of 0.972, so **OA carries no information at regional scale**. Report κ and F1.

**Where the errors are.** The per-tile flagged area in D can be compared with the COS target. Per-tile scores need the `blocks.json` files, which are inside the blocked artifacts.

| Tile (landscape) | COS new perm (ha) | M1 flagged (ha) | P2 flagged (ha) |
|---|---|---|---|
| 29SNC (Alqueva west, irrigated) | 28,380 | 27,227 | 28,266 |
| 29SPC (Alqueva east, irrigated) | 22,963 | 20,852 | 20,594 |
| 29SNB (south-west, mostly dryland) | 7,392 | 16,260 | 22,780 |
| 29SPD (north-east) | 5,771 | 8,247 | 17,854 |
| 29SND (north-west) | 2,649 | 6,522 | 11,406 |
| 29SPB (south-east, orbit 137) | 1,303 | 2,521 | 16,637 |

In the two irrigated Alqueva tiles, M1's flagged area matches COS to within 4–9%, and the W pilot gave F1 0.81. In the dryland tiles M1 flags about 2–2.5 times the COS area. M1 was trained only on irrigated Alqueva land, so these extra flags are most likely green-up of rainfed land, pasture or forest that the model never saw **[unv]**.

**Verdict.** The frozen model transfers within the irrigated landscape it was trained on. It does **not** transfer unchanged to all of Alentejo.

The two honest options are:
1. Restrict the claim to the Alqueva irrigated area: a mask from tile cores 29SNC and 29SPC, or the EDIA perimeter if a public boundary can be found.
2. Retrain with dryland negatives. That is a new model, and it would need a new pre-registered rule and new held-out regions.

**Cohorts (region-wide).** The same caveat applies.
- M1 flags with no persistent NDVI gain: 26,393 ha, of which only 9,221 ha are COS new permanent crop.
- P2's largest cohort is 2024 with 41,648 ha, of which only 8,658 ha are COS new permanent crop. P2's late cohorts are mostly dryland noise, possibly a wet 2024 **[unv]**.
- Only the irrigated tiles support the canopy-maturity reading in section 6.

