# T57 R3 Ribatejo: result

Rule: T57_rule.md (pre-registered). Model: T51_data/T51_M1_frozen_lgbm.txt, sha256 e0aec65f…2939ad (checked before scoring). No retraining, no threshold change. Repo commit 8280ef0.
Water class: COS level-1 code 9 (per T57_deviations.md). Scripts: scripts/ (t57_cos.py, t57_fetch_s2.py, t57_score.py). Scores: T57_R3_scores.json. COS candidate table: T57_R3_cos_candidates.json. Scene log: T57_scenes.json.

## Box selection
- Window: lon -8.85 to -8.45, lat 38.95 to 39.35. Twelve grid boxes fit fully inside it (k = -7 to -5, j = 12 to 15).
- Eligible under the COS rules (coverage, agriculture 2018 >= 0.60, permanent crop 2018 in 0.10-0.30, target in D >= 0.03): 2 boxes.
  - k-6 j14: lon -8.726 to -8.612, lat 39.167 to 39.257. Permanent crop 2018 = 0.2111. Target in D = 0.0395.
  - k-6 j15: lon -8.726 to -8.612, lat 39.257 to 39.347. Permanent crop 2018 = 0.2844. Target in D = 0.0702.
- Closest to 0.20: k-6 j14. It passed the Sentinel-2 scene rule (tile 29SND, all 9 layers, no fallback needed).
- Chosen box: k-6 j14. The other eligible box was not scored, because the rule keeps one box per region.

## Sentinel-2 scenes (Earth Search, all filter A, cloud < 1 %, valid share >= 0.95)
2018-08-13, 2019-08-03, 2020-08-22, 2021-08-17, 2022-08-12, 2023-08-17, 2024-08-16, 2025-08-11; May 2025 layer 2025-05-23. Orbit 037. The 2022 scene has processing baseline 04.00 (others 05.x); the rule does not filter on baseline beyond choosing the highest per date.

## Domain and target
- D = jointly valid pixels on the 2018 and 2025 end scenes, not COS 2018 permanent crop, not COS 2018 water (level-1 code 9). 730,179 pixels.
- Target = COS 2025 permanent crop (2.2.x) inside D: 4.01 % of D.
- COS vectors were rasterised to the box's 10 m UTM grid (pixel centre inside the polygon). The rule's "30 m nearest neighbour" wording refers to CDL and does not apply to COS vectors.
- Majority-class accuracy ("nothing is new"): 0.960.

## Scores (pixels in D, one box)
| Option | Precision | Recall | F1 | Accuracy |
|---|---|---|---|---|
| M1 (frozen) | 0.609 | 0.495 | 0.546 | 0.967 |
| B012 (d_pub > 0.12) | 0.131 | 0.363 | 0.192 | 0.878 |
| P2 (gain 2024 and 2025 > 0.08) | 0.133 | 0.345 | 0.192 | 0.884 |

- M1 probability before post-processing: AUC 0.877, average precision 0.405.
- 1 km block bootstrap (110 blocks, 1,000 reps, seed 57), 95 % intervals:
  - F1 M1: 0.446 to 0.631
  - Accuracy M1: 0.955 to 0.977
  - F1 M1 minus B012: +0.264 to +0.461
  - F1 M1 minus P2: +0.260 to +0.465
- Paired block sign-flip, M1 vs B012, one-sided (10,000 flips, seed 57): p = 0.0001. Optimistic, as the rule says; the bootstrap is the main statement.
- Recall by COS 2025 class in D:
  - Vineyard (2.2.1, 19,091 px): M1 0.46, B012 0.38, P2 0.35
  - Fruit orchard (2.2.2, 9,522 px): M1 0.57, B012 0.29, P2 0.31
  - Olive (2.2.3, 681 px): M1 0.62, B012 0.81, P2 0.84
  - Other permanent: none in this box.
- Pixels flagged in D: M1 23,786; B012 81,201; P2 75,850.

## Outcome (rule)
- "Transfers": not met. The F1 lower end is 0.446, not >= 0.70, and only one box was scored, so the "at least 3 boxes" condition cannot hold.
- "Partial": met. M1 beats B012 and P2, and both delta intervals are above 0; the F1 lower end is below 0.70.
- Plain yes/no (not part of the decision): F1 >= 0.92, no (0.546). Accuracy >= 0.92, yes (0.967), but the majority-class baseline is 0.960, so accuracy says little here.

## Reading
- M1 finds more of the new permanent crop than the two threshold baselines, and flags far fewer pixels. Its F1 is 0.55 here, against 0.888 in the Alqueva box 2 test (T45, same COS 2025 target) and 0.559 in California (T51).
- Olive recall is lower for M1 than for the baselines in this box (only 681 pixels, so it is a small sample).
- Scores are against COS, not against orchards on the ground. COS does not map irrigation, and this box has dryland and irrigated land mixed.

## Deviations (recorded, none changes a pre-registered number)
- Water code 9 (not "1.x"), per T57_deviations.md.
- Target share measured against D (the rule is silent; the value is within D as the eligibility rule says).
- COS rasterised by pixel centre on the 10 m grid (see above).
- Eligibility water share uses the same polygon-level D; pixel-level D is used for all scores.
