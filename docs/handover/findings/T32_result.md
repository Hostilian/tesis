# T32 result: Neves-Corvo BSI method on a second Iberian Pyrite Belt mine (Aljustrel)

**Status:** done. The method ran unchanged and the independent check gives **ALL MATCH**. It does **not** pick out the
Aljustrel mine the way it picked out Neves-Corvo: 7.4 % of COS 2025 mining area is flagged as a BSI increase,
against 46.1 % at Neves-Corvo.

Labels: **[obs]** observation-derived result (public Sentinel-2 L2A), **[cos]** computed from the public DGT COS map,
**[pub]** published figure already in the repository.

## Run record

| Item | Value |
|---|---|
| Repository / commit | https://github.com/Hostilian/tesis, `8280ef033b0c95391578a110bb89f0f680596de6` (fresh clone, nothing else edited) |
| Rule file | `T32_bbox_rule.md`, sha256 `ab21a323ea3a23191e023a86bc65806ff15122a8b44fae96b1712e8cb452fcf1`, saved 23:33:36 UTC |
| First data access | 23:33:4x UTC (STAC footprint check), pipeline run 23:33:52 UTC, COS fetch 23:34:19 UTC |
| Config | `T32_data/aljustrel_mine.json`, sha256 `f89a2e5158d3534fa6a1a7baf7b56c9da9cccddce28e01dd07b231200d73c497` |
| Commands | `python pipeline/run_case_study.py run pipeline/case_studies/aljustrel_mine.json`; `python pipeline/verify_independent.py ...`; `python pipeline/run_case_study.py evaluate-cos ...` |
| Run id | `aljustrel_mine-20261219T233352Z` (13.5 s; independent check 9.4 s; evaluate-cos 11 s) |
| Python | 3.13 venv, `pipeline/requirements.txt` |
| Network | Earth Search STAC and DGT OGC API both reachable live; COS was fetched live (265 / 278 polygons for 2018 / 2025) |

## Box and scenes (as the rule says)

- Mine point: English Wikipedia "Aljustrel mine" infobox, 37°52′3″N 8°9′38″W = 37.8675 N, −8.16056 E [pub].
  Source: https://en.wikipedia.org/wiki/Aljustrel_mine (deposits listed there: Estação, Feitais, Algares, Moinho, São João, Gavião).
- Box (Neves size 0.085° × 0.055°, centred on the point): **−8.203, 37.840, −8.118, 37.895**. Grid 756 × 618 px at 10 m (46.7 km²).
- Footprint test: the box lies fully inside all three 29SNB items (29SNC covers only 72.7 % of it), so step 6 keeps the
  **same items as Neves-Corvo**: before `S2A_29SNB_20180818_1_L2A`, after `S2C_29SNB_20250821_0_L2A`,
  control `S2C_29SNB_20250801_0_L2A` / `S2C_29SNB_20250821_0_L2A`.
- Every setting copied from `neves_corvo_mine.json` (BSI, control_p99, grid 0.03–0.20, min patch 1 ha, joint-valid ≥ 0.8,
  SCL 4/5/6, median centring, water not excluded). Only case_id, title, description, rationale and bbox differ.
- No deviation from the rule. Box, dates and threshold were not changed after the run.

## Main result [obs]

| Quantity | Aljustrel | Neves-Corvo [pub, reproduced] |
|---|---|---|
| Joint-valid pixels (main) | 461,740 (98.8 %) | 469,408 (99.6 %) |
| p99 of abs(control delta) | 0.0702 | 0.0492 |
| Threshold (control_p99, next grid value) | **0.075** | 0.05 |
| Raw scene-wide median delta (removed by centring) | −0.0470 | −0.0540 |
| Increase area (patches ≥ 1 ha) | **130.00 ha** (30 patches) | 326.99 ha |
| Decrease area | **220.17 ha** (32 patches) | 284.22 ha |
| Control flagged share at threshold | 0.88 % | 0.97 % |

Independent check (`verify_independent.py`): all six quantities match, **ALL MATCH** (`T32_data/independent_check.json`).

## COS comparison, pipeline evaluate-cos (patch flags at the run's own threshold) [cos]

