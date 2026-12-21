# T16b result: accuracy sample with an omission-buffer stratum (replaces the unlabelled T16 sample)

- **Status:** done. Sample drawn, nothing labelled. The author chose "add the strip" on 20 Dec 2026.
- **Rule:** `T16b_rule.md`, SHA-256 `36459dc4653ab5ccfd6d884342ec4552903ec97b5bd4706b6f61cab8dd7fc2dd`, written before the draw.
- **Input:** `../ndvi_mask.npz` (published Alqueva map, commit 8280ef03, SHA-256 b97d8874…ab9e). Python 3, numpy, scipy, pyproj. Seed 20261220. A second run gives a byte-identical sheet (checked).
- **Command:** `python -I scripts/T16b_make_sample.py ../ndvi_mask.npz .`

## Strata

| Stratum | Map class | Pixels | Area (ha) | Sample |
|---|---|---:|---:|---:|
| increase | increase | 226,019 | 2,260.19 | 75 |
| decrease | decrease | 37,239 | 372.39 | 75 |
| buffer (no change, ≤ 100 m from a change patch) | no change | 215,735 | 2,157.35 | 75 |
| no_change_rest | no change | 545,586 | 5,455.86 | 200 |
| **total** | | 1,024,579 | 10,245.79 | **425** |

## What the buffer buys (planning values, conjectured)

Using COS new permanent crop as a stand-in for real missed orchards (density 33% in the buffer, 10% in the rest, 17% in all no-change land), the expected 95% half-width of the adjusted increase area is about ±390 ha with the buffer design, against ±450 ha for the old 350-point design and ±400 ha if the 75 extra points had simply gone into the no-change stratum. So the precision gain over "just add points" is small. The real gain is that about 25 of the 75 buffer points are expected to be missed orchards (against about 13 in a plain design), which makes the producer's accuracy for "increase" and the description of what the map misses much better grounded. These are guesses; only the labels will tell.

## Estimator

`scripts/T16b_estimate.py` handles strata that differ from map classes (Stehman 2014). Self-test: reproduces the Olofsson 2014 worked example (OA 0.947; deforestation 21,158 ± 6,158 ha), and on a simulated population with a buffer split the increase-area estimate is unbiased (2,971 vs 2,974) with 95.0% CI coverage over 2,000 draws.

`python -I scripts/T16b_estimate.py T16b_labelling_sheet.csv T16b_answer_key_points.geojson T16b_design.json --out T16b_estimates.json`

## Files

| File | Use |
|---|---|
| `T16b_labelling_sheet.csv` | **The sheet to label** (425 rows, shuffled, no stratum column). Labelling rules: `../T16_result.md` section 5. |
| `T16b_answer_key_points.geojson` | Answer key with map stratum. Do not open while labelling. |
| `T16b_design.json` | Strata, seed, rule and file hashes. |
| `scripts/` | Generator and estimator. |

The old `../T16_labelling_sheet.csv` (350 points) is superseded and should not be labelled.

**Update 20 Dec 2026 (T50):** the paper's headline map is now the ML model, which maps new tree crop, not green-cover change. Label `T16b_labelling_sheet_v2_with_tree_crop.csv` (in this folder; byte-identical to the copy in `../T50_data/`) instead of the sheet above: same 425 points and order, plus one yes/no column for "new tree crop planted between 2018 and 2025". One pass gives labels for both maps.

Scorer for the model map, P2 and the 0.30 map: `../T50_scripts/t50_score_t16b.py` (Stehman estimators, whole box and domain D).
