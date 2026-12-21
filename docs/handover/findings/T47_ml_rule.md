# T47 ML addendum rule: frozen T45 M1 on pilot window W (written before any M1 score on W was computed)

Written: 2026-12-20 ~17:25 UTC. Honest timing note: t47_ml.py (training the frozen model and predicting W) was
already running when this was written; no M1 output on W had been read or scored. Nothing below changes afterwards.

- Model: T45 M1 (LightGBM, T45_rule.md hyper-parameters), trained once on all of the Alqueva box exactly as in the
  T45 box-2 transfer (T36 D, COS 2025 perm target, 200,000 px, rng 45), saved as T47_M1_frozen_lgbm.txt (+ sha256).
  Features = T45 F1 set (44), copied unchanged. Layers: published pair, May 2025 seasonal, eight T20 annual scenes.
- Flag: p > 0.5, jointly valid on the published pair, not SCL water on it, 8-connected patches >= 1 ha (as T45).
- Scoring domain, target, held-out set: identical to the P2 table in T47_result.md section 4 (T47_masks.npz D,
  HO = D minus Alqueva box and box 2; target COS 2025 v1 permanent crop). P2 is re-scored on the same pixels.
- Statistics: P, R, F1, OA, majority OA, kappa; 2 km block bootstrap (1,000 reps, seed 47) of F1 and of
  F1(M1) - F1(P2) (paired, same resampled blocks); recall split by COS 2023 status; score on fields established
  by 2023 (as T47 section 5); F1 per 10 km cell (cells with >= 50 ha target); area flagged vs COS target.
- Cohorts: for M1 flags, the T47 establishment-year definition (first year with NDVI gain > 0.08 that persists);
  M1 flags without such a year are reported as "no persistent NDVI gain".
- OSM: not scored (no Overture read for W).
- No threshold, feature or hyper-parameter is changed for W.
