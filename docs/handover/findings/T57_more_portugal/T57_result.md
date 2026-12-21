# T57 result: frozen M1 in other Portuguese farming areas (pooled)

Rule: T57_rule.md (pre-registered). Deviations: T57_deviations.md (water is COS level-1 code 9; the rule's "1.x" was a slip).
Labels: [obs] = observation-derived result, checked against a public map (DGT COS 2018 v4 and 2025 v1). Not ground truth.

## Per region
| Region | Outcome | Reason |
|---|---|---|
| R1 Mira | none | best box agriculture share 0.21 (needs 0.60) |
| R2 Sado valley | none | agriculture 5 to 12 % per box; target share below 3 % |
| R3 Ribatejo | scored, one box (lat 39.167 to 39.257, lon -8.726 to -8.612, tile 29SND) | COS 2018 permanent crop 0.211 |
| R4 Algarve | none | agriculture 0.01 to 0.57; target share 0.001 to 0.010 |

Only one box was scored, so the pooled test is the Ribatejo box alone.

## Ribatejo box, against COS 2025 permanent crop inside D [obs]
- Domain D: 730,179 px. Target share 4.0 %. Majority-class accuracy 0.960.
- M1 (frozen): F1 0.546 (95 % block-bootstrap CI 0.446 to 0.631), precision 0.609, recall 0.495, accuracy 0.967.
- B012: F1 0.192, accuracy 0.878. P2: F1 0.192, accuracy 0.884.
- F1(M1) minus B012: +0.264 to +0.461. Minus P2: +0.260 to +0.465.
- Sign-flip p = 0.0001 (1/10,001, the smallest value the test can give; optimistic because blocks are not independent).
- M1 probability AUC 0.877, average precision 0.405.
- Recall by COS 2025 class: vineyard 0.46, fruit orchard 0.57, olive 0.62. B012 (0.81) and P2 (0.84) have higher olive recall on 681 px.

## Decision under the pre-registered rule
- **Partial.** M1 beats both threshold rules, and both delta intervals are above 0. The F1 lower end (0.446) is below 0.70.
- "Transfers" cannot be reached: it needs at least three scored boxes and the F1 lower end at or above 0.70.
- F1 and accuracy at or above 0.92: not met (F1 0.546, accuracy 0.967 is high but the majority class gives 0.960). Not part of the decision.

## Limits
- One box, one region. The result says nothing about Mira, Sado or Algarve, which produced no eligible box.
- COS maps permanent crops, not irrigation. These are Portuguese farming lowlands, not a test of irrigation.
- Labels are a map. Agreement with COS is not agreement with orchards on the ground.
- The overall picture is thin. Across the four windows, the frozen M1 is scorable in one of four, with a partial result.

## Files
- R3_Ribatejo/T57_result.md, T57_R3_scores.json, T57_R3_cos_candidates.json, T57_scenes.json, scripts/
- R1_Mira/T57_R1_result.md, R2_Sado/T57_R2_result.md, R4_Algarve/T57_result_R4.md