| COS category | Aljustrel area (ha) | flagged increase | flagged decrease | not flagged | Neves [pub] increase / decrease / not |
|---|---|---|---|---|---|
| mining 2025 (1.6.x) | 368.19 | **0.074** | 0.034 | 0.892 | 0.461 / 0.067 / 0.472 |
| new mining (not 1.6.x in 2018) | 33.93 | 0.020 | 0.036 | 0.944 | 0.046 / 0.412 / 0.542 |
| stable non-permanent (excl. water) | 4,362.04 | 0.029 | 0.028 | 0.943 | 0.069 / 0.062 / 0.869 |
| water 2025 | 20.31 | 0.083 | 0.000 | 0.917 | 0.116 / 0.000 / 0.884 |
| stable permanent crop | 150.90 | 0.002 | 0.464 | 0.535 | 0.036 / 0.000 / 0.964 |
| new permanent crop | 81.25 | 0.015 | 0.351 | 0.634 | (none in box) |

Share of all increase flags that fall in COS mining 2025: **21.0 %** at Aljustrel against 52.9 % at Neves.
Most Aljustrel increase flags (97.6 %) sit in stable non-mining land. COS mining 2025 here is the 1.6.1.1 class only, in
7 polygons. The two large ones are 155 ha (centroid −8.159, 37.866) and 213 ha (−8.181, 37.871; 172 ha inside the box).

## Secondary checks (written after the run, not pre-registered) [obs][cos]

Script `T32_scripts/t32_mining.py` rasterises COS mining on the run grid and reads the delta raster pixel by pixel
(no 1 ha patch filter). I ran the same script on a fresh Neves-Corvo run (same commit, same 0.05 / 326.99 / 284.22 ha),
so the two columns use identical code. Files: `T32_data/T32_mining_checks.json`, `T32_data/T32_neves_same_checks.json`.

| Inside COS mining 2025, pixel level | Aljustrel | Neves-Corvo |
|---|---|---|
| Median centred delta | +0.028 | +0.051 |
| Median raw delta | −0.019 | −0.003 |
| Share > +0.05 (centred) | 0.306 | 0.507 |
| Share > +0.075 (centred) | 0.158 | 0.343 |
| Share > +0.05 (raw, uncentred) | 0.092 | 0.209 |
| Share < −0.05 (raw, uncentred) | 0.284 | 0.244 |

What these show:
- The gap is not only the threshold. At the Neves threshold 0.05, 30.6 % of Aljustrel mining pixels exceed it, against
  50.7 % at Neves. Even at the same threshold, the mine stands out less.
- As at Neves (T21), the mining "increase" exists only after median centring. Raw, the Aljustrel mining area also loses BSI
  (median −0.019). It just loses less than the rest of the box (−0.049 outside mining).
- The 2.7 ha mapped as mining in 2018 only (out of mining by 2025) has a strong BSI increase (centred median +0.21).
- The 34 ha of new mining by 2025 shows no clear direction (centred median −0.002). At Neves it was a decrease (−0.044).

## Things to know before citing this

- `fig_reference_cos.png` panel (a) shows permanent crops (the Alqueva template), not mining. The mining numbers come from
  `reference_cos.json` only. In panel (b) a circular increase patch about 4.8 km east and 1.8 km north of the SW corner looks like
  a centre-pivot field, outside COS mining. That is my visual reading, unverified.
- The secondary pixel-level shares are larger than the evaluate-cos patch shares (0.158 against 0.074 at 0.075),
  because evaluate-cos counts only pixels in patches ≥ 1 ha. The two are not the same measure.
- One mine, one pair of dates. This is a transfer check, not an accuracy estimate. I did not run robustness (block bootstrap)
  or the threshold-rule variants (T15/T26) for this box.
- Run on the published commit, without the T24 patch series. T24 does not change Neves results, and its water-exclusion change
  is off for BSI cases (`exclude_water_from_change` false), so I expect the same numbers with T24, but did not check.

## Files

- `T32_bbox_rule.md`: rule written before any data access
- `T32_data/`: config, `results.json`, `manifest.json`, `independent_check.json`, `reference_cos.json`, `sensitivity.csv`,
  `patches.geojson`, `delta_bsi.tif` and `change_classes.tif` (local run rasters), `fig_overview.png`, `fig_reference_cos.png`, `fig_sensitivity.png`, `T32_mining_checks.json`,
  `T32_neves_same_checks.json`
- `T32_scripts/t32_mining.py`: secondary check (`python -I t32_mining.py <repo> <run_dir> <out_json> [case_id]`)
