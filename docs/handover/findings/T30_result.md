# T30: which rule picked 21 August 2025, and what 13 August would change

Repo: Hostilian/tesis at 8280ef0 (main, 19 Dec 2026). Runs done 19 Dec 2026, about 23:33–23:37 UTC, with Earth Search live and the DGT COS API.
Files: `T30_date_rule/` (patch, configs, run outputs, scripts, `rules.json`, `summary.json`). Nothing pushed.

## Short answer

- **The git history does not record the rule.** Both configs already have `S2C_..._20250821_0_L2A` in the first commit that adds the case study (494d3ac, 26 Nov 2026). No earlier version, no note and no commit message explains the date. The PR pages could not be read from here (the GitHub API refuses this repo in this session), so a PR description could still hold the reason.
- **One rule reproduces every published pick and agrees with what the repo itself says:** the 2025 after scene must also be the end of the control pair, the control pair is two scenes from the same satellite 20 days apart with **both dates in August 2025**, and among those the after date is the one closest to 15 August. Only S2C 1 → 21 Aug (both tiles) and S2A 3 → 23 Aug (29SNC only) qualify; 21 Aug is closer. 13 Aug loses because its same-satellite partner 20 days earlier is 24 July.
- **A second rule also fits the data:** "closest to the before date's day of year" (18 Aug → 21 Aug is 3 days, 13 Aug is 5). Nothing in the repo states it, so I treat it as the weaker reading.
- **Effect of 13 Aug:** small if the control pair stays 1 → 21 Aug (Alqueva increase −5 %, Neves −9.5 %). Large if the control pair follows the after date as the method says (S2A 24 Jul → 13 Aug): the control p99 rises, the threshold snaps one grid step up, and areas fall by 56 % (Alqueva increase) to 84 % (Neves decrease).
- **Patch:** `T30_date_rule/0001-REPRODUCE.md-state-the-date-rule-that-actually-picks.patch` (git am). Text only.

## 1. Candidate rules tested [observation-derived result]

Candidates: Earth Search `discover`, 15 Jul – 10 Sep, R037, `eo:cloud_cover` < 1 %, baseline 05.xx, one item per acquisition (highest baseline). Script `scripts/rules.py`, output `rules.json`.

| Rule | Alqueva 2018 | Alqueva 2025 | Neves 2018 | Neves 2025 | Fits all? |
|---|---|---|---|---|---|
| R0 closest to 15 Aug (REPRODUCE.md as written) | 18 Aug ✓ | **13 Aug** ✗ | 18 Aug ✓ | **13 Aug** ✗ | no |
| R1 R0 + after must be S2C (same satellite as control) | – | 11 Aug ✗ | – | 11 Aug ✗ | no (11 Aug S2C has 0.36 % / 0.39 % cloud, passes) |
| **R2 R0 among dates that end a same-satellite 20-day pair inside August** | 18 Aug ✓ | **21 Aug ✓** | 18 Aug ✓ | **21 Aug ✓** | **yes** |
| R2b as R2 but pair may start in July | – | 13 Aug ✗ | – | 13 Aug ✗ | no (S2A 24 Jul → 13 Aug) |
| R3 closest to the before date's day of year (18 Aug) | – | 21 Aug ✓ | – | 21 Aug ✓ | yes (2025 only; 2018 comes from R0) |
| R4 lowest scene cloud in August | 8 Aug ✗ | 21 Aug ✓ | 23 Aug ✗ | 21 Aug ✓ | no |

The 2018 pick works under R0 because 13 Aug 2018 exists only at baseline 02.08 (T20/T25 already noted this).

## 2. Why R2 is the better-supported reading

- REPRODUCE.md:58 already says "The control pair is two scenes from the same sensor (S2C), 20 days apart in August 2025."
- `robustness.json` `date_pairs.note` (both cases): "Its control pair is a 20-day pair ending on the second pair's after date."
- `pipeline/run_sensitivity.py` `_scene_rule` picks the control as the scene closest to after − 20 days, ending on the after date.
- The Alqueva second pair is S2A 3 → 23 Aug 2025: the other same-satellite, inside-August pair R2 allows.
- Against strict R2: the Neves second pair mixes satellites (S2A 3 Aug → S2B 26 Aug, 23 days), because 29SNB has no usable 23 Aug item. So "same satellite" was relaxed for the robustness pair.
- R3 has no text behind it. `run_sensitivity.py` B3 uses 21 Aug as the target for other years, but that copies the published day rather than explaining it.

