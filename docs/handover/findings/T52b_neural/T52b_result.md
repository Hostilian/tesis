# T52b result: TempCNN and a small transformer vs the frozen M1 (partial, 21 Dec 2026)

Rule: `NN_rule.md` (written before training). Code: `scripts/`. Scores: `nn_scores.json`, `box2_boot.json`, `nn_run.log`.
Models trained on Alqueva only (200,000 pixels, seed 45), frozen, scored unchanged on box 2 (T10 box, same tile and scenes).

## Box 2 pixel scores vs COS 2025 permanent crop (domain D, no patch filter) [obs]
| Option | Precision | Recall | F1 | Accuracy |
|---|---|---|---|---|
| TempCNN | 0.905 | 0.841 | 0.872 | 0.949 |
| Transformer | 0.886 | 0.849 | 0.867 | 0.946 |
| M1 (frozen LightGBM, T51 file) | 0.908 | 0.835 | 0.870 | 0.948 |
| B030 (d_pub > 0.30) | 0.663 | 0.344 | 0.453 | 0.827 |

Block bootstrap (1 km blocks, 1,000 reps): F1 difference vs M1: TempCNN −0.010 to +0.014; transformer −0.014 to +0.008.

**Decision under the rule:** no robust gain. Both networks match M1 within about 0.01 F1, and the intervals include zero.

## Caveats [obs unless marked]
- The Alqueva scores in `nn_scores.json` are in-sample (the nets were trained there), so they are a fit check only. They are not evidence.
- Scoring here is pixel-level with no 1 ha patch filter and no block CV. Those are the next steps.
- The training domain excludes COS 2018 permanent crop but not COS 2018 water, because that mask is not stored in the repo. M1 is re-scored on the same pixels, so the comparison is fair, but these numbers are not directly comparable with the T45 table (M1 box 2 COS F1 0.888 there, with patch filter).
- The nets use the same 44 features as M1, so they add no new inputs. The transformer and TempCNN see the same annual series.

## Not done yet
- California boxes (T51 boxes, CDL labels): needs per-box fetch and CDL clip.
- Forest and scrub negatives variant (T47b: dryland false flags are 80 % forest, 11 % scrub), LightGBM and nets, scored on the T47b dryland window.
- 1 ha patch filter, Alqueva spatial block CV, and the foundation-model fine-tuning (separate thread).

## California boxes (four T51 boxes, CDL 2025 target, domain D as in T51) [obs]
Frozen models unchanged. Pooled over the four boxes (2.76 million pixels in D; majority accuracy 0.779). Patch = 1 ha filter (as T51).

| Option | Patch F1 | Patch precision | Patch recall | Patch accuracy |
|---|---|---|---|---|
| M1 (frozen LightGBM) | 0.559 | 0.711 | 0.461 | 0.840 |
| TempCNN | 0.536 | 0.743 | 0.419 | 0.840 |
| Transformer | 0.531 | 0.585 | 0.487 | 0.810 |
| B012 | 0.423 | 0.538 | 0.348 | 0.790 |
| P2 | 0.437 | 0.560 | 0.359 | 0.796 |

- M1 reproduces T51's pooled numbers (F1 0.559, B012 0.423, P2 0.437) exactly, which checks this pipeline.
- Pixel F1 bootstrap (1 km blocks, 1,000 reps) vs M1: TempCNN −0.032 to −0.003; transformer −0.050 to −0.019. Both nets are below M1 in California, and the intervals do not include zero.

## Alqueva 5-fold 2 km block CV (same folds as T45, 30-px buffer) [obs]
Domain D as above, flags on the pixel level (no patch filter).

| Option | F1 | Precision | Recall | Accuracy |
|---|---|---|---|---|
| TempCNN | 0.914 | 0.918 | 0.910 | 0.935 |
| Transformer | 0.925 | 0.937 | 0.913 | 0.944 |
| M1 (T45 out-of-fold, same pixels) | 0.924 | 0.950 | 0.898 | 0.944 |

- The first run stored M1 out-of-fold probabilities wrongly. T45 stores them as uint16 ×1000. The corrected row is above.
- Neural CV here reaches F1 ~0.92, but the fold sizes and the 0.92 target are not a test of the transfer. The Alqueva scores are block CV on the training area, not the transfer.

## Summary so far
- Box 2 (transfer): no robust gain; TempCNN and transformer each within ~0.01 F1 of M1, intervals include zero.
- California (transfer): M1 ahead of both nets, by about 0.02 to 0.03 F1 on the patch filter.
- Alqueva block CV: all three tied at F1 0.91 to 0.92.

## Not done
- Forest and scrub negatives variant (nets): waiting on T54 files (negative_blocks.json and the 60,000 negative pixels). The T54 thread has been asked.
- Patch-filter results for box 2 and the nets (pixel-only so far).
- Foundation-model fine-tuning: separate thread.

## Files added in this round
- `california/` configs, `ca_scores.json`, `nn_ca.log`, `alq_cv_scores.json`, `nn_cv.log`, `scripts/nn_ca.py`, `scripts/nn_cv.py`.
- Deviations as before: COS 2018 water is not excluded from the training domain, because the repo mask is not stored; scaling stats come from the full-Alqueva training sample.
