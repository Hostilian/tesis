# T36_result: transparent alternatives for the young orchards the 0.30 threshold misses (Alqueva)

- **Status:** done. Every rule was fixed in `T36_rule.md` (sha256 `ef14af76…58473`) before any feature was read. All parameters were tuned on one half of the box, and all scores come from the other half.
- **Commit:** `8280ef033b0c95391578a110bb89f0f680596de6` (Hostilian/tesis, clean clone). Nothing in the repo was edited, and no manifest or results file was touched. Repo functions used: `fetch_items`, `item_metadata`, `reference_grid`, `load_observation`, `keep_patches_ge`.
- **Environment:** Python 3.13.18, numpy 2.5.5, scipy 1.18.1, rasterio 1.5.2 (GDAL 3.12.2), scikit-learn 1.10.0, shapely 2.2.0, pyproj 3.8.0 (venv, unpinned). Run on 20 Dec 2026 (UTC).
- **Commands** (from a work dir with `out/`):
  ```
  python -I T36_scripts/t36_fetch.py <repo> sentinel-handover/T20_data/T20_run.json out     # 18.8 s
  python -I -W ignore T36_scripts/t36_score.py <repo> sentinel-handover out                    # 15.0 s
  ```
  The NDVI stack (`T36_stack.npz`, 43 MB) was not copied. The first command rebuilds it.
- **Data:** public Sentinel-2 L2A only (Earth Search v1 items, COGs on sentinel-cogs). The 11 scenes are the published pair 2018-08-18 / 2025-08-21, the repo's seasonal scene 2025-05-23, and the eight T20 annual rule scenes 2018-2025. Item ids, baselines, offsets and hrefs are in `T36_data/T36_fetch.json`. Labels come from the repo's clipped COS 2018 v4 / 2025 v1 and the T34 OSM snapshot (ODbL, © OpenStreetMap contributors). The rasterised labels match `T34_masks.npz` with 0 differing pixels.
- **Privacy:** no farm boundaries, parcels, cadastre or private data. OSM fields appear only as OSM ids and in aggregate.

Labels: **[obs]** = observation-derived result, computed from public imagery and scored against public maps. **[unverified]** = interpretation, not checked.

## 1. Design (summary of T36_rule.md)

- **Domain D:** pixels jointly valid on the published pair, excluding COS 2018 permanent crop and COS 2018 water. This is the same domain as `reference_cos.json` and T34 (627,495 px).
- **Split:** a 2 km checkerboard. Half A (326,130 px of D) is used for tuning and half B (301,365 px) for scoring. The swap (tune on B, score on A) is reported as a sensitivity check.
- **Targets:** COS 2025 permanent crop, used for tuning and scoring. OSM orchard/vineyard is used for scoring only. On B∩D the target shares are 40.3% (COS) and 34.7% (OSM).
- **Every rule:** flags exclude SCL water on either published date, then 8-connected patches of at least 1 ha are kept. **Check:** R0 reproduces the published increase mask (`ndvi_mask.npz` `inc`) exactly: 226,019 px, 0 pixels differ after the patch filter.
- **Uncertainty:** a 1 km block bootstrap over the blocks of the scoring half (58 blocks in B), 1,000 replicates, seed 36.
- **Decision rule, fixed in advance:** a rule "helps" only if (i) it beats R2, the plain single-pair threshold tuned on A, against both COS and OSM, with the 95% interval of the F1 difference above 0, and (ii) it detects more new fields without more than doubling the farmland false-flag share.

| id | Rule | Parameter (tuned on A) |
|---|---|---|
| R0 | d_pub > 0.30 (published) | fixed |
| R1a / R1b | d_pub > 0.28 / > 0.2776 (T31) | fixed |
| R2 | d_pub > t | **t = 0.12** |
| R3a | sustained annual gain: min(g2024, g2025) > 0.30 | fixed |
| R3b | min(g2024, g2025) > t | t = 0.08 |
| R3c | min(g2023, g2024, g2025) > t | t = 0.02 (lowest grid value) |
| R4a | within-year stability: d_pub > 0.30 and abs(Aug 2025 − May 2025) ≤ 0.15 | fixed |
| R4b | d_pub > t and the same stability test | t = 0.08 |
| R5 | texture gate: d_pub > t and 3×3 NDVI std (2025) ≥ τ | t = 0.12, τ = 10th percentile |
| R6 | row-structure gate: d_pub > t and B08 structure-tensor coherence ≥ τ | t = 0.12, τ = 0th percentile (no gate) |
| R7 | logistic regression on 6 features, flag if p > p* | p* = 0.45 |

