# T41: how much the Alqueva headline numbers depend on the exact 2018 and 2025 scenes

Repo: Hostilian/tesis 8280ef0 + the T24 series (tree 20fde07, local commit 4fe58b2, code clean). Run 20 Dec 2026, about 15:10 UTC, with Earth Search and DGT COS live. Python 3.12.5, hash-locked env (`linux/requirements-linux.hashes.txt`).
Files: `T41_scene_rule.md` (rule, written before any pixels were read), `T41_data/` (`T41_pairs.csv` has one row per pair, plus `T41_summary.json`, `T41_candidates.json` and `T41_run.json`), `T41_pairs_increase.png`, and `T41_scripts/` (`t41.py`, `summarise.py`).
All numbers are observation-derived results. Nothing was pushed, and I wrote no thesis text.

## Short answer

- I ran **98 scene pairs**: 7 cloud-free 2018 dates × 14 cloud-free 2025 dates between July and September. The main set is **84 pairs**: 6 × 14, all at processing baseline 05.xx, which the published rule requires. I used the same pipeline code as the published run. The published pair reproduces exactly: 0.30, 2,260.19 ha, 372.39 ha, F1 0.570.
- **The 2018 date hardly matters.** For a given 2025 date, swapping the 2018 scene moves the increase by about ±150 ha.
- **With the threshold held at 0.30** (published control pair), the imagery alone gives an increase of **1,722 to 2,753 ha** (median 2,333), a decrease of **223 to 568 ha** (median 398) and COS pixel F1 **0.49 to 0.66** (median 0.59). The published 2,260 ha sits at about the 38th percentile. Its F1 of 0.570 sits at about the 26th percentile, so it is slightly conservative and not a favourable pick.
- **With the control-pair rule held fixed** (each 2025 date gets its own control pair ending on it), the snapped threshold ranges from **0.25 to 0.40**, or 0.60–0.70 when the control pair crosses June. That threshold step drives almost all of the spread. The increase runs from **5 to 3,055 ha** (median 1,792) and F1 from **0.003 to 0.667** (median 0.468). Leaving out the two June-control dates, the increase is 536 to 3,055 ha and F1 0.21 to 0.67. Across the 84 pairs, the Spearman correlation between control p99 and increase area is −0.82.
- **Where 21 Aug 2025 sits:** its control p99 of 0.278 is among the lowest (18th percentile). That is why it snaps to 0.30 and not 0.40. Of the 14 possible 2025 dates, 6 give 0.30, 6 give 0.40 and 1 gives 0.25. Under the rule, the published increase is at the 70th percentile and its F1 at the 63rd. That is above the median, but every pair at threshold 0.30 looks like it (median 2,326 ha, F1 0.58).
- **Strongest statement for the paper:** at a fixed threshold, the Alqueva increase is stable to about ±20 % across 84 summer scene pairs, and F1 stays at 0.49–0.66. The weak link is the one-pair `control_p99` threshold, not the imagery. This supports T05, T15, T30 and T31: report the threshold as a sensitivity axis, or fix it by a rule that doesn't depend on a single control pair.

## 1. Candidates (rule in `T41_scene_rule.md`)

29SNC, relative orbit 037 (the only orbit over the box), 1 Jul to 30 Sep, one item per date (highest baseline), scene cloud < 1 %, and valid SCL share in the box ≥ 0.95. Every candidate passed the box test (0.979–0.999).

- 2018: 29 Jul, 3 Aug, 8 Aug, **18 Aug**, 23 Aug and 12 Sep, all PB 05.00. 13 Aug exists only at PB 02.08, so it is in the extended set only. 2 Sep (4.8 %) and 22 Sep (4.0 %) fail the cloud filter at PB 05.00.
- 2025: 2, 7, 22, 24 and 27 Jul; 1, 3, 11, 13, **21**, 23 and 26 Aug; 15 and 25 Sep. All are PB 05.11.

Control-pair rule: the repo's own rule (`run_sensitivity._scene_rule`). The control ends on the after date, and its first scene is the eligible scene closest to after − 20 days. For 2 Jul and 7 Jul 2025 it picks **7 Jun**, a pair that spans the June cereal harvest. Their control p99 (0.59, 0.70) is above the config grid, so the threshold came from the published fine-grid step (0.025) extended to 1.0. This is flagged as `config_grid_failed` in the CSV. The published config would refuse to run on these two dates.

## 2. Published 2018 date (18 Aug) against every 2025 date

