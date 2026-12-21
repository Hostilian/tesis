# T59 rule: neural networks trained on several labelled areas, frozen, scored on held-out regions (pre-registered 2026-12-21, before any model is trained or scored)

## Question
Does a neural network trained on more than one labelled area (Alqueva + box 2) find new permanent crop in areas it never saw (California, four T51 boxes; Ribatejo, the one scored box of T57 R3) better than (a) the frozen LightGBM M1 (T45/T51, trained on Alqueva only) and (b) the same nets trained on one area only?

## Training areas (the only areas used for training, model choice and thresholds)
- Alqueva olive area: T45 / T52b training domain, COS 2025 permanent crop target, COS 2018 permanent crop excluded from training (as T52b).
- Box 2 (T10 box, -8.384,37.907,-8.27,37.997): COS 2025 permanent crop target, domain D as T45/T52b.
- Nothing from California or Ribatejo is used for training, tuning, feature choice, epochs, thresholds or domain choice.
- Box 2 was a test set in T45/T52b. In T59 it becomes a training area. Any number on box 2 from T59 is therefore an in-sample fit check, not evidence.

## Held-out test sets (scored once, after freezing)
- California: four T51 boxes, CDL 2025 target, domain D and 1 ha patch filter as T51/T52b. Pooled over the four boxes.
- Ribatejo: the one scored box of T57 R3 (lat 39.167 to 39.257, lon -8.726 to -8.612, tile 29SND), COS 2025 permanent crop target inside the T57 domain D, water = COS level-1 code 9, 1 ha patch filter.
- Ribatejo is a single box. The result for it carries that limit in the write-up.

## Inputs
- The 44 T45 features (T51_scripts/t51_common.py, unchanged), standardised with statistics from the training sample only. NaN set to 0.
- Sequence branch: the 8 annual August scenes x (NDVI, NDMI, BSI), shape (3, 8), as T52b.
- The same published-pair flags as T52b: flags only where jointly valid on the published pair and not SCL water (6) on either date. Ribatejo uses the T57 water rule (code 9) instead, because that is how T57 defined its domain.

## Arms (fixed here)
- **A0 M1 (reference)**: frozen LightGBM, T51_data/T51_M1_frozen_lgbm.txt. Trained on Alqueva only. Not retrained.
- **A1 TempCNN, pooled (main arm)**: trained on Alqueva + box 2 together.
- **A2 Transformer, pooled**: same design as A1, with the T52b transformer.
- **A3 LightGBM, pooled**: the M1 feature set and recipe, trained on Alqueva + box 2 together. Isolates the effect of pooling for a tree model.
- **A4 TempCNN, Alqueva only (single-area)**: the A1 recipe on Alqueva alone.
- **A5 TempCNN, box 2 only (single-area)**: the A1 recipe on box 2 alone.

The T52b nets were not saved, so A4 is retrained with the identical recipe. It is not the T52b file.

## Training recipe (fixed here, not tuned)
- Pooled arms (A1, A2, A3): 100,000 pixels sampled from Alqueva and 100,000 from box 2 (200,000 in total, the same size as one single-area arm).
- Single-area arms (A4, A5): 200,000 pixels sampled from one area.
- Sampling seed 45. BCE loss, Adam lr 1e-3, batch 1024, 6 epochs. No early stopping on any test set. No hyper-parameter search.
- Seeds 45, 46, 47 for each neural arm. The decision uses the mean over seeds; the range over seeds is reported.
- LightGBM arms use the M1 parameters from T45 unchanged.
- Probability > 0.5 is the flag rule for all arms. No threshold is tuned on any set.

## Metrics
- Pixel precision, recall, F1, accuracy on each test set.
- Patch F1 (1 ha filter) for California and Ribatejo. Patch F1 is the headline metric.
- 1 km block bootstrap (1,000 replicates) of the F1 difference between each arm and M1, on each test set.
- Box 2 and Alqueva scores are reported as fit checks only.
- Majority-class accuracy is reported next to accuracy in every table.

## Decision rule
- An arm "beats M1" on a test set only if its patch F1 (seed mean) is at least 0.02 above M1's AND the 95 % block-bootstrap interval of the difference is above zero.
- **Pooling helps** only if A1 beats A4 and A5 on both test sets by the same standard (F1 gap of at least 0.02 with an interval above zero). Otherwise the verdict is "no pooling gain".
- **Robust multi-region gain** only if A1 beats M1 on California AND on Ribatejo, and does not lose on either set.
- Otherwise the verdict is "no robust gain", and the result is reported as such.
- Neither a pass nor a fail on these two sets is a claim about other regions.

## Not decided here
- Accuracy around 0.92 and p around 0.0001 are targets from uE, not inputs to this rule. They will be reported as they fall, not tuned toward.
- Whether a pass changes the paper is uE's decision, not this rule's.

## Compute
- One heavy job at a time on the 4-core container (AGENTS/coordinator rule). Order: fetch, then A3 (LightGBM), then A4 and A5, then A1 and A2 with seeds, then scoring and bootstrap.