## 3. What 13 August would change [observation-derived result]

`run_case_study.py run` + `evaluate-cos` at 8280ef0 with three configs per case (`configs/`). "Published" re-ran the published configs: change areas, patches, threshold and COS figures are identical to the public files (`index_summary` means differ in the 7th digit, float rounding only).
- **A**: after = 13 Aug, control unchanged (S2C 1 → 21 Aug). Isolates the after scene.
- **B**: after = 13 Aug, control S2A 24 Jul → 13 Aug (same satellite, 20 days, ends on the after date, as the method describes).

### Alqueva (NDVI, water excluded)

| | Published (21 Aug) | A: 13 Aug, same control | B: 13 Aug, own control |
|---|---|---|---|
| Control p99 → threshold | 0.2803 → 0.30 | 0.2803 → 0.30 | 0.3244 → **0.40** |
| Raw median delta | 0.0693 | 0.0616 | 0.0616 |
| Increase ha (patches) | 2,260.19 (182) | 2,146.71 (192), −5.0 % | 990.26 (164), −56.2 % |
| Decrease ha (patches) | 372.39 (26) | 381.49 (25), +2.4 % | 295.34 (20), −20.7 % |
| Published increase pixels kept / Jaccard | – | 92.9 % / 0.911 | 43.6 % / 0.435 |
| COS new permanent crop: pixel F1 (P / R) | 0.570 (0.807 / 0.441) | 0.543 (0.790 / 0.414) | 0.308 (0.726 / 0.195) |
| Polygon F1 | 0.387 | 0.387 | 0.222 |

### Neves-Corvo (BSI, median-centred)

| | Published (21 Aug) | A: 13 Aug, same control | B: 13 Aug, own control |
|---|---|---|---|
| Control p99 → threshold | 0.0492 → 0.05 | 0.0492 → 0.05 | 0.0644 → **0.075** |
| Raw median delta (removed by centring) | −0.0540 | −0.0435 | −0.0435 |
| Increase ha (patches) | 326.99 (46) | 295.80 (49), −9.5 % | 136.59 (20), −58.2 % |
| Decrease ha (patches) | 284.22 (54) | 257.32 (53), −9.5 % | 45.17 (16), −84.1 % |
| Published pixels kept / Jaccard (inc; dec) | – | 78.9 % / 0.707; 78.9 % / 0.707 | 40.7 % / 0.403; 15.2 % / 0.151 |
| COS mining 1.6.x flagged as increase | 46.1 % | 40.0 % | 25.1 % |
| COS new mining flagged as decrease | 41.2 % | 47.2 % | 37.2 % |

Reading:
- The after scene alone moves results by 5–10 %. The flags overlap 71–91 %.
- Most of the change in B comes from the threshold, not the imagery. The 24 Jul → 13 Aug control is noisier, its p99 passes a grid step, and the threshold snaps to the next value: 0.30 → 0.40 at Alqueva (no grid value in between), 0.05 → 0.075 at Neves. At the published thresholds, B is the same as A.
- So the 2025 date matters mostly through the control pair it brings. This adds to the T05/T15 finding that the threshold depends on which control pair is used.
- The Neves median shift for 13 vs 21 Aug (−0.0435 vs −0.0540) matches T25.

## 4. Patch

`T30_date_rule/0001-REPRODUCE.md-state-the-date-rule-that-actually-picks.patch`, base 8280ef0, `git am`.
- Rewrites the "Date rule" block in `docs/case-study/REPRODUCE.md`: shared filters, 2018 rule (and why not 13 Aug 2018), the 2025 rule tied to the control pair, why 13 Aug 2025 is passed over, and two `discover` commands to list the candidates.
- Says that `selection_rationale` in the configs and `index.json` still has the short rule, and that changing it means re-running both cases (the text is copied into each manifest). I did not change it.
- No numbers from this task are added to the public page.
- Checked: applies cleanly on 8280ef0, on top of the T24 code patches 0001–0005, and with the T28 patches after it. `pytest pipeline/tests/test_case_study.py`: 19 passed.

## 5. Open points for uE

- If you remember choosing 21 Aug for a different reason (for example to match the 18 Aug anniversary, R3), the patch text should say that instead. Section 1 shows both rules give the same dates.
- If the PR for the first case-study commit has a description, it may settle this. I couldn't read it from here.
- The 13-Aug runs (B in particular) are a sensitivity result. They are not on the page or in the published data.
