# T43: Neves-Corvo with and without median centring (20 Dec 2026)

**Status: done.** Base: Hostilian/tesis `8280ef0` plus the T24 six-patch series (tree `20fde07`), then one local scratch commit that adds `pipeline/case_studies/neves_corvo_mine_uncentred.json`. That file is the published Neves config with `center_delta` removed and a new `case_id`. Nothing else was changed, and nothing was pushed.

Both cases ran through the full CLI chain in the pinned environment: `run`, `evaluate-cos` (DGT live), `run_robustness.py` with the published arguments, and `verify_independent.py`.

**Short answer.** Without centring, the same rule gives the same threshold (0.05). The map then flips to 81 ha of increase and 2,356 ha of decrease. The decrease covers 50 % of the valid box and 51 % of land that COS maps as unchanged. The mine increase shrinks from 178 ha to 59 ha (inside the same patch). The concentration of increase flags in the COS mine area holds in both runs. Precision against COS 1.6.x is 0.53 centred and 0.73 uncentred, against a base rate of 0.080. Recall is what collapses (0.46 → 0.16).

All numbers are [OBS] (observation-derived results) unless marked otherwise.

## Run record

| Item | Value |
|---|---|
| Code | `8280ef0` + `T24_combined/0001-0006` + scratch config commit (local `0efb5ca`, `case_study_code_dirty` false in both manifests) |
| Python | 3.12.5, `linux/requirements-linux.hashes.txt` installed with `--require-hashes`: numpy 2.2.2, scipy 1.15.3, rasterio 1.5.0 / GDAL 3.12.1, pystac-client 0.8.6, pyproj 3.7.2, matplotlib 3.11.0 (= published manifests) |
| Data | Earth Search v1 STAC + sentinel-cogs COGs; COS 2018v4 / 2025v1 live from ogcapi.dgterritorio.gov.pt (230 / 231 polygons, same as T24) |
| Scenes | main S2A 2018-08-18 → S2C 2025-08-21, control S2C 2025-08-01 → 08-21; second pair S2B 2018-08-23 → S2B 2025-08-26, control S2A 2025-08-03 → 08-26 (all as published) |
| Run ids | `neves_corvo_mine-20261220T150831Z`, `neves_corvo_mine_uncentred-20261220T150939Z` |
| Run time | about 45 s per case (run 11-14 s, COS ~5 s, robustness ~25 s, independent check 8-10 s) |
| Compare | `python -I T43_scripts/t43_compare.py <repo> <out> c224297` (c224297 = my local T24 output commit) |
| Re-run all | `T43_scripts/run_t43.sh <empty dir> /mnt/project-files/sentinel-handover` |

## Checks

- **Centred run = T24 published.** Threshold, the whole `change` block of `results.json`, and the whole `bootstrap`, `threshold_curve` and second-pair areas in `robustness.json` are byte-equal to the T24 output commit.
- **Independent check ALL MATCH for both cases** (`verify_independent.py` honours `center_delta`, so it rebuilds the uncentred numbers too: 81.07 / 2,356.28 ha).
- Uncentred delta raster = centred raster + (−0.054017648) to within 1.5e-8 on every pixel, so the two runs differ only by the shift.
- The uncentred areas equal T21 (S2 uncentred 81 ha / 2,356 ha in patches) and T26 rule C2 (81.07 / 2,356.28 ha, F1 0.258).

## 1. Main pair, threshold 0.05 in both

| | Centred (published) | Uncentred |
|---|---|---|
| raw median Δ (main) | −0.0540 | −0.0540 (not removed) |
| control median before centring | (set to 0) | −0.0060 |
| control p99 \|Δ\| | 0.0492 | 0.0493 |
| threshold | **0.05** | **0.05** |
| increase, patches ≥ 1 ha | **326.99 ha** (46 patches) | **81.07 ha** (10 patches) |
| decrease, patches ≥ 1 ha | **284.22 ha** (54 patches) | **2,356.28 ha** (66 patches) |
| increase / decrease share of valid px (before patch filter) | 7.0 % / 6.1 % | 1.7 % / **50.2 %** |
| control flagged share at threshold | 0.966 % | 0.967 % |
| independent check | ALL MATCH | ALL MATCH |

The control pair carries almost no shift (−0.006), so the threshold rule is blind to centring (as T26 found). The −0.054 shift builds up between the 2018 and 2025 summers, and T25 shows every year from 2019 to 2025 is below 2018.

## 2. COS agreement

### Mine scoring used by `robustness.json` (increase flags vs COS 2025 1.6.x)

Base rate: 37,485 of 469,310 scored pixels are COS 2025 mines and quarries (0.080).

