# T24: T15, T18, T19 and T22 combined on one branch (19 Dec 2026)

**Status: done.** Repo Hostilian/tesis, base `8280ef0`. Local branch `combined/t15-t18-t19-t22`, six commits, saved as a git-am series in `T24_combined/`. Nothing was pushed.

Apply from the repo root on 8280ef0:

```
git am T24_combined/0*.patch
```

I checked this on a fresh clone: the series applies cleanly, and the resulting tree is identical to my working branch (tree `20fde07`).

This series **replaces** the separate T15, T18, T19 and T22 patch sets. Don't also apply `T15_bootstrap_fix/0002` or `T18_control_water/0002`: both rewrite `robustness.json`, and patch 0006 here regenerates every output once with all the code in place.

## 1. Order and why

| # | Patch | From | Files |
|---|---|---|---|
| 0001 | Pin the Linux kit by hash and the container base image by digest | T22 | `linux/*`, `.dockerignore` |
| 0002 | Add Reproducibility workflow | T22 | `.github/workflows/reproducibility.yml` |
| 0003 | COS fetch: page past the DGT 1,000-feature cap | T19 | `reference_cos.py`, new test |
| 0004 | Robustness: guard block sizes, block-size curve, CI width | T15 code | `robustness.py`, `run_robustness.py`, tests |
| 0005 | Exclude SCL water from the control_p99 threshold | T18 code | `case_study.py`, `robustness.py`, `run_case_study.py`, `run_sensitivity.py`, `verify_independent.py`, new test |
| 0006 | Regenerate both case studies with the combined code | new | `docs/case-study/data/**` (37 files, 16 MB, mostly redrawn PNG/JPG) |

- The environment comes first, so the outputs in 0006 come from the pinned environment.
- T19 touches only the COS fetch, so it doesn't interact with the others.
- T15 then T18 is the order T18 was already checked in (`git am -3` on top of T15/0001).
- One output commit at the end replaces the two output patches from T15 and T18. They couldn't be stacked.

## 2. Conflicts

**None.** All five code patches applied with `git am -3` and no fallback merge was needed. The only file two patches touch is `pipeline/src/robustness.py`: T15 changes the bootstrap, T18 changes `compute_pair`. The hunks don't overlap, and the full test suite covers both.

## 3. Tests and checks

The environment was Python 3.12.5 with `linux/requirements-linux.hashes.txt` (hash-verified). It matches the published manifests: numpy 2.2.2, scipy 1.15.3, rasterio 1.5.0 / GDAL 3.12.1, pyproj 3.7.2, matplotlib 3.11.0. `check_lock.py`: 47 packages, 1,128 hashes, 0 mismatches.

| Check | Result |
|---|---|
| Full suite `pytest pipeline/tests/` (with `pipeline/requirements.txt` minus torch, scientific stack held to the lock) | **884 passed, 2 skipped**, both before and after the output commit. That is 868 (T15) + 7 (T18) + 9 (T19). |
| `linux/check_manifests.py` on the final tree | both cases: 10 outputs checked, 0 problems |
| `linux/compare_results.py` | 8 files, every published number reproduced (rel. tol. 1e-9) |
| Second clean `run` of both cases on the output commit | same threshold and areas, `compare_results` reproduced. Throwaway outputs, discarded. |
| flake8 with the CI selection (`pipeline/src`) | 0 |
| black 24.10.0 with the CI scope (`pipeline/src`, `run_pipeline.py`) | clean. `verify_independent.py` and `run_sensitivity.py` would be reformatted, but they already were at 8280ef0, and CI doesn't check them. |

Not redone here: the Docker build and offline container run (T22 did that, with the apt step untested because deb.debian.org is blocked), and `run_extra_checks.py` (Landsat, S1 and PC hosts; it only reads the threshold, which didn't change).

## 4. Regenerated outputs (CLI only)

Run at code commit `27dc233` with `code_dirty` false: `run_case_study.py run`, then `evaluate-cos` (DGT live), then `run_robustness.py` with the exact command from each published manifest, then `verify_independent.py`. Logs are in `T24_combined/logs/`.

All values below are observation-derived results.

### Headline numbers

| | Alqueva (8280ef0) | Alqueva (now) | Neves-Corvo (8280ef0) | Neves-Corvo (now) |
|---|---|---|---|---|
| control p99 \|Δ\| | 0.2803 | 0.2776 (11,480 water px dropped) | 0.0492 | 0.0492 |
| threshold | 0.30 | **0.30** | 0.05 | **0.05** |
| increase ha | 2,260.19 | **2,260.19** | 326.99 | **326.99** |
| decrease ha | 372.39 | **372.39** | 284.22 | **284.22** |
| control flagged share | 0.858 % | 0.841 % | 0.966 % | 0.966 % |
| COS pixel F1 | 0.570 | 0.570 | 0.493 (P 0.529, R 0.461) | 0.493 |
| COS polygon F1 | 0.387 | 0.387 | – | – |
| independent check | ALL MATCH | **ALL MATCH** | ALL MATCH | **ALL MATCH** |

### Robustness

- **Alqueva second date pair** (the T18 change, reproduced exactly): control p99 0.3279 → 0.2952, threshold 0.40 → **0.30**, increase 1,181.24 → **2,238.60 ha**, decrease 301.31 → 374.52 ha, COS pixel F1 0.346 → 0.563, polygon F1 0.214 → 0.438. Jaccard with the main pair 0.513 → **0.922**.
- **Neves-Corvo second pair** unchanged (threshold 0.075).
- **Bootstrap**: the whole `bootstrap` block in both `robustness.json` files is identical to the T15 output files (`T15_bootstrap_fix/*_robustness.json`). F1 95 % CI width:

| Block side | Alqueva units | Alqueva width | Neves units | Neves width |
|---|---|---|---|---|
| 250 m | 1,327 | 0.065 | 775 | 0.113 |
| 500 m | 386 | 0.111 | 208 | 0.176 |
| 1,000 m | 117 | 0.180 | 56 | 0.264 |
| 2,000 m | 36 | 0.250 | 16 | 0.299 |

### Other changes in the outputs
- COS polygons refetched from DGT are identical (183/193 and 230/231 features, same geometry). Only `retrieved_at` changed. T19's keyset paging isn't triggered, because both boxes are under 1,000 features.
- `patches.geojson` changes only in `run_id`. Manifests and `index.json` have new run ids, commit and timestamps. PNG and JPG files are redrawn.
- The manifests record commit `27dc233`, my local hash. If someone applies the series with `git am`, the commit hashes change (new committer date), but the trees are identical. To make the manifest commit match a pushed commit, rerun the four CLI steps after pushing.

## 5. Things to watch
- Anything that quotes the old Alqueva second-pair numbers (0.40, 1,181 ha, F1 0.346, Jaccard 0.51) or only the 500 m / 1,000 m bootstrap rows is now out of date. I didn't check or edit the thesis text.
- The scratch config for the T18 2018 mirror control pair was not rerun here and isn't in the series.
