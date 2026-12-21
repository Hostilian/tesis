# T62 result: two targeted fixes for frozen M1, tested frozen (21 Dec 2026)

Rule: `T62_rule.md` (pre-registered, with one deviation recorded before scoring). Scripts: `t62_fix.py` (training), `t62_score.py` (scoring and verdict), `t62_mech.py` (mechanism check), `err_box2.py`, `err_box2_detail.py`, `err_ca.py`, `err_ribatejo.py` (error causes). Scores: `out/t62_scores.json`. Models: `models/`.

**Verdict under the rule: no robust fix.** No arm beats the frozen M1 on all three held-out sets. Against the refit control (C1), none of the fixes helps either.

## Test sets (never used for training, sampling or thresholds)
- Box 2 (T1): pixel F1 is the primary metric, as in T52b. 815,552 domain pixels.
- California (T2): four T51 boxes, CDL 2025 target, 1 ha patch F1. 2.76 million domain pixels.
- Ribatejo (T3): R3 box, COS 2025 target, 1 ha patch F1. 730,179 domain pixels.

Frozen M1 reproduces the earlier numbers: box 2 pixel F1 0.870, California patch F1 0.559, Ribatejo patch F1 0.546. [obs]

## Results (seed mean over 62-64 for arms; frozen M1 is C0)

| Arm | Box 2 pixel F1 | California patch F1 | Ribatejo patch F1 |
|---|---|---|---|
| C0 frozen M1 | 0.870 | 0.559 | 0.546 |
| C1 refit, plain sample | 0.855 | 0.556 | 0.518 |
| F1 pasture and crop negatives (50%) | 0.857 | 0.551 | 0.509 |
| F2 young-canopy positives | 0.853 | 0.523 | 0.482 |
| F3 both | 0.860 | 0.527 | 0.502 |
| F1b exploratory (100% pasture and crop negatives) | 0.839 | 0.496 | 0.322 |

Seed ranges are narrow (under about 0.01 for most arms). Ribatejo patch F1 varies more between seeds (0.50 to 0.53 for C1). [obs]

Differences from C0, with 98.3% block-bootstrap intervals (1 km blocks, 1,000 reps):
- F1: box 2 −0.013 [−0.024, −0.002]; California −0.009 [−0.020, +0.003]; Ribatejo −0.037 [−0.088, +0.017].
- F2: box 2 −0.016; California −0.036 [−0.048, −0.025]; Ribatejo −0.064 [−0.093, −0.034].
- F3: box 2 −0.010; California −0.032; Ribatejo −0.044 [−0.089, +0.003].

## Two findings that change how to read this

1. **The refit is not equivalent to M1.** C1 uses the same recipe and 200,000 pixels, but a different draw and seeds. It loses 0.015 on box 2 and 0.028 on Ribatejo. So the gap between the fixes and M1 is partly the refit, not the fixes. Against C1 instead, F1 is +0.002 on box 2, −0.005 on California and −0.009 on Ribatejo. No fix gains against the refit either. The refit gap is a reproducibility issue: M1's exact result depends on its particular sample and bagging seeds. This should be reported. [obs]

2. **The fixes trade errors, they do not remove them (box 2, seed 62, `t62_mech.py`).**
   - F2 raises recall on young canopy (max NDVI < 0.30) from 0.42 to 0.56, but false positives rise from 14,434 to 17,171 pixels.
   - F1 cuts false positives from 14,434 to 11,102 pixels, but young-canopy recall falls to 0.36.
   - F1b (all negatives pasture or crop) lifts recall overall to 0.856 but adds about 14,000 false positives.
   [obs]

## Why the pasture design was weak
Pasture and temporary crops already make up 82% of the Alqueva non-target pixels, so setting them to 50% of negatives lowers their share. This was found before scoring and is recorded as a deviation. F1b tested the opposite direction, and it was worse on every set. A pasture fix needs a different signal (for example the NDVI greening pattern of pasture), not more pasture negatives. [interpretation]

## Error causes (observation-derived, separate from the fixes)
- Box 2: M1 misses young canopy (recall 0.37 at NDVI 2025 < 0.30 against 0.97 at ≥ 0.50). 76% of false positives are COS pasture or annual crops; forest is 8%. Orchard recall is 0.82 for olives and 0.84 for fruit trees.
- California: most false positives are CDL grass and pasture, wetlands and developed open space. Most misses are almonds, pistachios, grapes and walnuts, and about half of misses are on field edges at 10 m.
- Ribatejo: all misses are COS permanent crops. Causes: NDVI decline (5,699 px), small change (3,157), gain not flagged (3,352), field edge (2,361), young canopy only 235. False positives: temporary crops 5,371 (58%), forest 1,855 (20%), greening 3,952 (by d_pub).

## Limits and deviations
- The two fixes were chosen after looking at errors on the same test sets. A pass would be a post-hoc design, not independent validation. The result stands either way.
- Bootstrap uses patch-filtered flags per block, not re-filtered per resample.
- Intervals use 98.3% (Bonferroni 0.05/3) instead of Holm. This is at least as strict.
- The "young canopy" proxy is the 2018-2025 maximum annual NDVI < 0.30. It is not a planting year, so it is a proxy for young or sparse canopy only.
- The neural nets were not retrained for this round; T62 covers LightGBM only.
- Ribatejo error causes use the same proxies as box 2 and California; the cause shares are descriptive, not tested.

## Commands
```
python3 err_box2.py  ;  python3 err_ca.py  ;  python3 err_ribatejo.py
python3 t62_fix.py   ;  python3 t62_score.py  ;  python3 t62_mech.py
```
Run with `PYTHONPATH` pointing to the local package folder (lightgbm 4.7.0, scipy, rasterio, pystac-client), and `/tmp/nn` linked to the T52b scripts and fetched band folders.
