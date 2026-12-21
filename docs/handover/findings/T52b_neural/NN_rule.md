# NN rule: TempCNN and a small transformer, trained on Alqueva only, frozen, scored unchanged on box 2 (written before any NN was trained or scored)

Written 2026-12-21 ~03:45 UTC. Inputs: the T45 44-feature set (T51_scripts/t51_common.py) plus the same bands from T45-style fetch (alqueva_olive_bands.npz, alentejo_box2_bands.npz; same tile, same scenes).

## Question
Does a neural network trained on Alqueva pixel time series, frozen, find new permanent crop on box 2 better than the frozen LightGBM M1 (T51_M1_frozen_lgbm.txt) and the single-threshold rules?

## Models (fixed here, not tuned)
- Inputs: standardised 44 features (NaN set to 0). The sequence branch gets the 8 annual scenes x (NDVI, NDMI, BSI), shape (3, 8). Scaling from the training sample only.
- TempCNN: 3 x Conv1d(64, kernel 5) + BatchNorm + ReLU (dropout 0.1), flatten, FC 128; concatenated with a 64-unit MLP on the 44 features; one output logit.
- Transformer: linear embedding of the 8 time steps to 64, learned positional embedding, 2 encoder layers (4 heads, FF 128, dropout 0.1), mean pooling; concatenated with the same 64-unit feature MLP.
- Training: 200,000 pixels sampled from the training domain (seed 45), BCE loss, Adam lr 1e-3, batch 1024, 6 epochs, torch seed 45. No early stopping on test data; no tuning on box 2.
- Decision: probability > 0.5, then flags only where jointly valid on the published pair and not SCL water (6) on either date.

## Domain and target
- Training domain D_train (Alqueva): jointly valid on the published pair and not COS 2018 permanent crop (T34 c18perm). The COS 2018 water mask is not stored in the repo masks, so it is not excluded here. This is a deviation from T45 and it applies to every method scored in this file.
- Target: COS 2025 permanent crop (T34 / T38 c25perm).
- Scoring domain = box 2 D (same definition). M1 is re-scored on this same domain, so all rows compare the same pixels.

## Scores
1. Pixel precision, recall, F1 and accuracy on box 2 D vs COS 2025 permanent crop, for TempCNN, transformer, M1 (frozen LightGBM), and d_pub > 0.12 and > 0.30 as thresholds.
2. Alqueva scores are in-sample (the nets were trained there). They are reported only as a fit check, not as evidence.
3. Decision: the nets "beat M1" only if box 2 F1 is higher than M1's by at least 0.02 and the 1 km block bootstrap 95 % interval of the difference is above 0. Otherwise "no robust gain".
4. Patch filter (1 ha) and block CV are NOT in this first pass; they are the next step and will be reported separately.
