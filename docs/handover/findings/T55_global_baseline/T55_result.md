# T55 result: M1 with a free European baseline map (CORINE 2018) instead of COS 2018

Run: 21 Dec 2026. Rule: T55_rule.md (written and hashed before any score; sha256 prefix b3baa906a303). Observation-derived result against public maps (COS 2018 v4, COS 2025 v1, CLC 2018).

## Short answer
- Pre-registered rule, restricted domain: **holds** on both test areas. Swapping the 2018 exclusion from COS to CLC changes M1's F1 against COS 2025 by less than 0.001 in both.
- Full swap (the honest test on the window, sensitivity S1): **fails**. F1 drops from 0.810 to 0.727 once the pixels that COS 2018 calls permanent crop, and CLC 2018 does not, are put back into the domain.
- So a CLC baseline cannot simply replace COS 2018. It works only where the two 2018 maps agree. Where they disagree, M1 is scored on old orchards that it was never built to find.

I say this plainly because I wrote S1 in the rule as "not decision-relevant". After seeing it, I think it is the decisive number, because it is the only one that tests the swap itself. The pre-registered restricted verdict is reported above it, not instead of it.

## Scores against COS 2025 (permanent crop, pixel level)

| Area | Baseline | Domain px | P | R | F1 (95% block CI) | Flagged ha | COS 2025 target ha |
|---|---|---|---|---|---|---|---|
| Box 2 | COS 2018 (as published, T45) | 805,856 | 0.955 | 0.829 | 0.888 (0.811-0.941) | 1,474 | 1,698 |
| Box 2 | CLC 2018 (restricted) | 795,326 | 0.955 | 0.831 | 0.889 (0.812-0.941) | 1,469 | 1,689 |
| Window, held-out (2,977 km2) | COS 2018 (as published, T47) | 21,874,257 | 0.946 | 0.708 | 0.810 (0.784-0.830) | 22,157 | 29,597 |
| Window, held-out | CLC 2018 (restricted) | 21,068,613 | 0.946 | 0.708 | 0.810 (0.786-0.833) | 20,976 | 28,031 |
| Window, held-out, S1 full domain | COS 2018 exclusion | 21,867,566 (joint-valid, minus COS perm) | 0.946 | 0.708 | 0.810 (0.784-0.830) | 22,157 | 29,590 |
| Window, held-out, S1 full domain | CLC 2018 exclusion | 22,857,311 (joint-valid, minus CLC perm and water) | 0.960 | 0.585 | 0.727 (0.701-0.749) | 27,792 | 45,619 |

Reproduction check: the COS arms give F1 0.8878 (box 2, T45 reports 0.888) and 0.8097 (window, T47_ml_scores.json reports 0.8097). The scorer matches the published numbers.

Restricted arms (rows marked "restricted") use the existing domain and remove pixels that CLC calls permanent crop (221, 222, 223) or water (511, 512, 521, 522, 523). Box 2 loses 10,530 px from its COS domain (1.3%): 8,780 px that CLC calls permanent crop and 1,750 px that it calls water. The window loses 805,644 px (3.7%).

## Window, the full swap (S1)
- S1 adds the joint-valid pixels that COS 2018 excludes as permanent crop, and that CLC 2018 does not. That is 1,794,283 px, about 179 km2, with 17,596 ha of COS 2025 permanent crop inside.
- CLC 2018 labels these pixels mostly as non-irrigated arable land (919,410 px), complex cultivation patterns (265,718), agro-forestry (165,265), annual crops with permanent crops (142,398), and permanently irrigated land (137,490).
- M1 flags 6,816 ha of them and misses 10,783 ha. M1 was trained and scored on land that was not permanent crop in 2018, so it does not flag old orchards. Putting old orchards back in the domain as "new" misses lowers recall from 0.708 to 0.585.
- Box 2 cannot run S1, because its joint-validity mask was not saved (T55_rule.md, "Why this is a restriction"). Its restricted result holds, but its full-swap result is unknown.

## What this means for the method
1. The detector does not need a national map for the new-orchard target, but it does need a 2018 map that agrees with the official one about where permanent crop already is. The restricted test cannot show this, because it never adds pixels back.
2. Where no national map exists, the workable use of CLC 2018 is to exclude pixels it calls permanent crop, and to report how much of the domain that removes (here 1.3% and 3.7%). It must not be used to add pixels that the national map excludes, and no "CLC replaces COS" claim should go into the paper.
3. The gap should be measured in a region with both maps and a joint-validity mask, before a claim for regions without COS. Box 2 needs its joint mask saved (one line in the T39 fetch) to close the gap for the second box.

## Limits
- Restriction, not a full re-score, for box 2 (see above). The window restricted and S1 arms are both reported.
- The M1 flags are not re-filtered for the smaller domain. Patch sizes at the cut edge are not recomputed. Pixel counts are exact for the domain; the patch rule is approximate at the cut.
- CLC 2018 is the EEA 100 m raster from the 25 ha minimum-mapping-unit vector, rendered from the EEA MapServer at native 100 m and sampled to 10 m by nearest cell. Small orchard blocks can be missing from it. That is part of what the test measures, not a fix for it.
- Only COS 2025 is the target. No OSM check in this run.
- WorldCover (no permanent-crop class) and the EU crop map (not on an allowed host) were not run.
- M1 is not retrained or tuned. Nothing was tuned on these scores.

## Decision (pre-registered rule, then the honest reading)
- Rule verdict, restricted arms: holds (box 2) and holds (window).
- Verdict after S1, which I now treat as decisive: **a CLC 2018 baseline is not a drop-in replacement for COS 2018 in this region.** The swap is safe only where the two maps agree on permanent crop; this must be checked per region before it is used.

## Files
- T55_rule.md: pre-registered rule.
- T55_scores.json: all numbers above, with bootstrap CIs and domain counts.
- T55_run.log: scorer output.
- T55_scripts/export_clc.py: CLC 2018 export (EEA MapServer, layer 1, EPSG:3035, native 100 m).
- T55_scripts/t55_run.py: scorer. Run: `python -I -W ignore t55_run.py /mnt/project-files/sentinel-handover /mnt/project-files/sentinel-handover/T55_global_baseline`
- clc_export_box2.npz, clc_export_window.npz, clc_colours.json, legend.json: raw CLC export and legend (colour to code map).
- Inputs read, not copied: T39_data/T39_alentejo_box2_masks.npz (D), T38_data/T38_box2_t015_masks.npz (c25perm), T45_data/T45_masks.npz (box2_M1_lgbm_F1), T47_data/T47_masks.npz (HO, D, c18perm, c25perm), T47_data/T47_ml_masks.npz (M1, joint, water).
