# T47b result: what are the frozen M1's extra flags in dryland? (window W2, tile 29SNB)

- **Status:** done, 21 Dec 2026 (UTC). Rule: `T47b_rule.md` (sha256 `031a9c2fcc4e3f3e6175f5c495d08956f0a382b86a2023c81065420c21913fbf`), written before any T47b pixel was read.
- **Commit:** Hostilian/tesis `15194c1` (branch `claude/alentejo-orchard-run`); the model file is the T45 M1 (sha256 `e0aec65f…39ad`). Not merged.
- **Commands** (from a work dir):
  ```
  python -I -W ignore <sh>/T47b_scripts/t47b_predict.py <repo> <plan.json> work/w2                   # 698 s
  python -I <sh>/T47b_scripts/t47b_cos.py work/w2cos                                                # 93 s, DGT tiles
  python -I -W ignore <sh>/T47b_scripts/t47b_analyse.py work/w2/T47b_pred.npz work/w2cos <sh>/T47b_data
  ```
- **Labels:** [obs] = computed here from public data. [unv] = interpretation. The orthophoto reading is one AI analyst's visual reading of downscaled images, not field truth.

## 1. Window and scores [obs]

- W2 = tile 29SNB, x 540,000–590,000, y 4,130,000–4,190,000 (EPSG:32629), 3,000 km². Scored inside the Alentejo NUTS II polygon.
- D (farmland domain) = 255,838 ha.
- COS new permanent crop in D: **444 ha** (cross-check: COS 2025 permanent crop in the window is 5,546 ha, and 5,107 ha in 2018, so the net gain is of this order).

| Rule | P | R | F1 | κ | OA | OA majority | Flagged ha |
|---|---|---|---|---|---|---|---|
| M1 (frozen T45) | **0.029** | 0.265 | **0.053** | 0.050 | 0.983 | 0.998 | 4,037 |

**In dryland, the model is essentially useless as a new-orchard detector.** Of 4,037 ha flagged, 118 ha are COS new permanent crop and 3,920 ha are false flags.

## 2. What the false flags are [obs]

Share of the 3,920 ha false flags by COS 2025 level 2 (level 4 in brackets):

| COS 2025 | ha | Share |
|---|---|---|
| 5.1 Florestas (forest) | 3,141 | **80%** (eucalyptus 5.1.1.6: 2,169 ha, 55%; cork oak 5.1.1.1: 624 ha; stone pine 5.1.2.2: 322 ha) |
| 6.1 Matos (scrub) | 429 | 11% |
| 3.1 Pastagens (pasture) | 243 | 6% (improved pasture 201 ha) |
| 4.2 Silvopastoral | 61 | 2% |
| 2.1 Annual crop | 24 | 0.6% |

COS 2018 classes of the same pixels: forest 78%, scrub 11%, pasture 8%. So the flagged land was not permanent crop in 2018 either. Most of it was forest or scrub.

**Persistence:** 1,573 ha of the false flags pass the persistent-NDVI-gain test (P2 test); 2,347 ha do not.
- Median Aug 2018 NDVI: 0.19 for persistent-gain false flags (bare or scrub, low canopy); 0.50 for the others (already green forest).
- Median Aug 2025 NDVI: 0.43 and 0.41 respectively.
- So the persistent-gain false flags are mostly land that was bare or scrub in 2018 and is now forest or dense scrub. The other group is forest that was already green and is still green, and it is flagged by its *level*, not its change. Those patches are the ones most likely to be **forest regrowth or harvest-and-replant cycles** [unv].

**Largest false-flag patches (top 20, 27–108 ha each):** 17 of 20 are eucalyptus or cork/pine forest in COS 2025, and 2 are scrub (matos) and 1 more is a stand-of-trees class. The orthophoto reading (section 3) agrees with COS on most.

## 3. Orthophoto check, 20 largest false-flag patches [unv visual reading]

Sheets: `T47b_data/T47b_ortho_sheet1–4.jpg` (left DGT ortho 2018, right 2025, 25 cm, CC BY 4.0). Patch numbers and areas are in `T47b_analysis.json`, `top20_FF_patches`.

- **Mostly forest and burn/clearing cycles, not orchards.** Recurring patterns: dark forest on steep slopes in 2018 that is cut, ploughed or burned and replanted or regrown by 2025 (#1, #3, #7, #9, #11, #17, #19); dense forest in both years (#8, #15, #19).
- **Scrub or pasture turning into forest** (#10, #18, #20).
- **Terraced or ploughed land that was terraced in 2018 and still is in 2025** (#12, #13, #14, #16). The terraces look the same in both years, so these are not new planting.
- **Possible missed orchard: #20 (27.4 ha).** In 2018 it looks like open, sparsely treed ground. In 2025 it shows regular, dense rows over most of the patch. These could be young olives, young orchards or cut eucalyptus stumps, and the image resolution does not settle it. Worth a field or higher-resolution check, but not a finding. COS 2025 says stone pine forest (5.1.2.2), which argues against an orchard.
- **Count:** 0 of the 20 are clearly orchards that COS missed; 1 (#20) is a possible candidate needing verification.

## 4. What this means for the paper (Limitations)

1. M1 was trained only on irrigated Alqueva land. In dryland it flags **forest and scrub change**, which the training data never contained. That is the main reason it fails there.
2. The forest flags have a plausible physical cause: eucalyptus and cork-oak stands that are cut, burned or replanted change NDVI by the same amount as a new orchard. This is an interpretation, not checked on the ground.
3. The tile-level ratio in T47 section 12.1 (M1 flags about 2.2× COS area in 29SNB) understates the problem in this window. Here the ratio is about 9× (4,037 ha flagged vs 444 ha COS new permanent crop), because W2 has little new permanent crop in it. Use the window numbers in the paper, not the tile ratio.
4. Remedy, not done: retrain with explicit negatives for forest, scrub and pasture from dryland tiles, pre-registered, with its own held-out region. That is a new model, not a fix to M1.

## 5. Files

- `T47b_rule.md`, `T47b_result.md`.
- `T47b_scripts/`: `t47b_predict.py`, `t47b_cos.py`, `t47b_analyse.py`.
- `T47b_data/`: `T47b_analysis.json` (scores, breakdowns, top-20 patches), `T47b_ortho_sheet1–4.jpg`.
