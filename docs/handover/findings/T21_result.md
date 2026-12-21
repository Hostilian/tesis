# T21: why Landsat BSI change at Neves-Corvo points the other way (19 Dec 2026)

**Status:** done. **Answer: median centring.** Sentinel-2 and Landsat see the same scene-wide BSI drop
(raw median delta −0.0540 for Sentinel-2, −0.0547 for Landsat). The Sentinel-2 case-study run subtracts that
median before thresholding (`center_delta: "median"` in the case config). `landsat_check.py` does not. That one
step explains the whole direction gap. Once both are treated the same way, the two sensors agree on direction
(centred: S2 more increase than decrease, Landsat more increase than decrease; uncentred: both mostly decrease).
Band, scale and mask differences change the numbers by a few percent at most. Real differences between the
sensors exist but are small and local.

All numbers below are **observation_derived_result** unless stated otherwise. Threshold is ±0.05 everywhere
(the Sentinel-2 control_p99 value, which `landsat_check` also borrows).

## Run record

| Item | Value |
|---|---|
| Repository | https://github.com/Hostilian/tesis, commit `8280ef033b0c95391578a110bb89f0f680596de6` (clean clone, nothing edited) |
| Python | 3.13.18, Linux x86_64; numpy 2.2.2, scipy 1.15.3, rasterio 1.5.0 (GDAL 3.12.1), pystac-client 0.8.6, pystac 1.16.1, pyproj 3.8.0, shapely 2.2.0 |
| Data | S2 via Earth Search STAC + `sentinel-cogs` COGs (repo loader `cs.load_observation`). Landsat via Planetary Computer STAC `landsat-c2-l2`, anonymous SAS token, blob host `landsateuwest.blob.core.windows.net` (added to the environment on 19 Dec; it was blocked before) |
| Step 0 | `landsat_check.run_check(...)` exactly as `run_extra_checks.py` calls it → `T21_data/landsat_rerun.json` |
| Step 1 | `python -I T21_data/scripts/fetch.py <repo> <out>` (20 s) |
| Step 2 | `python -I T21_data/scripts/analyse.py <repo> <out>` (4 s) → `T21_data/T21_results.json` (every number in this file) |
| Scenes | S2 `S2A_29SNB_20180818_1_L2A` (baseline 05.00) → `S2C_29SNB_20250821_0_L2A` (05.11). Landsat `LC08_L2SP_203034_20180814_02_T1` → `LC08_L2SP_203034_20250817_02_T1`. Both pairs are 4 days apart at each end |

## Reproduction

| Quantity | Published | Re-run 19 Dec | Match |
|---|---|---|---|
| Landsat `summary` (all 12 fields in `extra_checks.json`) | joint valid 51,912; mean −0.050377; median −0.054737; inc 1,604; dec 28,995 | same | **exact** (dict equality) |
| Landsat scenes | as above | same | yes |
| S2 raw median delta | −0.054017648 (`results.json` `delta_centering`) | −0.054017648 | exact |
| S2 centred inc / dec pixels | 51,844 / 49,755 | 51,844 / 49,755 | exact |
| S2 inc / dec area, patches ≥ 1 ha | 326.99 / 284.22 ha | 326.99 / 284.22 ha | exact |

## Test 1: median centring (the cause)

Same data, only the centring switched.

| Run | Median delta | Increase | Decrease | Direction |
|---|---|---|---|---|
| Landsat, uncentred (published) | −0.0547 | 1,604 px (144 ha) | 28,995 px (2,610 ha) | decrease |
| **Landsat, median-centred** | 0 | **4,983 px (448 ha)** | **2,559 px (230 ha)** | **increase** |
| **S2, uncentred** | −0.0540 | **11,606 px (116 ha); 81 ha in ≥1 ha patches** | **254,612 px (2,546 ha); 2,356 ha in patches** | **decrease** |
| S2, median-centred (published) | 0 | 51,844 px; 327 ha in patches | 49,755 px; 284 ha in patches | increase (slightly) |

Raw medians differ by only 0.0007 (Landsat − S2). Uncentred, the two sensors give almost the same decrease
area (2,610 ha Landsat vs 2,546 ha S2, both unfiltered). Centred, both lean to increase. So the "opposite
direction" is a comparison of a centred S2 result with an uncentred Landsat result.

The S2 control pair (2025-08-01 → 2025-08-21) has a raw median of only −0.006, so the −0.054 shift builds up
between the 2018 and 2025 dates. It is not a 20-day artefact.

## Test 2: bands, scale and resolution (minor)

- **Scale/offset.** Both S2 scenes are processing baseline 05.xx with `earthsearch:boa_offset_applied = true`, so the
  repo applies offset 0 to both. There is no 02.xx / 04.00 offset mismatch for these two items (the 02.12 note in
  T17 refers to the 2018 interop scene, not this pair). Landsat uses the USGS C2 L2 scale (DN × 0.0000275 − 0.2).
  Band medians on the common 30 m grid agree within 0.008–0.021 reflectance (table in `T21_results.json`,
  `band_medians_common_grid`). No sign of a scale error.
