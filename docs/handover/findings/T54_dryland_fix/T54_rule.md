# T54 rule: pre-registered M2, a dryland-aware new-orchard model (written before any M2 model was trained or any M2 score was computed)

Written: 2026-12-21 (UTC), in the thread "Fix dryland forest false alarms". Nothing below changes after the first M2 model file is written. Any later change goes in T54_result.md under "Deviations".

## Why
T47b showed that the frozen M1 (T45, trained only on Alqueva irrigated land) flags forest and scrub in dryland window W2 (tile 29SNB): precision 0.029, 80% of false flags forest, 11% scrub. The fix is a new model trained with explicit forest and scrub negatives. It is not a threshold change, and no test area may shape its training.

## Test areas (fixed footprints; nothing in them may be used for training, negatives, thresholds or design)
- T1 box 2 (T10 box, bbox -8.384, 37.907, -8.27, 37.997; EPSG:32629 grid x 554080–564180, y 4195660–4205740).
- T2 W2 (T47b window, tile 29SNB, x 540000–590000, y 4130000–4190000).
- T3 the 2,977 km² pilot window (T47: x 560000–609780, y 4190220–4250000). Alqueva box (x 584100–594240, y 4195920–4206040) and box 2 both lie inside T3. For T3 the scored area is T3 minus the Alqueva training box minus box 2 footprints. Only that held-out part is reported.
- T4 California San Joaquin boxes (T51: i18j12, i04j27, i16j10, i15j19), unchanged.

## Training data
- Positives and Alqueva domain: exactly as M1 (T45/T51): domain D = T36 `D`, target = COS 2025 permanent crop (2.2.x) in T34_masks.npz `c25perm`. Alqueva box only.
- Alqueva sample: 200,000 pixels drawn from D with numpy default_rng(54) (M1 used seed 45).
- Negative stratum (new): 60,000 pixels where COS 2018 v4 AND COS 2025 v1 are both forest (5.1.x) or scrub (6.1), label 0. Sampled with default_rng(54) from 3 blocks of 5 × 5 km. Block choice: the candidate 5 × 5 km blocks in tile 29SNB or 29SNC, on a 5 km grid, that do not intersect T1–T4 with a 2 km buffer, and where forest-plus-scrub is at least 30% of COS 2025 land. The 3 blocks are chosen with rng(54) from the sorted candidate list. The block list is written to T54_data/negative_blocks.json before its S2 is read.
- No other training pixels: no Portuguese box 2, no W2, no T3 and no California pixels.

## Model
- M2: LightGBM with the M1 hyper-parameters (400 trees, learning rate 0.05, 31 leaves, min_child_samples 100, colsample 0.8, subsample 0.8 freq 1, lambda_l2 1.0), random_state 54, n_jobs 4. Features: the T45 F1 set (44 features, T51_common.features). Decision rule for flags: p > 0.5, same post-processing as M1 (joint valid on the published pair, SCL water excluded, 8-connected patches >= 100 px).
- M1 is scored on the same pixels with the same code for a direct comparison (the frozen file, sha256 e0aec65f…939ad).

## Scoring (after M2 is frozen)
- Scored unchanged on T1, T2, T3 (held-out part), T4 (4 boxes). No retraining, no thresholds, no feature changes.
- Pixel precision, recall, F1, accuracy, and majority-class accuracy against COS 2025 (T1, T3: COS 2025 v1; T2: COS 2025 v1 from DGT tiles; T4: USDA CDL 2025 perennial, as in T51).
- Irrigated-land cost: M1 and M2 F1 and recall on T1 (irrigated Alqueva perimeter, not used in training) and T3 held-out part. Report the change, including losses.
- Bootstrap: 1 km block bootstrap, 1,000 replicates, seed 54, 95% intervals for ΔF1 (M2 − M1) per window.
- Forest and scrub false-flag share (COS 2025 level 2) per window, as in T47b.

## Pre-set reading
- M2 is kept as the dryland candidate only if on T2 precision rises by at least 0.20 over M1 AND on T1 F1 falls by no more than 0.10 compared with M1. Otherwise M2 is reported as not fixing the problem. Thresholds are set here, not after the results.
- F1 ≥ 0.92 and accuracy ≥ 0.92 are reported as numbers only, not used as targets.

## What this rule does not do
- It does not claim M2 is correct about why flags appear (no field check).
- It makes no change to M1, T45, T47 or T51 outputs.
