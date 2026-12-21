# T55 box 2 result: ensemble A3 vs frozen M1 (partial, 21 Dec 2026)

Rule: `T55_neural_plus_rule.md` (written before any new model was scored). Code: `scripts/t55_box2.py`. Scores: `T55_box2_scores.json`. Reproduction of the T52b nets: `T55_repro_run.log` (nets retrained with the same seed; the frozen files are in /tmp/nn/out, not in the project folder).

Domain as T52b: box 2 D (jointly valid, not COS 2018 permanent crop), no water, pixel level, no patch filter. Bootstrap: 1 km blocks, 1,000 reps.

| Arm | Precision | Recall | F1 | F1 minus M1 | 95 % interval |
|---|---|---|---|---|---|
| M1 (frozen LightGBM) | 0.908 | 0.835 | 0.870 | 0 | - |
| TempCNN (A1) | 0.905 | 0.841 | 0.872 | +0.002 | -0.010 to +0.014 |
| Transformer (A2) | 0.886 | 0.849 | 0.867 | -0.003 | -0.014 to +0.008 |
| A3 ensemble (M1 + TempCNN + transformer, mean prob > 0.5) | 0.919 | 0.845 | 0.880 | +0.010 | +0.001 to +0.021 |

Decision under the rule: **A3 does not beat M1.** Its gain is +0.010 F1, below the +0.02 the rule requires, although the interval excludes zero. The verdict is "no robust gain" under the rule. The interval is narrow enough that a small real gain is possible; it is not large enough to count as a result.

Notes [obs]:
- M1 reproduces T52b (F1 0.870, precision 0.908, recall 0.835). Retrained TempCNN 0.872 (T52b 0.872), transformer 0.867 (T52b 0.867).
- Not done in this round: A4 patch CNN, A5 Sentinel-1 fusion, A6 self-supervised pretraining, California (four boxes, needs CDL rasters and band fetches), Ribatejo (T57 R3 box). These are the open items in the rule.
