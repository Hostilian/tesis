# T51 result: the frozen T45 model (M1) applied unchanged in California's San Joaquin Valley

- **Status:** done, 20-21 Dec 2026. Design fixed in `T51_rule.md` (sha256 `9ef79e60…0257`) before any California label or image was read.
- **Labels:** [obs] = observation-derived result, checked against a public map (USDA Cropland Data Layer, CDL). [unv] = interpretation.
- **Frozen model:** M1, LightGBM, trained only on Alqueva (Portugal). Rebuilt in `T51_scripts/t51_freeze.py`. Its box-2 probabilities match T45's stored output (max difference 1/1000, 4 of 1,018,080 pixels). sha256 `e0aec65f…939ad`. No retraining, no threshold change.
- **Region and boxes:** four 10 × 10 km boxes in the San Joaquin Valley, picked by the pre-registered random order from cells with at least 60 % agriculture and at least 5 % new permanent crop in CDL 2025. Scene rule run per year (T20 style). One candidate (i17j11) was skipped because it touched a kept box. Boxes: i18j12 (Sentinel-2 tile 11SKA, lon −119.25 to −119.13, lat 36.08 to 36.17), i04j27 (10SFG, −120.84 to −120.73, 37.43 to 37.52), i16j10 (11SKV, −119.48 to −119.36, 35.90 to 35.99), i15j19 (11SKA, −119.59 to −119.48, 36.71 to 36.80). Two boxes share tile 11SKA, not overlapping.
- **Target:** CDL 2025 perennial crops (almond, pistachio, walnut, grape, citrus, olive, other tree) on land not perennial and not water in CDL 2018.
- **Command chain:** `t51_cdl.py` (CropScape, run here) → `t51_fetch_s2.py` (scene rule, reads) → `t51_score.py` (scoring). Full logs in `T51_data/`.

## 1. Results, pooled over the four boxes [obs]

| Option | F1 | Accuracy |
|---|---|---|
| **M1 (frozen LightGBM)** | **0.559** (95 % block-bootstrap CI 0.514–0.630) | **0.840** (0.830–0.857) |
| B012 (d_pub > 0.12) | 0.423 | 0.790 |
| P2 (two-year persistence, T39 rule) | 0.437 | 0.796 |

- ΔF1 M1 − B012: +0.110 to +0.181 (95 % CI). ΔF1 M1 − P2: +0.094 to +0.170.
- Paired 1 km block sign-flip test, M1 vs B012, 10,000 flips: p = 0.0001 (1/10,001, the smallest value the test can give). Neighbouring blocks are not independent, so treat this as optimistic; the bootstrap interval is the main statement.

## 2. Per box [obs]

| Box | Target share of D | M1 P / R / F1 | B012 F1 | P2 F1 | M1 accuracy | Majority accuracy | M1 farm false-flag share |
|---|---|---|---|---|---|---|---|
| i18j12 | 0.27 | 0.86 / 0.60 / 0.708 | 0.462 | 0.478 | 0.868 | 0.734 | 2.9 % |
| i04j27 | 0.31 | 0.89 / 0.31 / 0.463 | 0.396 | 0.397 | 0.778 | 0.695 | 1.8 % |
| i16j10 | 0.12 | 0.54 / 0.52 / 0.530 | 0.310 | 0.324 | 0.886 | 0.877 | 7.3 % |
| i15j19 | 0.27 | 0.63 / 0.46 / 0.531 | 0.561 | 0.584 | 0.786 | 0.735 | 9.6 % |

- M1 has a higher F1 than B012 in all four boxes. It has a higher F1 than P2 in three of four. In i15j19 P2 is higher (0.584 vs 0.531) and B012 is also higher (0.561 vs 0.531). This is the one box where the frozen model does worse than both threshold rules.
- Recall is the weak side. In three boxes M1 misses 40–69 % of new permanent crop. Precision is high (0.54–0.89).
- Accuracy is high in all boxes, but in i16j10 the majority class ("nothing is new") gets 0.877. Accuracy is not a fair headline here.

## 3. Decision under the pre-registered rule [obs]