d_pub = NDVI change between the published scenes. g(y) = NDVI(y) − NDVI(2018) on the T20 annual scenes.

## 2. Pixel scores on the held-out half B [obs]

| Rule | COS P / R / F1 | F1 95% CI | ΔF1 vs R2, 95% CI | OSM P / R / F1 | ΔF1 vs R2, 95% CI | Flagged, whole box (ha) |
|---|---|---|---|---|---|---|
| R0 | 0.750 / 0.442 / **0.556** | 0.429–0.662 | −0.253 to −0.095 | 0.702 / 0.480 / **0.570** | −0.226 to −0.049 | 2,260.19 |
| R1a | 0.752 / 0.488 / 0.592 | 0.465–0.693 | −0.208 to −0.071 | 0.704 / 0.530 / 0.605 | −0.179 to −0.029 | 2,458.90 |
| R1b | 0.752 / 0.493 / 0.596 | 0.470–0.696 | −0.204 to −0.069 | 0.704 / 0.536 / 0.608 | −0.175 to −0.025 | 2,485.55 |
| **R2** | 0.732 / 0.724 / **0.728** | 0.611–0.813 | (reference) | 0.657 / 0.754 / **0.702** | (reference) | 3,879.72 |
| R3a | 0.768 / 0.342 / 0.473 | 0.327–0.597 | −0.371 to −0.137 | 0.738 / 0.381 / 0.502 | −0.322 to −0.085 | 1,810.91 |
| R3b | 0.802 / 0.696 / 0.745 | 0.643–0.823 | −0.020 to +0.064 | 0.717 / 0.723 / 0.720 | −0.021 to +0.067 | 3,856.31 |
| R3c | 0.804 / 0.658 / 0.724 | 0.601–0.816 | −0.084 to +0.073 | 0.719 / 0.683 / 0.700 | −0.077 to +0.075 | 4,347.27 |
| R4a | 1.000 / 0.273 / 0.429 | 0.336–0.515 | −0.400 to −0.177 | 0.910 / 0.289 / 0.439 | −0.378 to −0.128 | 1,589.51 |
| R4b | 0.960 / 0.549 / 0.699 | 0.609–0.767 | −0.136 to +0.087 | 0.826 / 0.549 / 0.659 | −0.153 to +0.079 | 3,154.77 |
| R5 | 0.772 / 0.711 / 0.740 | 0.632–0.819 | −0.006 to +0.040 | 0.691 / 0.740 / 0.715 | −0.006 to +0.041 | 3,733.26 |
| R6 | same as R2 (gate inactive) | | 0 | | 0 | 3,879.67 |
| R7 | 0.855 / 0.780 / **0.816** | 0.731–0.873 | **+0.041 to +0.144** | 0.746 / 0.791 / **0.768** | **+0.015 to +0.123** | 4,091.07 |

R0 on half B gives 0.556 against COS, close to the published whole-box 0.570 and T34's 0.573. The difference is due to which half is scored.

## 3. Field level and negative controls on half B [obs]

"New" OSM orchard/vineyard fields are those of at least 1 ha, under 50% COS 2018 permanent crop, with at least half their pixels in B (79 fields). "Pre-2018 v1" are T34's 51 OSM orchards that were mapped before 18 Aug 2018 and never edited since. Their pixels lie outside D, so they are a pure negative control. "C rows" are the T34 orthophoto stratum C fields that the 2023 image shows with visible rows; 7 of them lie in B.

