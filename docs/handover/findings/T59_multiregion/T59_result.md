# T59 result: neural nets trained on Alqueva + box 2 together, frozen, scored on California and Ribatejo (21 Dec 2026)

Rule: `T59_rule.md` (written and frozen before any model was trained or scored). Code: `scripts/t59_run.py`. Scores: `t59_scores.json`. Log: `T59_run.log`. Fetch configs: `cfg/`.

**Decision under the rule: no robust multi-region gain, and no pooling gain under the strict rule.** The pooled nets do not beat M1 on California. On Ribatejo (one box) the pooled transformer and TempCNN land near M1, and the pooled LightGBM comes out ahead, but that is one box and was not the pre-registered headline arm.

## What was trained (training areas only: Alqueva and box 2)
- Pooled: 100,000 pixels from Alqueva and 100,000 from box 2 (sampling seed 45). Positive share 0.294.
- Single-area: 200,000 pixels from Alqueva only (positive share 0.379, same as the M1 training sample) or from box 2 only (0.211).
- Neural arms: 6 epochs, Adam 1e-3, batch 1024, seeds 45, 46, 47. LightGBM arm: M1 parameters (T45), seed 45.
- Nothing from California or Ribatejo was used for training, feature choice, epochs or thresholds. Flag threshold 0.5 for every arm.

## Test sets (held out, scored once)
- **California**: four T51 boxes, CDL 2025 permanent crop target, 1 ha patch filter. Pooled: 2.76 million pixels in D, target share 0.221, majority accuracy 0.779.
- **Ribatejo**: T57 R3 box, COS 2025 permanent crop target, 1 ha patch filter. 730,179 pixels in D, target share 0.040, majority accuracy 0.960.

M1 reproduces the earlier numbers: California patch F1 0.559 (T51, T52b), Ribatejo patch F1 0.546 (T57). These are the checks that the rebuilt inputs match.

## Patch F1 (seed mean, range over seeds in brackets)

| Arm | California | Ribatejo |
|---|---|---|
| M1 (frozen LightGBM, Alqueva only) | **0.559** | **0.546** |
| A1 TempCNN, pooled (Alqueva + box 2) | 0.543 [0.533–0.550] | 0.577 [0.564–0.601] |
| A2 Transformer, pooled | 0.549 [0.542–0.555] | 0.621 [0.615–0.633] |
| A3 LightGBM, pooled (M1 recipe) | 0.566 (seed 45 only) | 0.675 (seed 45 only) |
| A4 TempCNN, Alqueva only | 0.528 [0.507–0.542] | 0.448 [0.373–0.532] |
| A5 TempCNN, box 2 only | 0.485 [0.482–0.489] | 0.511 [0.400–0.609] |

Precision and recall at seed 45 for M1: California 0.711 / 0.461; Ribatejo 0.609 / 0.495. Pooled TempCNN, California: precision about 0.83–0.86, recall about 0.39–0.41. Pixel-level F1 follows the same ordering (table in `t59_scores.json`).

## Block bootstrap (1 km blocks, 1,000 reps), F1 difference, seed mean, 95 % interval

| Comparison | California | Ribatejo |
|---|---|---|
| A1 pooled TempCNN minus M1 | −0.016 [−0.039, +0.006] | +0.031 [−0.090, +0.155] |
| A2 pooled transformer minus M1 | −0.011 [−0.029, +0.009] | +0.075 [−0.005, +0.159] |
| A3 pooled LightGBM minus M1 | +0.007 [−0.006, +0.021] | +0.129 [+0.040, +0.222] |
| A4 Alqueva-only TempCNN minus M1 | −0.031 [−0.047, −0.016] | −0.098 [−0.154, −0.033] |
| A5 box-2-only TempCNN minus M1 | −0.074 [−0.103, −0.045] | −0.035 [−0.145, +0.063] |
| A1 pooled minus A4 (Alqueva only) | +0.015 [−0.003, +0.034] | +0.129 [+0.002, +0.271] |
| A1 pooled minus A5 (box 2 only) | +0.058 [+0.045, +0.073] | +0.066 [+0.005, +0.114] |

