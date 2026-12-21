# T58 result: arm A6 (self-supervised pretraining, then fine-tune), box 2 only (21 Dec 2026)

Rule: `T58_rule.md` (written before any A6 model was trained or scored). Code: `scripts/t58_a6.py`. Scores: `out/box2_t58_scores.json`. Frozen weights and sha256: `out/`, `out/frozen_sha256.json`.

**Status: complete for the three transfer sets.** Box 2, California (four T51 boxes) and Ribatejo (T57 R3) are all scored. Verdict: no robust gain.

## Pretraining (no labels read) [obs]
- Pool: 200,000 Alqueva pixels, jointly valid, not water, finite in all 8 years (seed 58).
- Masked reconstruction: 3 of 8 annual steps masked per sample; MSE on masked values.
- Loss by epoch: 0.251, 0.194, 0.173, 0.158, 0.150, 0.143. Still falling slowly at epoch 6, so the encoder is not fully trained. The rule fixed 6 epochs, so this was not changed.
- Encoder sha256 `04c802723dcff241e1b389198543017a7c41ed7b4b8bd8091c9722ca4a3b1aaf` (file `out/a6_encoder_pretrained.pt`).

## Box 2 pixel results (same domain and target as T55 and T52b) [obs]

| Arm | Precision | Recall | F1 | F1 minus M1 | 95 % interval (1 km blocks, 1,000 reps) |
|---|---|---|---|---|---|
| M1 (frozen LightGBM) | 0.908 | 0.835 | 0.870 | 0 | - |
| A1 TempCNN, reference (seed 45, T52b recipe) | 0.905 | 0.841 | 0.872 | +0.002 | -0.010 to +0.014 |
| A6 seed 45 | 0.869 | 0.859 | 0.864 | -0.010 | -0.027 to +0.006 |
| A6 seed 46 | - | - | 0.861 | -0.008 | -0.026 to +0.007 |
| A6 seed 47 | - | - | 0.864 | -0.006 | -0.025 to +0.010 |
| **A6 mean of 3 seeds** | 0.886 | 0.851 | **0.868** | **-0.002** | **-0.019 to +0.013** |

A6 seed F1: 0.860, 0.861, 0.864 (mean 0.862, range 0.860 to 0.864). The mean-probability row is the one the decision rule uses.

M1 and A1 reproduce the earlier numbers (M1 0.870, A1 0.872), so the box 2 domain is the same as in T55 and T52b.

## Decision under the rule
- A6 does **not** beat M1 on box 2. Its F1 is 0.002 below M1, and the interval is centred on zero.
- Because "robust gain" needs a win on box 2, California and Ribatejo, the verdict is **no robust gain**. Scoring the other two sets could not change that verdict under the rule, but the numbers would still be useful for the paper. They are still to do.

## Reading [obs + interpretation]
- Pretraining did not help the transfer to box 2. The masked-reconstruction encoder and the plain TempCNN reach the same level on box 2 (0.868 against 0.872 for A1).
- The A6 precision is lower than M1 and its recall is higher. The ensemble arm in T55 (A3) gained +0.010 with the same kind of averaging, but that gain is below the +0.02 bar.

## Deviations to record
- The pretraining mask (3 of 8 steps) and the decoder (linear, 24 outputs) are the first choice. They were fixed in the rule before scoring and not tuned.
- Fine-tuned encoders were trained on the same 200k labelled sample as A1 (seed 45 draw). No box 2 score was used to pick anything.
- The A1 reference was retrained (no frozen T52b weights exist in the repo), so its numbers are reproduced, not copied.
- Band arrays were re-fetched with `T52b_neural/scripts/t45_fetch.py` (same tile, scenes and published pair as T45). Fetch logs: `/home/user/work/bands/*_fetch.json`.
- Nothing was run on GitHub Actions. All compute ran on this machine (4 cores, CPU PyTorch 2.16). Runtime: pretraining 47 s, each fine-tune about 25 s, box 2 scoring about 1 minute.

## Commands
```
python -I t58_a6.py out pretrain
python -I t58_a6.py out finetune
python -I t58_a6.py out box2
```
(Needs `/tmp/nn/scripts` (copies of `T52b_neural/scripts/nn_run.py`, `T51_scripts/t51_common.py`) and `/tmp/nn/bands` (the two band files above).)

## California (four T51 boxes, CDL 2025 target, 1 ha patch filter) [obs]
Code: `scripts/t58_ca.py` (reuses T52b `nn_ca.py` domain, target and filter). Scores: `out/ca_t58_scores.json`. Inputs regenerated on 21 Dec with the T51 scripts: CDL clips (`t51_cdl.py`, order identical to `T51_data/order.json`) and band stacks (`t51_fetch_s2.py`, same four boxes as T51: i18j12, i04j27, i16j10, i15j19).

| Arm | Pooled patch F1 | Precision | Recall | Patch F1 minus M1 (95 % interval) |
|---|---|---|---|---|
| M1 (frozen LightGBM) | 0.559 | 0.711 | 0.461 | 0 |
| A1 TempCNN reference | 0.536 | 0.743 | 0.419 | -0.024 (-0.040 to -0.009) |
| **A6 (mean of 3 seeds)** | **0.522** | 0.728 | 0.407 | **-0.037 (-0.057 to -0.017)** |
| B012 | 0.423 | 0.538 | 0.348 | -0.136 |
| P2 | 0.437 | 0.560 | 0.359 | -0.122 |

M1 reproduces the T52b California number (0.559). A6 is lower than M1 in all four boxes. Pixel F1: A6 0.518, M1 0.546. Target pooled over 484 1 km blocks, majority-class accuracy 0.779.

## Ribatejo (T57 R3 box, tile 29SND, patch F1) [obs]
Code: `scripts/t58_r3.py` (copy of T57 `t57_score.py` with A6 and A1 added; the M1 and COS steps are unchanged). COS 2018 and 2025 clipped from the DGT API for this one cell (`t57_cos_r3`). Scores: `out/r3_t58_scores.json`.

| Arm | Patch F1 | Precision | Recall | Accuracy |
|---|---|---|---|---|
| M1 (frozen LightGBM) | 0.546 | 0.609 | 0.495 | 0.967 |
| A1 TempCNN reference | 0.532 | 0.673 | 0.439 | 0.969 |
| **A6 (mean of 3 seeds)** | **0.478** | 0.498 | 0.460 | 0.960 |

M1 reproduces the T57 published number (0.546). A6 minus M1: -0.068, interval -0.129 to +0.000. Majority-class accuracy 0.960; target share in D is 4.0 %, so accuracy is not informative here.

## Final verdict under the T55 / T58 rule
- Box 2: A6 does not beat M1 (-0.002).
- California: A6 is below M1 (-0.037 patch F1).
- Ribatejo: A6 is below M1 (-0.068), so it also fails the "does not lose on Ribatejo" condition.
- **Verdict: no robust gain.** A6 does not beat the frozen M1 on any of the three transfer sets.

## Deviations (California and Ribatejo)
- Band stacks and CDL were regenerated; the T51 outputs are not stored in the repo. Scene selection was re-run and reproduced the T51 choices.
- Ribatejo COS was fetched only for the box cell (not the whole candidate window), to save time. M1 reproduces the T57 number exactly, which supports the cache being right; the T57 cache itself is not in the project folder.
- `/tmp/nn/...` paths in the copied scripts point to staged copies of the T51 and T52b scripts; the frozen weights are read from `out/` in this folder.