| Block bootstrap, 1,000 reps, seed 20261126 | Centred: estimate [95 % CI] | Uncentred: estimate [95 % CI] |
|---|---|---|
| tp / fp / fn | 17,299 / 15,400 / 20,186 | 5,885 / 2,222 / 31,600 |
| precision, 250 m (775 units) | 0.529 [0.442, 0.613] | **0.726** [0.540, 0.874] |
| precision, 1 km (56 units) | 0.529 [0.269, 0.698] | 0.726 [0.302, 0.982] |
| recall, 250 m | 0.461 [0.405, 0.519] | **0.157** [0.110, 0.207] |
| recall, 1 km | 0.461 [0.350, 0.574] | 0.157 [0.057, 0.268] |
| F1, 250 m | 0.493 [0.433, 0.546] | **0.258** [0.186, 0.328] |
| F1, 500 m (208 units) | 0.493 [0.390, 0.566] | 0.258 [0.147, 0.364] |
| F1, 1 km | 0.493 [0.325, 0.589] | 0.258 [0.100, 0.410] |
| F1, 2 km (16 units) | 0.493 [0.287, 0.586] | 0.258 [0.070, 0.428] |

- Every precision interval in both runs, at every block size, stays above the 0.080 base rate. The 2 km uncentred lower bound (0.172) is the closest.
- The F1 intervals do not overlap at 250 m or 500 m. They overlap at 1 km and 2 km.
- `robustness.json` labels the flag "BSI increase (median-centred)" in both files. That text is hard-coded, so in the uncentred file the label is wrong. The numbers are right.

### Full `reference_cos.json` matrix (selected rows; all rows in `T43_data/T43_comparison.csv`)

| COS category (px) | flagged increase, centred → uncentred | flagged decrease, centred → uncentred |
|---|---|---|
| mining 2025, 1.6.x (37,485) | 46.1 % → 15.7 % | 6.7 % → 17.4 % |
| new mining, not 1.6.x in 2018 (2,300) | 4.6 % → 0 % | 41.2 % → 72.0 % |
| stable non-permanent, no water (458,778) | 6.9 % → 1.8 % | 6.2 % → **50.8 %** |
| stable permanent crop (3,333) | 3.6 % → 0 % | 0 % → 31.4 % |
| water 2025 (7,199) | 11.6 % → 0 % | 0 % → 20.2 % |

Using pixels with the same COS level-4 code in 2018 and 2025 (not water, 459,315 px): 6.0 % are flagged decrease centred and **50.5 %** uncentred. By COS 2025 level 1 (`T43_cos_level1_composition.csv`), the uncentred decrease covers 64 % of pasture (3.x), 54 % of agriculture (2.x) and 36-41 % of forest, agroforestry and scrub. Pasture's raw median Δ is −0.064. Artificial land, including the mine, has a raw median Δ of −0.007.

## 3. The 178 ha mine patch (`increase-19`) and the other increase patches

Computed on the pixels of each published centred patch (`T43_centred_patches_raw.csv`, all 100 patches matched to the pixel).

| increase-19 | value |
|---|---|
| area | 178.26 ha (17,826 px), 90.9 % inside COS 2025 1.6.x |
| median Δ centred / raw | +0.093 / **+0.039** |
| pixels with raw Δ > +0.05 | 41.7 % |
| area still in an uncentred increase patch | **58.85 ha (33 %)** |
| pixels flagged decrease uncentred | 0 |

- The uncentred increase is a strict subset of the centred one (the shift only lowers Δ). Of its 81.07 ha, 58.85 ha is in the mine patch. Another 22.2 ha is in three patches outside COS mining (increase-1, 15.9 ha; increase-27, 5.3 ha; increase-32, 1.0 ha). The other 42 centred increase patches vanish.
- All 284.22 ha of centred decrease patches stay flagged decrease uncentred.
- This agrees with T25: the mine patch median never passes +0.05 raw. What is new here is that a third of its area does pass at the pixel level, so the mine patch shrinks rather than vanishes.

## 4. Threshold robustness

### Alternative thresholds (fine curve in `T43_threshold_curve.csv`, 0.01-0.20)

| t | centred inc / dec ha | centred mine F1 | uncentred inc / dec ha | uncentred mine F1 |
|---|---|---|---|---|
| 0.05 (rule) | 326.99 / 284.22 | 0.493 | 81.07 / 2,356.28 | 0.258 |
| 0.075 (T26 bootstrap alternative, 41 % of reps) | 129.66 / 53.45 | 0.367 | 51.52 / 1,094.82 | 0.158 |
| 0.10 | 85.58 / 15.00 | 0.271 | 27.60 / 373.36 | 0.069 |

