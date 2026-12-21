# T64 rule: dense Sentinel-2 time series for young orchards, pre-registered before any scoring (21 Dec 2026, 12:09 UTC)

Written after the error analysis (T62_error_fix/) and before any T64 model is trained or scored.
Nothing below changes after the first T64 model file is written. Any change goes in T64_result.md under "Deviations".

## Why this test exists [obs, from T62_error_fix/T62_rule.md]
- M1 (frozen LightGBM, Alqueva only) flags 37% of target pixels with NDVI 2025 < 0.30 on box 2 (recall 0.37). Young or sparse canopies are the largest missed group.
- T62 tests young-canopy positives with the snapshot feature set. T64 tests a different lever: a dense time series (every clear 2024-2025 Sentinel-2 date) fed to a temporal neural net. Phenology and row texture are the signal it is meant to pick up.

## Honest limits on the design
- Box 2 and the four California boxes were already used in T51, T56, T59 and T62. They are not sealed. They are reported for comparability only.
- The sealed test is the T63 fresh held-out boxes. They were not published when this rule was written. No T64 model may be scored on them until T63 is published, and the T63 box list is frozen at that point.
- Pass/fail is decided on T63 only. Box 2 and California can support a claim of comparability, not an independent validation.

## Target and domain (as M1, T45/T51)
- Domain D = joint and not COS 2018 permanent crop, same as T45/T51.
- Target = COS 2025 class 2.2.x (fruit and berry plantations, olive groves, vineyards).
- For California and T63 boxes the target is CDL 2025 permanent crop, as in T51, unless T63 says otherwise.
- Young canopy = pixels with NDVI 2025 < 0.30 (the T62 definition). Pixel NDVI is taken from the annual maximum composite, not one date.

## Input data
- Sentinel-2 L2A, all clear dates 2024-01-01 to 2025-12-31 (cloud mask from the scene's SCL band; keep scenes with SCL-cloud fraction under 20% over the pixel; no gap filling).
- Bands: B2, B3, B4, B5, B6, B7, B8, B8A, B11, B12, plus NDVI, NDWI and NDMI per date.
- Phenology summary features per pixel: date and value of the NDVI peak, amplitude, and the 2024 and 2025 seasonal means.
- Row-structure texture from the 10 m bands (B4 and B8 contrast and entropy in a 5x5 window, on the summer composite). Texture is only computed, not tuned.
- Reflectance is read from Microsoft Planetary Computer (earth-search is an alternative source for the same scenes; state which one was used).

## Model
- Primary: TempCNN (1D CNN over the date axis, 3 conv blocks of 64 filters, kernel 5, dropout 0.2, Adam, lr 1e-3, 30 epochs, batch 512).
- Comparator: the frozen M1 LightGBM, unchanged (T51_M1_frozen_lgbm.txt).
- Comparator 2: the T62 F2 arm (young-canopy oversampling on snapshot features), if T62 has a result when T64 is scored.
- Seeds 64, 65, 66. Threshold 0.5 for every arm. No threshold search.
- Training data: Alqueva box only (the same training box as M1). Sample size 200,000 pixels per seed, stratified 50/50 between young and mature canopy in D, so the young class is not starved.

## Primary metric (decided now)
- Recall on young canopies (NDVI 2025 < 0.30) on the T63 sealed boxes, pooled over boxes, mean over the three seeds.
- Report with a block bootstrap CI over 1 km blocks (1,000 resamples).
- Secondary: 1 ha patch F1 on the T63 boxes; pixel F1 and accuracy on all target pixels; the same metrics on box 2 and California, labelled "not sealed".

## Decision rule
- "Robust gain": TempCNN young-canopy recall on T63 is higher than M1 recall by at least 0.05, and the bootstrap CI of the difference excludes 0, and the gain holds on at least 2 of the 3 seeds.
- "No robust gain": any other result. This is the default.
- A result that is a gain on box 2 or California only does not count as a gain. It goes in the result as "not sealed; no claim".

## Outputs
- sentinel-handover/T64_young_orchards/T64_result.md, t64_scores.json, scripts/, and a run log with the exact command and the git commit of the code.
- No figure of a T63 result is made before scoring is done.
- All numbers stay labelled as observation-derived results. No accuracy or p-value target from the project aims is used as a tuning target. The 0.92 accuracy and 0.0001 p-value goals are aspirations, not thresholds.