- **NIR band.** S2 BSI with B8A (865 nm, closest to OLI band 5) instead of B08: raw median −0.0493 (vs −0.0540).
  Uncentred still decrease (10,799 inc / 230,746 dec px). The band choice moves the shift by 0.005, not its sign.
- **Absolute level.** Landsat BSI is about 0.04 lower than S2 on both dates (2018: 0.234 vs 0.274; 2025: 0.177 vs
  0.216, medians). The offset cancels in the delta. Per-date fits are not identical (slope 0.78 in 2018, 0.54 in
  2025), so the sensors are not fully interchangeable pixel by pixel.
- **Resolution.** S2 delta averaged to the Landsat 30 m grid: median −0.0538, uncentred 1,054 inc / 28,134 dec cells;
  Landsat on the same cells 1,499 / 28,896. Centred: S2 4,313 / 4,042, Landsat 4,812 / 2,493. Delta regression
  Landsat on S2 (30 m): slope 0.86, intercept −0.006, r 0.78, n 51,512.

## Test 3: joint-valid masking and water (no effect on direction)

- Landsat QA clear fraction is 1.000; S2 joint-valid fraction is 0.996. Masks barely differ.
- Landsat restricted to 30 m cells that are 100 % S2 joint-valid (51,512 cells): median −0.0549, 1,499 inc / 28,896 dec.
- Also excluding any cell with S2 SCL water on either date (49,550 cells): Landsat median −0.0557 (707 / 28,428);
  S2 at 30 m median −0.0547 (382 / 27,749). Excluding Landsat QA water bit instead: −0.0548 (1,356 / 28,731).
- With water removed and both centred: Landsat 3,712 inc / 2,066 dec; S2 3,246 / 3,660. Water explains part of the
  increase surplus in both sensors (water is not excluded in the Neves case config), but it does not cause the gap.

## Test 4: real differences (small, local)

Both sensors centred, common 30 m grid (51,512 cells):

- Raw delta correlation: Pearson r 0.78, Spearman ρ 0.84. Median per-cell difference (Landsat − S2) +0.0009.
- Sign agreement of centred deltas: 83 %.
- Flags at ±0.05: of S2 increase cells, 66 % are Landsat increase and 0.7 % Landsat decrease. Of S2 decrease cells,
  47 % are Landsat decrease and 0.3 % Landsat increase. Opposite flags are almost absent (43 of 51,512 cells);
  disagreement is "flag vs no flag", mostly near the threshold.

By COS class (rasterised from the repo's clipped COS GeoJSONs onto the Landsat grid):

| Class | Cells | Raw median L / S2 | Centred inc share L / S2 | Centred dec share L / S2 |
|---|---|---|---|---|
| COS2025 mining 1.6.x | 4,023 | −0.003 / −0.003 | 0.52 / 0.51 | 0.09 / 0.08 |
| New mining (1.6.x in 2025, not 2018) | 227 | −0.058 / −0.112 | 0.15 / 0.06 | 0.21 / 0.52 |
| COS2025 water (5.x) | 4,523 | −0.045 / −0.043 | 0.13 / 0.10 | 0.00 / 0.02 |
| Open land (not 1.x, not 5.x) | 42,388 | −0.059 / −0.058 | 0.05 / 0.04 | 0.05 / 0.09 |

The mine area itself agrees closely. The scene-wide −0.055 sits on open land (pasture/annual crop), which is why
centring flips the sign there. The one real disagreement is the small new-mining class (227 cells, about 20 ha):
S2 shows a stronger BSI decrease (52 % flagged decrease) than Landsat (21 %). With so few 30 m cells, edge
mixing at 30 m is a likely factor; this was not tested further.

## What this does not settle

- **Why** the whole scene dropped by 0.055 between 2018 and 2025 is not tested here. Both sensors show red and NIR
  reflectance higher in 2025 (S2 NIR 0.215 → 0.274, Landsat 0.231 → 0.295, medians). That points to a real surface
  or atmosphere/illumination difference, not to S2 processing. A drier/brighter vs. greener summer cannot be
  told apart from two dates; this is an **interpretation, unverified**.
- Whether median centring is right is a method choice, not a fact. It assumes most of the box is unchanged. The
  open-land numbers support that, but it also means the S2 "increase" result is relative to the scene median,
  not an absolute BSI rise. The mine area has raw delta about 0 in both sensors; it is flagged as increase only
  after centring.
- `landsat_check` borrows the S2 10 m threshold (0.05) and applies no minimum patch, so its areas are not
  comparable one-to-one with the S2 patch areas, even after centring.

## Files

- `T21_data/T21_results.json`: all test outputs.
- `T21_data/landsat_rerun.json`: unchanged `landsat_check.run_check` output (equals the published block).
- `T21_data/fetch_info.json`: scene ids, baselines, offsets, grids.
- `T21_data/scripts/fetch.py`, `T21_data/scripts/analyse.py`: reproduce everything (no repo edits).

A one-line code fix, if wanted later: pass the case's `center_delta` into `landsat_check.change_summary` and subtract
the Landsat median before counting, and store both raw and centred counts. Not made here.
