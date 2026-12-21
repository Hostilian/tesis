# T31: opt-in finer threshold grid or exact control p99 (19 Dec 2026)

**Status: done.** Repo Hostilian/tesis, on top of the T24 series (base `8280ef0`, then `T24_combined/0001`–`0006`). One new commit, saved as `T31_threshold_snap/0007-Add-opt-in-threshold_snap-fine-grid-or-exact-control.patch`. Nothing was pushed.

Apply from the repo root on 8280ef0:

```
git am T24_combined/0*.patch T31_threshold_snap/0007-*.patch
```

I checked this on a fresh clone. The series applies cleanly and gives tree `d7ed11d`, the same as my working branch.

## 1. What the patch adds

Two optional keys in a case-study config. They only apply when `primary_threshold` is `"control_p99"`:

| key | values | meaning |
|---|---|---|
| `threshold_snap` | `"config_grid"` (default) | as now: smallest value of `thresholds` ≥ p99 |
| | `"fine_grid"` | smallest multiple of `threshold_fine_step` ≥ p99. The config grid is not used. |
| | `"exact"` | the p99 itself |
| `threshold_fine_step` | number in (0, 1], default 0.01 | step for `fine_grid` |

Example: add `"threshold_snap": "fine_grid", "threshold_fine_step": 0.005` to `pipeline/case_studies/neves_corvo_mine.json`.

- `cs.resolve_threshold` takes the mode. `run_case_study.py`, `robustness.compute_pair` (so the second pair and the bootstrap follow it) and `run_sensitivity.py` pass it through.
- `verify_independent.py` applies the mode with its own code, so the independent check still covers it.
- A bad mode, a bad step, or a mode set with a numeric `primary_threshold` fails at config load.
- `results.json` and the manifest record `snap` (and `fine_step`) only when they are not the default. Neither published config sets the keys, so **published outputs don't change**.
- Two fixes that only matter with the new modes came up in the real runs:
  1. `control_flagged_share_at_threshold` was looked up in the config-grid table, which crashed on an off-grid threshold. It is now computed at the threshold.
  2. The independent check reads in float64 and the pipeline in float32. With `exact`, this moved the Neves threshold by 1.3e-7, above the 1e-6 relative tolerance. In exact mode only, the threshold comparison uses abs_tol 1e-6. The areas and the control share are still compared at the normal tolerance, and they matched exactly.
- `run_robustness.py` still reports `threshold_rule_on_curve_grid` with the config-grid rule on its own 0.01 grid. That is unchanged.
- In `run_sensitivity.py`, a non-default mode overrides the explicit grids its variants pass. That is intended (the mode decides), but keep it in mind if you run the sensitivity with a mode set.

## 2. Tests and checks

| Check | Result |
|---|---|
| `pytest pipeline/tests/` (Python 3.12, hash-locked Linux kit, rest of `pipeline/requirements.txt` without torch) | **905 passed, 2 skipped**: T24's 884 plus 21 new tests in `test_threshold_snap.py` |
| flake8 and black with the CI selection | clean |
| Default config, both cases: `run`, `evaluate-cos`, `run_robustness` (published commands), `verify_independent` | `linux/compare_results.py`: 8 files, **every published number reproduced** against T24 |
| Independent check, all 8 runs (2 cases × 4 options) | **ALL MATCH** in every run |
| `run_robustness` internal checks (threshold and area match `results.json`, delta GeoTIFF, COS counts) | all true in all 8 runs |

The runs used scratch copies of the tree, made with `git archive`. Because of that, the manifests say `commit: unknown`. Outputs and edited configs are in `T31_threshold_snap/run_outputs/<case>-<option>/`. The config, fine01 and fine005 case runs were made before the exact-mode tolerance edit to `verify_independent.py`, which doesn't affect them. Every robustness run and both exact runs used the final code.

## 3. What both cases give under each option

All values are observation-derived results. COS was fetched live from DGT. "fine 0.01" and "fine 0.005" are `fine_grid` with those steps.

### Alqueva (NDVI, config grid 0.05 … 0.40, control p99 0.2776)

| | config grid | fine 0.01 | fine 0.005 | exact |
|---|---|---|---|---|
| threshold | 0.30 | 0.28 | 0.28 | 0.27763 |
| increase ha | 2,260.19 | 2,458.90 | 2,458.90 | 2,485.26 |
| decrease ha | 372.39 | 391.94 | 391.94 | 394.92 |
| control flagged share | 0.841 % | 0.981 % | 0.981 % | 1.000 % |
| COS pixel P / R / F1 | 0.807 / 0.441 / 0.570 | 0.808 / 0.479 / 0.602 | same | 0.809 / 0.484 / 0.606 |
| COS polygon F1 | 0.387 | 0.485 | 0.485 | 0.529 |
| F1 95 % CI, 1 km blocks | 0.476–0.655 | 0.509–0.683 | same | 0.515–0.686 |
| second pair (p99 0.2952): threshold | 0.30 | 0.30 | 0.30 | 0.29517 |
| second pair increase / decrease ha | 2,238.60 / 374.52 | same | same | 2,285.13 / 379.54 |
| second pair COS pixel F1 | 0.563 | 0.563 | 0.563 | 0.570 |
| Jaccard of increase flags, main vs second pair | 0.922 | 0.884 | 0.884 | 0.892 |

### Neves-Corvo (BSI, median-centred, config grid 0.03, 0.05, 0.075, 0.10, 0.15, 0.20, control p99 0.0492)

