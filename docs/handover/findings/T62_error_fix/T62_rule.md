# T62 rule: two targeted fixes for the frozen M1 errors, pre-registered before any retraining (21 Dec 2026)

Written after the error analysis (causes in T62_result.md, section "Error causes"; per-set JSON in out/*_error_causes.json) and before any fix model was trained or scored.
Nothing below changes after the first fix model file is written. Any change goes in T62_result.md under "Deviations".

## Honest limit on the design
The two fixes were chosen after looking at errors on box 2 and California, which are also the test sets below.
So a pass here is a post-hoc design, not an independent validation. The result should be reported as
"fixes motivated by the error analysis, tested on the same sets", and a clean test needs a new held-out box.

## Error causes that motivate the fixes [obs, from the error analysis in T62_result.md]
- Box 2 false negatives: 37% of target pixels with NDVI2025 < 0.30 are flagged (recall 0.37), against 85% and 97% for higher NDVI. Young or sparse canopy is the largest single missed group (10.8k of 28.1k FN pixels).
- Box 2 false positives: 76% are COS 2025 pasture (5.6k px, median d_pub +0.29) or annual crops (5.2k px). Forest is only 8%.
- California false positives are mostly CDL grass/pasture (176), wetlands (195) and developed open space (121, 122). California false negatives are mostly CDL almonds (75), pistachios (204), grapes (69) and walnuts (76).

## Test sets (frozen; no pixel from them is used for sampling, thresholds or epochs)
- T1 box 2 (T10 box), COS 2025 2.2.x target, domain D = joint & not COS 2018 perm (as T52b).
- T2 California, four T51 boxes, CDL 2025 permanent-crop target, domain D as T51, 1 ha patch filter.
- T3 Ribatejo R3 (T57), COS 2025 2.2.x target, domain as T59, 1 ha patch filter.

## Training (Alqueva box only; nothing from T1-T3)
- Domain D and target exactly as M1 (T45/T51): D = joint & not COS 2018 perm; target = COS 2025 2.2.x.
- Features: the 44-feature T45 set (T51_common.features), no NaN fill.
- Model: LightGBM with M1 hyper-parameters (400 trees, learning rate 0.05, 31 leaves, min_child_samples 100, colsample 0.8, subsample 0.8, subsample freq 1, lambda_l2 1.0).
- Sample size 200,000 pixels per fit. Seeds 62, 63, 64. Flag threshold 0.5 for every arm.

## Arms
- C0 control: frozen M1 (T51_M1_frozen_lgbm.txt), unchanged.
- C1 control refit: M1 recipe, plain random sample of 200,000 from D (seeds 62-64). Used only to show the refit is equivalent to M1; not a test arm.
- F1 pasture and annual-crop hard negatives: the same 200,000-pixel sample, but negatives are stratified so that COS 2025 pasture (Pastagens) and annual crops (Culturas temporárias) make up 50% of the negatives. Positives are a random draw from target pixels. Pixel class from the Alqueva COS 2025 raster (rasterised from the repo reference file).
- F2 young-canopy positives: positives with max annual NDVI 2018-2025 < 0.30 make up 30% of positives (oversampled from D); the rest is random. Negatives are random.
- F3 combined F1 and F2.

## Decision rule (primary metric: 1 ha patch F1 on T2 and T3; pixel F1 on T1, as in T52b)
An arm is a robust fix only if all three hold:
1. Its mean F1 (seeds 62-64) is higher than C0 on all three test sets.
2. The 95% block-bootstrap interval (1 km blocks, 1,000 reps) of its F1 minus C0 excludes zero on at least two of the three sets.
3. It loses no more than 0.02 F1 on any single set (guard against trading one error for another).
If no arm passes, the verdict is "no robust fix", and the errors stay as reported limitations.
Holm correction across F1, F2 and F3 is applied to the bootstrap intervals.

## Reported regardless of verdict
- Precision and recall per set, per arm.
- The FP and FN causes per arm (same causes as in T62_result.md), to show what moved.

## Deviation found before any scoring (21 Dec 2026)
- While building the F1 sample I found that COS pasture and temporary crops already make up 82% of the Alqueva non-target pixels in D (321,082 of 392,929). Setting them to 50% of negatives therefore lowers their share, which runs against the error it is meant to fix. The rule text was written without this count.
- The models for C1, F1, F2 and F3 were already trained (seeds 62-64, `T62_error_fix/models/`) when this was found. Scoring has not started. F1 is scored exactly as pre-registered, so it stays in the verdict.
- Added as an exploratory arm F1b, outside the verdict: pasture and temporary crops make up 100% of negatives. It is reported separately and labelled post hoc.
- F2 note: the Alqueva pool has 23,081 young positives (max NDVI < 0.30). The rule's 30% of positives (22,700) draws nearly the whole pool once, so F2 is "all young positives, once", not a large oversample.
- Bootstrap: 1 km blocks on the patch-filtered flags (no re-filtering inside each resample). Intervals use 98.3% (0.05/3, Bonferroni for the three arms), which is at least as strict as the Holm correction named above.