## Verdict under each part of the rule
- **Neural arm beats M1 on California:** no. A1 and A2 are below M1; the intervals include zero or sit below it.
- **Neural arm beats M1 on Ribatejo:** no. A1 and A2 have point gains of 0.03 and 0.08. A1 clears the 0.02 size test but its interval includes zero; A2's interval only just touches zero. Rule failed.
- **Robust multi-region gain (A1 beats M1 on both sets):** no.
- **Pooling helps (A1 beats A4 and A5 on both sets):** not met. A1 beats A5 (box-2 only) on both sets. A1 beats A4 (Alqueva only) on Ribatejo, but on California the interval [−0.003, +0.034] includes zero. Verdict: **no pooling gain**, with one partial pattern: pooling clearly beats the box-2-only net, and is better than Alqueva-only on Ribatejo.
- **Pooled LightGBM (A3, not a neural arm, so outside the rule's headline):** it beats M1 on Ribatejo (+0.13, interval above zero) and is flat on California (+0.007, interval includes zero). It does not pass both sets. Ribatejo is one box, and A3 was run with seed 45 only. Read it as a hint, not a result.

## Limits
- **Ribatejo is one box.** The seed range for the single-area nets is wide (A4 0.37 to 0.53; A5 0.40 to 0.61). Ribatejo results can move by 0.1 with the seed, so they cannot carry a claim.
- **California is four boxes** in one region (San Joaquin), with CDL labels. CDL is a map, not ground truth.
- **Targets are permanent crop, not irrigation.** Both test sets are scored against a land-cover map, the same limit as earlier results.
- **Box 2 and Alqueva in-sample fit checks were not computed in this run.** The pre-registration lists them as fit checks only. They are not evidence, and the omission does not change any verdict. Add them only if needed.
- **Pooled sampling is fixed** (seed 45 for the sample, seeds 45–47 for initialisation and batch order). Between-seed spread is reported; the sample spread is not.
- **Environment:** Python 3.13.18, torch 2.16.0 (CPU), LightGBM 4.7.0 (same as M1), scikit-learn 1.10.0, rasterio 1.5.2. The T45 pins were Python 3.12.5. The inputs are the same, but the environment is not byte-identical to T45.

## Deviations from the written rule (all disclosed, none change the decision)
1. **Ribatejo water rule.** The domain excludes COS 2018 water (code 9) and the permanent crop (2.2.*) of 2018, as in T57. Flags exclude SCL water on the published pair, as in T57. The rule's wording ("water = COS code 9") is read this way.
2. **Training-domain mask for box 2.** Box 2 uses the same definition as Alqueva: joint-valid, not COS 2018 permanent crop, and all 44 features finite. The T52b code did not require finite features for box 2 scoring, so the training domain is slightly stricter than the scoring domain.
3. **Bootstrap statistic.** Block counts are taken from patch-filtered flags. The patch filter is applied per box, so components do not cross box edges. Blocks are 1 km (100 pixels at 10 m).
4. **The pooled LightGBM arm (A3)** was run with one seed only, as the M1 recipe has no seed variation. Its numbers should not be compared as a seed mean.

## Relation to other threads
- T52b (single-area Alqueva nets, box 2 and California, no robust gain) and this T59 result agree on one point: the simple pooled tree model is not beaten by a single neural net on California.
- The result does not support a claim that a neural net transfers across regions better than M1. It does not rule out that more labelled areas would help. Only Ribatejo supports a pooling gain, and it is one box.

## Files
- `T59_rule.md` (pre-registration), `T59_result.md` (this file), `t59_scores.json`, `T59_run.log`
- `scripts/t59_run.py` (training and scoring), `scripts/make_cfg.py`, `scripts/fetch_all.sh`, `scripts/t57_cos_one.py`, `cfg/` (fetch configs and picks)
- Inputs were re-fetched in this run (T45/T52b band files were not saved in the project folder): Sentinel-2 from Earth Search through `t45_fetch.py`, CDL from CropScape (sha256 matches `T51_data/fetch.json`), COS from DGT (permanent crop and water counts match T57 for Ribatejo).