| Condition | Result |
|---|---|
| Pooled F1 lower end ≥ 0.70 | no (0.514) |
| ΔF1 vs B012 and vs P2 both above 0 | yes |
| M1 beats B012 in ≥ 3 of 4 boxes | yes (4 of 4) |
| **Outcome** | **"Partial": the frozen model transfers in part.** It beats both thresholds on pooled F1 and in most boxes, but it is well below its Portugal scores (0.89 COS, box 2). |
| F1 ≥ 0.92 | no (0.559). Not part of the decision. |
| Accuracy ≥ 0.92 | no (0.840). Not part of the decision. |

## 4. Deviations, limits and what was not done

- **Not run:** the secondary target (CDL 2024 and 2025 agreement) and Andalusia. Andalusia was not run in this test; the two-date parcel layers for Spain are still to be checked. Both are follow-up work, and this is stated as a limit, not hidden.
- **Access:** the CDL server is `nassgeodata.gmu.edu`. It was blocked in this environment; uE allowed it on 21 Dec and the fetch then ran here, not on GitHub Actions. The GitHub Actions workflow in the rule was not pushed (push blocked by auto mode, awaiting uE). The workflow and CDL script are in `T51_scripts/t51_cdl.py`.
- **Scene rule:** the rule was written for a fixed orbit. The tile was fixed instead, and all orbits were allowed (the orbit of each chosen scene is recorded in `T51_scenes.json`). Every chosen annual and May scene passed filter A (cloud < 1 %, box valid ≥ 95 %).
- **No published run:** California has no published change map. "d_pub" is the 2025 annual gain against 2018 for this test. B012 and P2 are transferred unchanged, as the rule says.
- **Labels are a map, not ground truth.** CDL has its own errors. The farm false-flag share and the recall numbers measure agreement with CDL, not with orchards on the ground. No orthophoto check was done.
- **Pixel F1 depends on the target share.** The target share in D is 12–31 % across boxes. Compare F1 with the majority-class accuracy next to it.
- **Scores are not a fair match for Portugal.** The frozen model was trained on Portuguese olive and vineyard landscapes. Its recall drop in California is the finding: the transfer is partial, and this is the honest number.

## 5. Files

- `T51_rule.md`: pre-registered design (repo `/mnt/project-files/sentinel-handover/`).
- `T51_data/T51_scores.json` and `T51_scores.csv`: all scores, bootstrap intervals, sign-flip p, per-box rows.
- `T51_data/T51_scenes.json`: chosen scenes per box, with candidates, tiles and processing baselines. `order.json`, `cells.csv`: the cell list and the 200 eligible cells in permuted order.
- `T51_data/T51_M1_frozen_lgbm.txt` and `T51_frozen_model.json`: the frozen model and its check against T45.
- `T51_scripts/`: `t51_cdl.py`, `t51_common.py`, `t51_freeze.py`, `t51_fetch_s2.py`, `t51_score.py`.

## 6. Secondary label check (added 21 Dec, pre-registered in T51_rule.md) [obs]

Target' = permanent crop in both CDL 2024 and 2025; pixels that are permanent crop in only one of those years are left out; D' also excludes CDL 2017 permanent crop. Same frozen M1, same post-processing, pooled over the four boxes (`T51_data/T51_secondary_label_check.json`, `T51_scripts/t51_secondary.py`):

| Option | F1 | Accuracy |
|---|---|---|
| M1 | 0.664 | 0.897 |
| B012 | 0.479 | 0.835 |
| P2 | 0.504 | 0.845 |

The ranking is the same as on the primary target. Caveat: this target is stricter (permanent in both years, so it is more stable and easier to match), and it is not independent of the primary target, so it confirms the ranking rather than adding a second test.

## 7. Git

- The labelling and fetch workflow (`research/t51_outside_portugal/t51_cdl.py`, `.github/workflows/t51-cdl.yml`) was pushed to `claude/project-thread-l9fj8j` in hostilian/tesis (commit `6d6c08a`). Nothing was merged.
- Andalusia is still not run. EuroCrops (Zenodo 14094196) has Spain for one year only (2023), so a 2018-to-2025 change test needs another 2018 reference layer that is not yet available in this environment.