| | config grid | fine 0.01 | fine 0.005 | exact |
|---|---|---|---|---|
| threshold | 0.05 | 0.05 | 0.05 | 0.04918 |
| increase ha | 326.99 | 326.99 | 326.99 | 338.65 |
| decrease ha | 284.22 | 284.22 | 284.22 | 298.36 |
| control flagged share | 0.966 % | 0.966 % | 0.966 % | 1.000 % |
| mine pixel F1 (COS 2025 1.6.x) | 0.493 | 0.493 | 0.493 | 0.494 |
| F1 95 % CI, 1 km blocks | 0.325–0.589 | same | same | 0.327–0.589 |
| second pair (p99 0.0516): threshold | **0.075** | 0.06 | 0.055 | 0.05164 |
| second pair increase / decrease ha | 141.20 / 45.43 | 223.78 / 120.62 | 266.31 / 171.86 | 297.65 / 218.55 |
| second pair mine F1 | 0.357 | 0.425 | 0.449 | 0.459 |
| Jaccard of increase flags, main vs second pair | **0.400** | 0.579 | 0.639 | 0.654 |

## 4. Reading

1. **The Neves main result doesn't depend on the grid.** The p99 of 0.0492 is just below 0.05, so the 0.01 and 0.005 grids give 0.05 as well. The exact p99 adds 12 ha of increase and 14 ha of decrease, and mine F1 is unchanged at the third decimal.
2. **At Neves, the grid matters for the second date pair.** Its p99 of 0.0516 is 3 % above the main pair's, but the config grid jumps to 0.075. That cuts increase from 298 ha (exact) to 141 ha and makes the two pairs look inconsistent (Jaccard 0.40). With a finer grid or the exact p99, the two pairs agree much better (Jaccard 0.58–0.65), and the second-pair increase area (224–298 ha) comes close to the main pair's 327–339 ha. Much of the "Neves is not robust to the date pair" reading in the T24 and T26 robustness outputs is therefore the 0.05 → 0.075 step, not the data. This is the one-sided edge effect that T26 described.
3. **At Alqueva, a finer grid moves the main result.** The step from p99 0.2776 to 0.30 is coarse, so 0.28 or the exact p99 flags 9–10 % more increase (2,459–2,485 ha against 2,260 ha). COS agreement improves: pixel F1 0.570 → 0.602–0.606, polygon F1 0.387 → 0.485–0.529. The bootstrap CIs overlap heavily, so the F1 gain is within sampling noise at 1 km blocks. The second pair stays at 0.30 on the 0.01 grid, which lowers its Jaccard with the main pair slightly (0.922 → 0.884).
4. **The 0.005 step adds nothing over 0.01 for either main pair.** It only matters for the Neves second pair (0.06 → 0.055).
5. Under the exact rule the control share is 1.000 % in every run, as the rule implies. On the config grid it is 0.84 % (Alqueva) and 0.97 % (Neves).

Which option the thesis should use is your call. The default stays as published, and none of the published numbers change unless a config opts in.

## 5. Files

- `T31_threshold_snap/0007-Add-opt-in-threshold_snap-fine-grid-or-exact-control.patch`: the code change, applied on top of the T24 series.
- `T31_threshold_snap/run_outputs/<case>-<option>/`: `results.json`, `reference_cos.json`, `robustness.json`, `independent_check.json`, `manifest.json` and the config used, for the 8 runs.
- `T31_threshold_snap/scripts/`: `runs.sh` (case run, COS, independent check in a scratch tree), `rob.sh` (published robustness commands) and `collect2.py` (builds the tables above).

## 6. Addendum (21 Dec 2026): T31 as a baseline for the ML model

The paper's main detector is now the LightGBM model M1 (T45, T50). The threshold rule is one of its baselines. **The T31 options are already scored as baselines in T45** (`T45_result.md`, head-to-head tables; `T45_scripts/t45_compare.py`, rules `R1a_028` and `R1b_02776`). They use the same domain D, COS 2025 / OSM targets and 1 km block bootstrap as M1. I didn't re-run anything for this addendum.

| COS F1 (95 % CI) | Alqueva (M1 out of fold) | Box 2 (out of sample) |
|---|---|---|
| published 0.30 (config grid) | 0.571 (0.481–0.659) | 0.414 (0.287–0.526) |
| fine grid 0.28 | 0.603 (0.518–0.687) | 0.482 (0.367–0.584) |
| exact p99 0.2776 | 0.607 (0.524–0.690) | 0.488 (0.374–0.588) |
| M1 LightGBM | 0.932 (0.901–0.954) | 0.888 (0.843–0.924) |

What this means for the paper:
- Removing the grid step is the fairest way to state the single-pair threshold baseline. It gains about 0.03 F1 (Alqueva) and 0.07 (box 2), but the gap to M1 stays above +0.3 F1 in both boxes. That gain doesn't change any conclusion. My suggestion is to keep "published 0.30" as the ladder's first rung, since it is the published number, and add one sentence: "with the exact control p99 instead of the 0.30 grid step, F1 is 0.607 / 0.488". The table can stay as it is.
- Box 2's own control pair (p99 0.1308, T33) would give 0.14 on the 0.01 grid, or 0.1308 exact. These thresholds weren't scored, because the box 2 band stack isn't kept in `T45_data`. They sit between the scored 0.15 (F1 0.685) and 0.12 (F1 0.692) rules, so the result should be about 0.69. That is an expectation, not a measured value.
- Mining was dropped from the paper (20 Dec), so the Neves-Corvo rows in sections 3–4 now only matter for the thesis.
- The code change (patch 0007) is in PR #103 on Hostilian/tesis with the rest of the handover stack. It is not merged.
