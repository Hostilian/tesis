# T15: Neves-Corvo bootstrap block size (19 Dec 2026)

Repo: Hostilian/tesis at 8280ef0. Patch: two commits on a local branch `fix/bootstrap-block-size`,
saved here as `0001-*.patch` (code + tests) and `0002-*.patch` (regenerated outputs).
Apply with `git am 0001-*.patch 0002-*.patch` from the repo root. GitHub was not linked, so nothing was pushed.

## 1. Were the 500 m and 1,000 m results identical?

**No. There is no block-size bug in the code or in the published file.**
`docs/case-study/data/neves_corvo_mine/robustness.json` (same in every commit since 59c3c34):

| Block side | block_px | Units | Precision 95 % CI | Recall 95 % CI | F1 95 % CI |
|---|---|---|---|---|---|
| 500 m | 50 | 208 | 0.369 to 0.660 | 0.386 to 0.537 | 0.390 to 0.566 |
| 1,000 m | 100 | 56 | 0.269 to 0.698 | 0.350 to 0.574 | 0.325 to 0.589 |

Label: observation_derived_result. Seed 20261126, 1,000 iterations.

What *is* identical is the point estimate (precision 0.529, recall 0.461, F1 0.493, tp 17,299 / fp 15,400 / fn 20,186).
That is correct by construction: the estimate uses every pixel once and does not depend on the block size; only the
interval does. A summary that quotes only the estimates will look identical for both sizes. That is the most likely
source of the "identical" reading. The four causes listed in the research report (parameter not passed, wrong units,
cache, same assignment) were each checked in `run_robustness.py` / `robustness.py` and none applies: the block side
is converted metres to 10 m pixels (`round(bm / pixel_size)`), the grid is the projected 10 m grid, and each size has its own output key.

Reproduction: the published CLI command (from the file's manifest), run unchanged at 8280ef0 on 19 Dec, rewrote
`robustness.json` with every value equal to the published one. The only difference is `checks.local_delta_geotiff.found`
(false here, because the local GeoTIFF is not in git). Log: `baseline.log`.

## 2. What does the Neves metric measure?

Confirmed in code (`robustness.reference_definition`, index `bsi`): the positive class is **COS2025v1 mines and quarries
(1.6.x), a land-use state, not a mapped change**; the prediction is BSI increase pixels (median-centred) in patches of
at least 1 ha. The file already says so in `reference.reading`: "how concentrated the bare-surface increase flags are
inside the mapped mine area; not a detection accuracy". tp is 17,299 (the report's 17,281 was back-calculated from rounded values).

For **new mining** (not 1.6.x in 2018, 1.6.x in 2025; 2,300 px = 23.0 ha) `reference_cos.json` gives:
4.6 % flagged as increase, 41.2 % flagged as decrease, 54.2 % not flagged (observation_derived_result).
So the 0.529 / 0.461 figures must not be described as detection of new mining.

## 3. What the patch changes

- `robustness.block_size_bootstraps()`: runs the pixel bootstrap for each requested block side and **raises if two sides
  round to the same number of pixels** (e.g. 500 m and 503 m), which before would have produced two identical entries
  under two labels without any warning. Records `block_m`, `block_px` and `block_m_used`.
- `ci_width` added for every score; new `bootstrap.block_size_curve` (units, CI width and SD per block side) and
  `bootstrap.point_estimate_note` explaining that the estimate is block-independent.
- Default block sides 250, 500, 1000, 2000 m (was 500, 1000), so the curve exists for both cases.
- Tests (`pipeline/tests/test_robustness.py`): regression test that 500 m and 1,000 m give different units (16 vs 4)
  and different intervals on a synthetic clustered grid while the estimate stays the same; tests for the rounding
  guard and for the curve. Full suite: 868 passed, 2 skipped. black clean. (mypy --strict reports one error in
  `case_study.py:736` that predates this change.)

## 4. Regenerated outputs (CLI only)

Both cases re-run with `pipeline/run_robustness.py` and the exact commands in the published manifests, at commit
7d81b52 (code_dirty false). For both cases the 500 m, 1,000 m and polygon entries are **bit-identical** to the old
files, and everything outside `bootstrap` is unchanged apart from the local GeoTIFF check. Figures were redrawn
(new rows in `fig_bootstrap.png`; `fig_threshold_curve.png` has the same data, redrawn with a newer matplotlib).

Block-size curve, F1 95 % CI width (observation_derived_result):

| Block side | Neves-Corvo units | Neves F1 width | Alqueva units | Alqueva F1 width |
|---|---|---|---|---|
| 250 m | 775 | 0.113 | 1,327 | 0.065 |
| 500 m | 208 | 0.176 | 386 | 0.111 |
| 1,000 m | 56 | 0.264 | 117 | 0.180 |
| 2,000 m | 16 | 0.299 | 36 | 0.250 |

Neves precision CI width: 0.171, 0.291, 0.429, 0.576. **The width does not level off in either case up to 2 km**, so
there is no block size at which the interval is clearly stable; and at 2 km there are only 16 (Neves) or 36 (Alqueva)
units, too few for a reliable percentile bootstrap. Practical reading: the 500 m intervals are likely too narrow; the
1,000 m interval is the more defensible one to quote, with the curve shown alongside. A variogram of the disagreement
indicator (research report item 7) would give a range to justify the choice; not done here.

## Files

- `0001-*.patch`, `0002-*.patch`: the change and the regenerated outputs
- `neves_corvo_robustness.json`, `alqueva_robustness.json`, `neves_corvo_fig_bootstrap.png`: new outputs
- `baseline.log` (unchanged re-run), `fix_neves.log`, `fix_alq.log` (runs with the patch)