- Uncentred, the decrease map covers less than 10 % of the box only from t = 0.10. At that point the mine F1 is 0.07.
- Uncentred mine F1 peaks at the lowest threshold tested (0.436 at t = 0.01, where the control pair flags 39 % of pixels). Centred F1 peaks at the rule value, 0.05 (T26). Neither peak is a basis for picking a rule.
- Threshold-rule robustness (LOBO, trimming, block bootstrap of the control p99) is not repeated here. T26 ran every rule with the control both centred and uncentred, and the thresholds agree (p99 0.0492 vs 0.0493; bootstrap 1,178/819/3 vs 1,175/823/2 replicates at 0.05/0.075/0.10). Section 1 confirms this for the CLI run.

### Second date pair (same rule, 2018-08-23 → 2025-08-26)

| | Centred | Uncentred |
|---|---|---|
| raw median Δ | −0.0432 | −0.0432 |
| control p99 / threshold | 0.0516 / 0.075 | 0.0510 / 0.075 |
| increase / decrease ha | 141.20 / 45.43 | 60.79 / 652.65 |
| mine F1 at 0.075 | 0.357 | 0.187 |
| increase Jaccard with main pair, each at own threshold | 0.40 | 0.63 |
| increase Jaccard, both at 0.05 | 0.67 | 0.65 |

The second pair also has a scene-wide negative shift (−0.043), smaller than the main pair's. Uncentred increase is more stable across date pairs at their own thresholds (0.63 vs 0.40), because it holds only the strongest pixels, which are mostly mine.

## 5. What each option supports (for the choice, not thesis text)

- **Holds either way:** the threshold (0.05); every centred decrease patch; the increase flags sitting in the mine area well above chance (precision 0.53 or 0.73 against 0.080, with CIs above base rate at every block size); and the core of the 178 ha mine patch (59 ha survives raw).
- **Depends on centring:** the increase area (327 vs 81 ha), the size of the mine patch (178 vs 59 ha), the mine recall and F1 (0.46 / 0.49 vs 0.16 / 0.26), and whether the box shows net loss of bare soil (2,356 ha of decrease).
- **Argues against the uncentred map as a change map:** it flags half of the land that COS maps as unchanged, and 64 % of pasture. The −0.054 shift is box-wide and appears in Landsat too (T21). It is present in every year after 2018 (T25). That makes it look like an inter-annual condition of the 2018 reference date, not land change. Its cause is not tested [UNV].
- **Argues against the centred map as given:** centring assumes most of the box is unchanged, and the published config only says it was added "because the first run showed a scene-wide BSI decrease over unchanged pasture". That is a post-hoc choice, and the thesis doesn't mention it (T17).
- **Strongest result for the paper under honest statistics:** the mine-concentration result (precision vs base rate, block-bootstrap CIs) is the one claim that survives both choices. Areas should be reported with centring stated, plus the uncentred row as a sensitivity. Report the mine F1 as dependent on centring. No new p-value was computed. The pixel counts are spatially autocorrelated, so a pixel-level test would be invalid (the project stance: block bootstrap and spatial nulls only).

## Files

- `T43_data/T43_comparison.csv`: every metric above, side by side (section, metric, centred, uncentred, note).
- `T43_data/T43_threshold_curve.csv`: per threshold 0.01-0.20, both runs: increase and decrease ha, decrease share, mine P/R/F1, control flagged share.
- `T43_data/T43_centred_patches_raw.csv`: each of the 100 published patches: centred and raw median Δ, share above/below ±t raw, share kept in uncentred patches, share in COS mining.
- `T43_data/T43_cos_level1_composition.csv`: decrease and increase shares by COS 2025 level 1.
- `T43_data/T43_summary.json`: all of the above, plus reproduction checks, run ids and the environment.
- `T43_data/neves_corvo_mine/` and `T43_data/neves_corvo_mine_uncentred/`: the full public CLI outputs of both runs (results, manifest, robustness, reference_cos, patches, figures, independent check).
- `T43_data/neves_corvo_mine_uncentred.json`: the scratch config.
- `T43_data/logs/`: run, COS, robustness and independent-check logs for both cases.
- `T43_scripts/run_t43.sh` (clone, apply, run, compare) and `T43_scripts/t43_compare.py`.

## Deviations

- The scratch config needed its own `case_id` so the outputs go to a separate folder. The `title` also carries a "[T43 scratch]" tag. Neither field enters the computation.
- The uncentred run is not a proposed repo change. No patch is offered, because the choice between the two runs is for the thesis.
