# T56 result: arm A5, Sentinel-1 + Sentinel-2 fusion (TempCNN + T42 radar features) vs S2-only TempCNN and frozen M1 (21 Dec 2026)

Rule: `sentinel-handover/T55_neural_plus/T55_neural_plus_rule.md` (pre-registered before any new model was scored).
Code: `scripts/` (`t56_fetch_s1.py`, `t56_fusion.py`, `t56_score.py`; S2 bands from `T52b_neural/scripts/t45_fetch.py`; features from `T52b_neural/scripts/t51_common.py`).
Frozen models: `data/models/` (sha256 in `data/frozen_model_sha256.json`). Scores: `data/seed*_scores.json`. Logs: `logs/`.
Repo commit at run time: 8280ef0. Torch 2.16.0+cpu, LightGBM 4.7.0, numpy 2.5.5, CPU only (4 cores).

## What was run [obs]
- **Arm A5** = the TempCNN of T52b (A1) with three static inputs added: Sentinel-1 RTC change over the Jul to 15 Sep window, orbit 45 ascending, per-pixel temporal median of linear gamma0 (≥3 scenes), dVH, dVV and dXR = dVH − dVV, all in dB. The S1 values use the same method as T42 and were re-fetched for this run (`data/*_s1_stack.npz`), not read from the T42 file.
- **Arm A1** = the same TempCNN on the 44 S2 features only, trained the same way, the reference for the S1 effect.
- **M1** = frozen LightGBM (T51 file, `T51_data/T51_M1_frozen_lgbm.txt`), scored unchanged.
- Training: Alqueva only, 200,000 pixels (seed 45 sample), 6 epochs, Adam lr 1e-3, batch 1024, BCE. Seeds 45, 46, 47 for the nets (torch init and shuffle). Each net frozen after training; nothing was tuned on box 2.
- A1 was used as the base for A5, which the rule allows (A4 or A1). A4 is another arm, so it was not run here.
- Box 2 scoring domain: jointly valid on the published pair, not COS 2018 permanent crop, S1 present on both years (100% of box 2 pixels), no SCL water on either date, pixel level, no patch filter. 808,219 pixels. Target = COS 2025 permanent crop (T38 mask).
- Bootstrap: 1 km blocks (100 px), 1,000 replicates, seed 45, F1 difference.

## Box 2 scores (pixel, common domain) [obs]
| Model | Seed | Precision | Recall | F1 |
|---|---|---|---|---|
| M1 (frozen LightGBM) | - | 0.908 | 0.835 | 0.870 |
| A1 TempCNN, S2 only | 45 / 46 / 47 | 0.907 / 0.879 / 0.874 | 0.841 / 0.844 / 0.847 | 0.873 / 0.861 / 0.860 (mean 0.865) |
| A5 TempCNN + S1 | 45 / 46 / 47 | 0.871 / 0.879 / 0.876 | 0.863 / 0.849 / 0.841 | 0.867 / 0.864 / 0.858 (mean 0.863, range 0.858 to 0.867) |

Block bootstrap 95 % interval of the F1 difference, per seed:
| Comparison | Seed 45 | Seed 46 | Seed 47 |
|---|---|---|---|
| A5 − M1 | −0.024 to +0.014 | −0.030 to +0.014 | −0.040 to +0.012 |
| A5 − A1 | −0.021 to +0.007 | −0.006 to +0.011 | −0.024 to +0.018 |

## Decision under the rule
- **A5 does not beat M1.** Its mean F1 is 0.007 below M1, and every seed's interval includes zero. The rule needs +0.02 and an interval above zero.
- **S1 adds nothing measurable to the S2 TempCNN on box 2.** Mean difference A5 − A1 is −0.002, intervals include zero.
- Verdict: **no robust gain** for A5 on box 2. The rule's "robust gain" also needs California and Ribatejo, which were not scored (see below), so no result can be claimed from this arm.

## Not done, and why [obs]
- **California (four T51 boxes) and Ribatejo (T57 R3 box): not scored.** Box 2 already fails the rule's first condition, so a "robust gain" verdict cannot be reached whatever those boxes show. The S1 stacks for those boxes have not been fetched.
- **Alqueva block CV:** not run. The rule calls it a fit check only.
- **Ensemble with A5:** not run (not in the arm list).
- **Probability maps:** not kept (size); the scores are in `data/`.

## Deviations to record
- A1 is the base for A5 (rule allows A4 or A1).
- S1 input is three per-pixel dB features (dVH, dVV, dXR), as T42 defines them; no S1 time series was fed to the network.
- The T42 radar file (Alqueva only) was not reused. The S1 stacks were fetched again with the same method, and the box 2 stack is new.
- The common domain requires S1 on both years. Here that removes no pixels, so it matches the T55 domain.
