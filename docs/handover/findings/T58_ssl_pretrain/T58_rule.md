# T58 arm A6 rule: self-supervised pretraining, then fine-tune on Alqueva labels (written 2026-12-21, before any A6 model is trained or scored)

Takes over arm A6 from `sentinel-handover/T55_neural_plus/T55_neural_plus_rule.md`. Same transfer sets, metrics, bootstrap and decision rule as T55 and T52b. Nothing here is tuned on box 2, California or Ribatejo.

## Design (fixed here)
- **Unlabelled pool:** Alqueva pixels that are jointly valid on the published pair, not SCL water (6) on either date, and have finite values in all 8 annual scenes. No COS label is read for this step.
- **Input:** the 8 annual scenes x (NDVI, NDMI, BSI), shape (3, 8), standardised with the same mu/sd as T52b (training sample, seed 45).
- **Pretext task (masked reconstruction):** per sample, 3 of the 8 time steps are chosen at random and set to 0 (all three indices). The encoder is the TempCNN convolution stack (3 x Conv1d(64, kernel 5), BatchNorm, ReLU, dropout 0.1). A linear decoder maps the flattened encoder output to 24 values. Loss = MSE on the masked entries only.
- **Pretraining:** 200,000 pool pixels sampled (seed 58), 6 epochs, Adam lr 1e-3, batch 1024, torch seed 58. The pretrained encoder weights are saved with sha256.
- **Fine-tuning (A6):** a TempCNN as in A1, with the conv stack initialised from the pretrained encoder. The remaining layers start random. Trained on the same 200,000 labelled Alqueva pixels as A1 (domain D_train: jointly valid, not COS 2018 permanent crop; target COS 2025 permanent crop), BCE, Adam lr 1e-3, batch 1024, 6 epochs. Fine-tune seeds 45, 46, 47.
- **Freeze:** after fine-tuning, each seed's weights are saved with sha256 and not changed again.
- **Comparison baseline:** A1 TempCNN retrained with the T52b recipe (seed 45) to check reproduction, as in T55_repro. A1 is a reference, not the arm under test.

## Scoring (after freezing)
- Box 2 D (T55 domain: jointly valid, not COS 2018 permanent crop, not water), pixel level, precision/recall/F1/accuracy vs COS 2025 permanent crop.
- California, four T51 boxes (CDL 2025 target, D = joint & not CDL 2018 permanent crop & not CDL 2018 water, 1 ha patch filter for patch F1), pooled as in T52b.
- Ribatejo, T57 R3 box (tile 29SND, COS level-1 code 9.x water excluded).
- **A6 probability for a set:** the mean of the three seed probabilities, threshold 0.5. Seed-level F1 is reported as mean and range too.
- Block bootstrap (1 km blocks, 1,000 reps) of the F1 difference A6 minus M1, same M1 as T51 (frozen, unchanged).

## Decision rule (from T55, unchanged)
- A6 "beats M1" on a set only if its F1 is at least 0.02 above M1's AND the bootstrap 95 % interval of the difference is above zero.
- "Robust gain" only if A6 beats M1 on box 2 AND on California (patch F1) AND does not lose on Ribatejo.
- Otherwise the verdict is "no robust gain", stated as such.
- Alqueva scores (in-sample) are a fit check only.

## Compute and deviations
- CPU only (4 cores, 15 GB). Heavy runs stay here unless the run is too slow; a GitHub Actions run would need owner approval.
- Each run writes a manifest: command, commit, sha256 of the frozen weights.
- Deviation to record: COS 2018 water mask not stored in the repo, so the training domain excludes permanent crop only (as T52b).