| Rule | New fields detected (≥ 50%) / partly / missed (< 10%) | Share of new-field area flagged | Farmland false-flag share (B∩D) | Pre-2018 v1: share flagged / fields ≥ 50% | Vineyards in B (19): share flagged | T34 C rows: ≥ 50% / ≥ 10% |
|---|---|---|---|---|---|---|
| R0 | 47 / 8 / 24 | 48.6% | 17.2% | 0.0% / 0 | 1.4% | 0 / 0 |
| R1b | 51 / 12 / 16 | 54.7% | 18.8% | 0.0% / 0 | 6.4% | 1 / 2 |
| R2 | 69 / 4 / 6 | 79.6% | 28.5% | 9.3% / 7 | 53.0% | 4 / 6 |
| R3b | 65 / 7 / 7 | 76.6% | 19.2% | 10.6% / 6 | 56.7% | 5 / 6 |
| R4b | 54 / 16 / 9 | 58.9% | 4.5% | 12.4% / 7 | 24.7% | 5 / 5 |
| R5 | 69 / 4 / 6 | 77.9% | 22.8% | 8.9% / 6 | 51.0% | 4 / 6 |
| R7 | 72 / 3 / 4 | 82.5% | 12.2% | 15.9% / 6 | 41.9% | 6 / 7 |

All rows are in `T36_data/T36_rules_scored.csv`.

## 4. Swap sensitivity: tune on B, score on A [obs]

| Rule | Tuned parameter | COS F1 | OSM F1 | ΔF1 vs R2, COS | ΔF1 vs R2, OSM | Farmland false-flag share |
|---|---|---|---|---|---|---|
| R0 | 0.30 | 0.588 | 0.606 | −0.266 to −0.108 | −0.217 to −0.053 | 7.2% |
| R2 | 0.10 | 0.768 | 0.735 | (reference) | (reference) | 12.0% |
| R3b | 0.05 | 0.746 | 0.723 | −0.047 to −0.001 | −0.039 to +0.010 | 13.7% |
| R4b | 0.03 | 0.726 | 0.664 | −0.116 to +0.027 | −0.149 to −0.002 | 17.8% |
| R5 | 0.10, 10th pct | 0.769 | 0.736 | −0.006 to +0.012 | −0.007 to +0.012 | 10.3% |
| R7 | p* 0.50 | 0.796 | 0.724 | −0.044 to +0.093 | −0.087 to +0.057 | 18.6% |

The R7 logistic coefficients (standardised; order: d_pub, min(g2024, g2025), abs amp, tex25, tex25 − tex18, coh25) change between halves:
- trained on A: +2.63, −0.43, −1.43, +0.33, +0.11, −0.05
- trained on B: +1.09, +0.64, −2.40, −0.02, +0.23, −0.09

Only two features carry weight with a stable sign in both halves: d_pub (positive) and seasonal amplitude (negative).

## 5. What this shows [obs unless marked]

1. **Most of the misses come from the threshold level, not from the method.** A plain single-pair threshold tuned on the other half (R2, t = 0.12, or 0.10 in the swap) raises F1 from 0.556 to 0.728 against COS and from 0.570 to 0.702 against OSM. Detected new fields rise from 47 to 69 of 79. This agrees with T05, where COS F1 peaked near 0.11. The cost: farmland false flags rise from 17% to 28%, half of the vineyard area gets flagged (from 1%), and 7 of the 51 pre-2018 orchards cross 50% (from 0). A lower threshold catches young orchards, but it also starts to catch canopy growth in orchards that already existed and seasonal differences in vines.
2. **The T31 finer threshold (0.28 / 0.2776) helps only a little:** +0.04 F1 and 4 more fields detected. It cannot reach the young orchards, because their gain is mostly 0.1–0.25.
3. **The sustained annual gain (T20 series) works as a precision filter, not as a recall tool.** At 0.30 (R3a) it is worse than R0, because requiring two years removes the orchards that crossed only in 2025. Tuned (R3b, t = 0.08), it matches R2 at higher precision (0.80 against 0.73) and lowers farmland false flags (19% against 28%). The F1 gain over R2 is not significant in either direction (95% CI −0.02 to +0.06; the swap gives −0.05 to 0.00).
4. **The within-year stability test is the strongest single filter against annual crops.** R4b's precision is 0.96 against COS and its farmland false-flag share is 4.5%. It costs recall: summer amplitude above 0.15 removes many young orchards too. A plausible reason is spring weeds or cover crops between young rows, which lift the May NDVI [unverified].
5. **Row texture and structure at 10 m add almost nothing.**
   - The coherence gate (R6) was tuned to "no gate" in both halves.
   - The 3×3 texture gate (R5) gives +0.01 F1, with an interval that includes 0 in both directions.
   - This is expected from the sampling: olive hedgerows are planted about 3.5–7 m apart, and 10 m pixels cannot resolve a period below 20 m [unverified for this box: row spacing was not measured]. T34's visual check saw the rows only at 30 cm.
