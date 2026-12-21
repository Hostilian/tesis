# T65 rule: seed and sample ensemble of the M1 recipe (pre-registered 21 Dec 2026, before any member is trained or scored)

## Why
T62 showed that a plain refit of M1 (same recipe, different sample draw and seeds) scores 0.015 F1 lower on box 2 and 0.028 lower on Ribatejo than the frozen M1. So M1's reported numbers partly depend on one lucky draw. This test asks whether averaging many members gives a stable number that does not depend on the draw.

## Honest limit
The recipe, the test sets and the decision rule are fixed here before scoring. The test sets were also used in T51, T57 and T62, so this is a robustness test, not a fresh validation. The sealed T63 boxes are not used in this rule and will be scored only in a later, separate step if published.

## Training data (Alqueva only, same as M1 and T62)
- Domain D = joint & not COS 2018 permanent crop, target = COS 2025 2.2.x (as M1, T45, T51).
- Features: the 44-feature T45 set (T51_common.features), no NaN fill.
- Recipe: LightGBM, objective binary, 400 trees, learning rate 0.05, 31 leaves, min_child_samples 100, colsample 0.8, subsample 0.8, subsample freq 1, lambda_l2 1.0. Positive share of each draw 0.3793 (as M1).
- Each member m draws its own sample of 200,000 pixels from D with numpy seed s_m and trains with LightGBM seed s_m. Plain random sample only (no hard-negative or young-canopy arms, those are T62).

## Members and seeds (new seeds, not used in T62)
- Primary ensemble E: N = 10 members, s_m = 100 to 109.
- Single-refit reference: each member on its own is a "single refit". The spread across the 10 members is reported.
- Ensemble probability = unweighted mean of the 10 member probabilities. Flag threshold 0.5 (same as M1). No threshold tuning.

## Test sets (frozen, no pixel from them used for sampling, thresholds or epochs)
- T1 box 2 (T10 box), COS 2025 2.2.x target, domain D = joint & not COS 2018 perm (as T52b and T62). Pixel F1.
- T2 California, four T51 boxes, CDL 2025 permanent-crop target, 1 ha patch filter (as T51, T62). Patch F1.
- T3 Ribatejo R3 (T57), COS 2025 2.2.x target, 1 ha patch filter (as T59, T62). Patch F1.
- Reference: frozen M1 (T51_M1_frozen_lgbm.txt) on the same sets, same scoring code.

## Outputs (reported regardless of verdict)
- Per set: F1, precision, recall for frozen M1, each single member (min, median, max, SD over 10), and the ensemble E.
- Block bootstrap (1 km blocks, 1,000 reps) of F1(E) minus F1(M1) per set. Report the interval; no interval is a verdict on its own.

## Decision rule (stated before scoring)
The ensemble is called "stable and matching M1" only if all hold:
1. F1(E) is at or above the median single member on all three sets.
2. |F1(E) - F1(M1)| is at most 0.010 on T1 and T3, and at most 0.020 on T2 (California has a lower F1, so a wider band).
3. The member SD of F1 is reported for all three sets. A small SD (at most 0.010 on T1 and T3) supports the claim that M1 is not a lucky draw.
If 1 or 2 fails, the verdict is "ensemble does not match M1; M1's number is not reproduced by averaging", and the result is reported as such.
If all hold, the claim is "the M1 recipe, averaged over 10 draws, reproduces M1 within the stated band".

## Not in this rule (exploratory, reported separately if run)
- TempCNN ensemble and mixed LightGBM + TempCNN ensemble. Run only after the LightGBM result is written. They are labelled exploratory and not part of the verdict above.
- Any member chosen by its test score. Members are not selected: all 10 are reported.

## Deviations
Recorded in T65_result.md under "Deviations", with the date and reason, before any further scoring.