| 2025 after | Control from | p99 | Threshold | Increase ha | Decrease ha | F1 | Jaccard inc vs published | Increase ha @0.30 | F1 @0.30 |
|---|---|---|---|---|---|---|---|---|---|
| 02 Jul | 07 Jun | 0.594 | 0.60* | 135 | 182 | 0.037 | 0.04 | 2,357 | 0.589 |
| 07 Jul | 07 Jun | 0.698 | 0.70* | 47 | 116 | 0.015 | 0.02 | 2,621 | 0.604 |
| 22 Jul | 02 Jul | 0.356 | 0.40 | 1,815 | 339 | 0.452 | 0.73 | 2,709 | 0.602 |
| 24 Jul | 02 Jul | 0.363 | 0.40 | 1,809 | 330 | 0.454 | 0.74 | 2,719 | 0.606 |
| 27 Jul | 07 Jul | 0.230 | 0.25 | 3,009 | 436 | 0.656 | 0.75 | 2,601 | 0.591 |
| 01 Aug | 07 Jul | 0.269 | 0.30 | 2,482 | 395 | 0.575 | 0.88 | 2,482 | 0.575 |
| 03 Aug | 07 Jul | 0.292 | 0.30 | 2,613 | 381 | 0.594 | 0.85 | 2,613 | 0.594 |
| 11 Aug | 22 Jul | 0.328 | 0.40 | 677 | 294 | 0.230 | 0.30 | 1,837 | 0.505 |
| 13 Aug | 24 Jul | 0.317 | 0.40 | 990 | 295 | 0.308 | 0.44 | 2,147 | 0.543 |
| **21 Aug** | **01 Aug** | **0.278** | **0.30** | **2,260** | **372** | **0.570** | 1 | 2,260 | 0.570 |
| 23 Aug | 03 Aug | 0.295 | 0.30 | 2,276 | 376 | 0.573 | 0.95 | 2,276 | 0.573 |
| 26 Aug | 03 Aug | 0.331 | 0.40 | 960 | 318 | 0.309 | 0.43 | 2,111 | 0.552 |
| 15 Sep | 26 Aug | 0.281 | 0.30 | 2,321 | 425 | 0.623 | 0.82 | 2,321 | 0.623 |
| 25 Sep | 26 Aug | 0.344 | 0.40 | 1,488 | 362 | 0.466 | 0.65 | 2,290 | 0.644 |

\* above the config grid; the published config would stop.
The 13 Aug row matches T30 variant B exactly (0.3166 → 0.40, 990.26 ha, F1 0.308). The 23 Aug row has the same control as the published second date pair (S2A 3 → 23 Aug, p99 0.2952). The published second pair itself (23 Aug 2018 → 23 Aug 2025) is in `T41_pairs.csv` and reproduces `robustness.json` exactly: 0.30, 2,238.60 ha and 374.52 ha.

## 3. Spread over pairs

| Set | n | Threshold | Increase ha (min / median / max) | Decrease ha | F1 | Published increase / F1 percentile |
|---|---|---|---|---|---|---|
| Main, own control (rule) | 84 | 0.25–0.70 | 5 / 1,792 / 3,055 | 27 / 339 / 500 | 0.003 / 0.468 / 0.667 | 70 / 63 |
| Main without June controls | 72 | 0.25–0.40 | 536 / 1,990 / 3,055 | 151 / 354 / 500 | 0.207 / 0.518 / 0.667 | 65 / 56 |
| Main, published control (0.30) | 84 | 0.30 | 1,722 / 2,333 / 2,753 | 223 / 398 / 568 | 0.491 / 0.590 / 0.657 | 38 / 26 |

Snapped thresholds in the main set: 0.25 × 6, 0.30 × 30, 0.40 × 36, 0.60 × 6, 0.70 × 6. Median by threshold: 0.25 gives 2,957 ha (F1 0.65), 0.30 gives 2,326 ha (0.58) and 0.40 gives 1,276 ha (0.39).

Medians by 2018 date, at threshold 0.30: increase 2,254 ha (29 Jul) to 2,463 ha (12 Sep). The raw median NDVI shift is 0.062 to 0.094, so a later 2018 scene means a slightly larger shift.

## 4. Notes and limits

- F1 here is the pixel F1 for COS new permanent crop (repo `reference_definition` + `confusion`), the same quantity as the published 0.570. I didn't recompute polygon F1 for every pair.
- The fixed-control columns are the pair's own delta with the published control pair. That control decides the threshold (0.30) and the control-flag share, which matches the T30 variant A setup.
- These are 98 dependent runs (shared scenes, same area), not independent samples, so the percentiles describe the spread of choices. They are not a confidence interval. No p-values.
- `run_variant` is the repo's mirror of `run_case_study.py run`. The script asserts that it reproduces the published `results.json` before it runs any pair.
