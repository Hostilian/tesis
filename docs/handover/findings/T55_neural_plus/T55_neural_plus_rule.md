# T55 neural-plus rule (pre-registered 2026-12-21, before any new model is trained or scored)

Follows T52b (`sentinel-handover/T52b_neural/`), whose TempCNN and transformer tied the frozen LightGBM M1 on box 2 and trailed it in California.

## Question
Does any of the stronger options below beat the frozen M1 on the transfer sets, measured the same way as T52b?

## Transfer sets (scored only once, after freezing)
- Box 2 (T10 box, COS 2025 permanent crop target, domain D as T45/T52b).
- California, four T51 boxes (CDL 2025 target, patch = 1 ha filter, as T51/T52b).
- Ribatejo, the one scored box of T57 R3 (lat 39.167 to 39.257, lon -8.726 to -8.612, tile 29SND), water = COS level-1 code 9 (9.x).
- Training is Alqueva only (as T45 and T52b). No box is used for training, model choice or thresholds.

## Arms (fixed here)
- **A0 M1**: frozen LightGBM, T51 file (reference, reproduces T51/T52b numbers).
- **A1 TempCNN** and **A2 transformer**: frozen T52b models, re-scored unchanged (reference).
- **A3 Ensemble**: mean probability of M1, TempCNN and transformer, threshold 0.5. Frozen.
- **A4 Patch CNN (spatial context)**: small U-Net on 32 x 32 pixel windows of the 8 annual scenes (NDVI, NDMI, BSI) plus the T45 features as extra channels. Trained on Alqueva windows, 2 km block split held out for model selection only. Loss BCE on COS 2025 permanent crop labels, same training-domain mask as T52b. Frozen before scoring.
- **A5 Sentinel-1 + 2 fusion**: A4 or A1 with the T42 S1 RTC features (median VV/VH, Jul to mid-Sep) added. Only scored where the S1 scene exists for the box; a box without S1 is reported as not scored.
- **A6 Self-supervised pretraining**: masked-time-series pretraining on unlabelled Alqueva pixels (no labels), then A1 fine-tuned on Alqueva labels only. Frozen before scoring.

No arm is tuned on box 2, California or Ribatejo. If an arm needs a choice (epochs, width), it is fixed here: 6 epochs, Adam lr 1e-3, batch 1024, seeds 45, 46, 47 (three seeds reported as mean and range).

## Metrics
Pixel precision, recall, F1, accuracy; patch F1 (1 ha filter) for California and Ribatejo. Block bootstrap (1 km blocks, 1,000 reps) of F1 difference vs M1.

## Decision rule
- An arm "beats M1" on a set only if its F1 is at least 0.02 above M1's AND the bootstrap 95 % interval of the difference is above zero.
- "Robust gain" only if the arm beats M1 on box 2 AND on California (patch F1) AND does not lose on Ribatejo.
- Otherwise the verdict is "no robust gain", stated as such, whatever the numbers look like.
- Alqueva block-CV scores are reported as a fit check only.

## Compute and reproducibility
- Sandbox: 4 CPU cores, 15 GB RAM, no GPU. Torch CPU install started 21 Dec (download.pytorch.org is allowed).
- Band arrays from T52b (`/tmp/nn/bands/`) are gone; they are re-fetched with `T52b_neural/scripts/t45_fetch.py` (same tile, same published pair, same scenes).
- Heavy runs (A4, A6) may go to GitHub Actions; this needs owner approval because it means pushing a branch.
- Each run writes a manifest with the command, commit and sha256 of the frozen model file.

## Deviations to record
- COS 2018 water mask still not stored in the repo, so training domain excludes permanent crop only (as T52b).