6. **The combined logistic rule (R7) meets the pre-registered decision rule in the main direction**:
   - ΔF1 against R2 is +0.04 to +0.14 (COS) and +0.02 to +0.12 (OSM).
   - It detects 72 of 79 new fields and 6 of the 7 T34 "missed with rows" fields.
   - Its farmland false-flag share is 12%.
   
   **The gain does not hold in the swap**, where the intervals include 0 (OSM point estimate −0.011), the coefficients change, and the farmland false flags reach 19%. It also flags the most pre-2018 orchard area (15.9%). R7 is therefore reported as "**no robust gain**", not as a better method. Its stable content is "change minus seasonal amplitude", which R2 and R4b already show separately.
7. **None of the transparent alternatives beats a simply tuned threshold in both directions.** The best transparent trade-offs are:
   - R2 for recall;
   - R3b for the same F1 with fewer false flags on farmland;
   - R4b when precision matters most.

## 6. Caveats

- **The tuning target is COS 2025.** Rules tuned on COS inherit COS's view of permanent crop, so OSM is the more independent score. The two maps agree at F1 0.90 (T34), so neither one is fully independent.
- **Vineyards and existing orchards.** OSM fields that are vineyards or pre-2018 orchards have no planting date. A flag on them can be real canopy growth, not an error. They are reported as controls, not counted as false positives in the pixel scores (in D, OSM vineyards count as positives).
- **Annual-series baseline.** The annual series uses the T20 2018 rule scene (13 Aug, baseline 02.08), while d_pub uses the published 18 Aug scene. The two baselines differ (T20 notes 11 "never" patches caused by the 13 Aug scene).
- **The split.** The checkerboard keeps the halves alike in land cover, but neighbouring blocks are not independent. The bootstrap uses 1 km blocks inside one half.
- **Tuning grids.** R3c ran into the lower end of its grid (0.02), so its optimum may lie lower. R5 and R6 tuned 140 parameter pairs each on one half, so some overfit is possible. The swap is the check on that.
- **Single scenes.** One August scene per year and one May scene. Harvest or irrigation timing on those dates can move a pixel.
- **Field checks.** The T34 stratum C labels are an AI analyst's reading of a 2023 image, not a field survey, and only 7 such fields fall in B.

## 7. Files

- `T36_rule.md`: the pre-registered design.
- `T36_data/T36_scores.json`: every score, parameter, field count, bootstrap interval, logistic coefficient and the R0 check.
- `T36_data/T36_rules_scored.csv`: one row per rule and split.
- `T36_data/T36_masks.npz`: domain D, half A, and each rule's flag mask (tuned on A) on the 1014 × 1012 grid.
- `T36_data/T36_fetch.json`: the 11 scene ids, baselines, offsets, hrefs and valid shares.
- `T36_data/score_stdout.txt`: the run log.
- `T36_scripts/t36_fetch.py`, `T36_scripts/t36_score.py`.

## Deviations and failures

- The first scoring run crashed on a tuple-order bug in my `tune` helper (a TypeError before any score was written). I fixed it and reran it. This did not affect the rules.
- **Two additions not listed in the rule** (no rule or parameter changed):
  - the R0 check now compares after the patch filter as well (before the filter, 8,703 px differ, because the published mask is post-filter);
  - the swap run got the same block bootstrap as the main run.
- No thesis prose was written.
