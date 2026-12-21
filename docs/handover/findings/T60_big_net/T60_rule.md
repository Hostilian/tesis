# T60 rule: a larger, more varied training set for a stronger neural network (pre-registered 2026-12-21, before any training data is built, model is trained, or any score is computed)

## Question
Does a neural network trained on many labelled irrigated areas, drawn from official parcel maps, find permanent crop in areas it never saw better than (a) the frozen LightGBM M1 (T45, Alqueva only) and (b) the T59 pooled nets (Alqueva + box 2)?

Working hypothesis from T52b, T55, T56, T58 and T59: the ceiling is training-data diversity, not architecture. T60 tests that by adding areas. T59 pooled two areas and found no gain, so a null result here is the expected outcome, not a surprise, and will be reported as such.

## Targets that are NOT success criteria
- Accuracy near 0.92 and p near 0.0001 are uE's aspirations. They do not decide the verdict. No threshold, epoch count or training area is chosen to reach them.
- The verdict uses patch F1 with a bootstrap 95% interval over test patches and the seed spread, as in T52b and T59.

## Training areas (the only data used for training, model choice, epochs and flag thresholds)
- Alqueva olive area (T45 training domain), as T45/T59.
- Box 2 (T10 box), as T59. Box 2 becomes a training area in T60, so it is NOT a test set in T60.
- Additional irrigated areas: a list fixed here before fetching. Source of labels: COS 2023 or COS 2025 permanent crop (DGT) inside irrigated polygons, where irrigated polygons come from COS level-2 or the regional irrigation layer used in T19/T47. Target count: 8 further areas, each a 0.1 by 0.1 degree box, chosen as the first 8 in this order that pass the checks below: Alentejo (Mértola, Beja, Évora), Douro and Trás-os-Montes, Algarve, Baixo Mondego, Oeste, Tejo Valley (excluding the Ribatejo test box). The area list is written to `T60_big_net/training_boxes.json` BEFORE any Sentinel-2 data is fetched for them.
- Check for each training box: at least 2 000 pixels of permanent crop and 2 000 of non-permanent-crop irrigated land. Boxes failing it are dropped and the drop is logged, not replaced by a box picked after seeing scores.

## Held-out test sets (scored once, after freezing)
- Box 2 is no longer held out in T60. Its role is taken by the held-out sets below.
- California: four T51 boxes (CDL 2025 target, domain D, 1 ha patch filter), as T51/T59. Never used for training.
- Ribatejo: T57 R3 box (COS 2025, domain D, water code 9, 1 ha patch filter), as T59. Never used for training.
- Any additional new area (e.g. Andalusia) is NOT added to the test sets in T60. It is listed for a later rule.

## Arms (fixed here)
- **A0 M1 (reference)**: frozen LightGBM, T51_data/T51_M1_frozen_lgbm.txt. Not retrained.
- **A1 TempCNN, big pooled**: trained on all training areas, pixel sample of 100 000 per area with sampling seed 45. Architecture and hyper-parameters as T59 A1 (6 epochs, Adam 1e-3, batch 1024). No change after seeing scores.
- **A2 Transformer, big pooled**: as T59 A2.
- **A3 LightGBM, big pooled**: M1 features and parameters, trained on all training areas.
- **A4 Ensemble**: mean of A0 (M1 probability) and A3 (LightGBM big pooled). Fixed before scoring; this is the only ensemble.
- Seeds 45, 46, 47 for neural arms. Seed 45 for LightGBM.
- Flag threshold 0.5 for every arm, as T59. Threshold sweeps may be reported as a sensitivity table only, never used to pick the headline.

## Decision rule
- An arm **beats M1 robustly** on a test set if its mean patch F1 across seeds is higher than M1's and the 95% bootstrap interval of the difference (arm minus M1) lies above zero, and this holds on California AND Ribatejo.
- A **null result** is reported if no arm meets that rule. That is the default verdict.
- Box 2 results (now in-sample) are reported as a fit check only, with the warning that they cannot support a verdict.
- Ribatejo is one box: it can confirm or weaken a California result, not establish one alone.

## Reporting
- Full table of all arms, all seeds, both test sets, with intervals. Failed or dropped boxes listed. Seed spread shown.
- The exact fetch, training and scoring commands and their logs are saved in `T60_big_net/`. Scores are hashed.
- Written as a fact list. No sentence in the manuscript states a transfer or accuracy claim that this rule did not test.

## Compute
- Heavy steps (fetching ~9 areas, training 3 neural seeds and LightGBM) go to GitHub Actions on a `claude/` branch, never `main`. Band files are re-fetched with T52b t45_fetch.py (about 30 s per box).
