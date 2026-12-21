# T45_result: supervised new-orchard model vs the threshold rules (Alqueva spatial CV, box 2 transfer)

- **Status:** done, 20 Dec 2026 (UTC). The design was fixed in `T45_rule.md` (sha256 `cad5d7e2…bb669200`) before any feature was read. Hyper-parameters were never tuned, and the decision threshold is a fixed p > 0.5.
- **Commit:** Hostilian/tesis `8280ef033b0c95391578a110bb89f0f680596de6`, clean clone, read-only. Repo functions used: `fetch_items`, `item_metadata`, `reference_grid`, `load_observation`, `keep_patches_ge`.
- **Environment:** Python 3.13.18, numpy 2.5.5, scipy 1.18.1, rasterio 1.5.2, scikit-learn 1.10.0, lightgbm 4.7.0, shapely 2.2.0, pyproj 3.8.0 (venv, unpinned; full list in `T45_data/pip_freeze.txt`). 4 CPU cores, no GPU.
- **Commands** (work dir with `out/`):
  ```
  python -I T45_scripts/t45_fetch.py <repo> <repo>/pipeline/case_studies/alqueva_olive.json sentinel-handover/T20_data/T20_run.json out   # 32 s
  python -I T45_scripts/t45_fetch.py <repo> sentinel-handover/T10_data/alentejo_box2.json sentinel-handover/T20_data/T20_run.json out     # 32 s
  python -I -W ignore T45_scripts/t45_model.py <repo> sentinel-handover out      # 891 s (CV 625 s, transfer 245 s)
  python -I -W ignore T45_scripts/t45_compare.py <repo> sentinel-handover out    # about 40 s
  ```
  The two band stacks (69 MB each) were not copied. The fetch step rebuilds them.
- **Data:** public only. Sentinel-2 L2A (Earth Search v1, sentinel-cogs), tile 29SNC, 11 scenes: the published pair 18 Aug 2018 / 21 Aug 2025, the May 2025 seasonal scene, and the eight T20 annual August scenes 2018-2025. Labels: COS 2018 v4 / 2025 v1 (via the T34 / T38 masks) and OSM orchard/vineyard (T34 / T38 Overture snapshots, ODbL, © OpenStreetMap contributors). No cadastre, parcels or private data. Sentinel-1 was not used (T42 covers radar separately, and box 2 has no S1 stack).

Labels: **[obs]** = observation-derived result, scored against public maps. **[unv]** = interpretation, not checked.

## 1. Design (summary of T45_rule.md)

- **Task:** for every 10 m pixel that was not permanent crop or water in COS 2018 (domain D), predict whether COS 2025 maps it as permanent crop (2.2.x). That is "new permanent crop 2018-2025": new orchards, olive groves and vineyards. The models train on COS only. OSM is used for scoring only.
- **Features:** F1 = 44 per-pixel values: NDVI, NDMI and BSI for each annual August scene, annual NDVI gains, the published-pair change, the May-to-August 2025 amplitude, and summaries of the annual series (slope, std, max, years above +0.12, year of max). F2 = F1 plus 6 values for the 50 m neighbourhood.
- **Models:** M1 = LightGBM (primary), M2 = random forest, M1-ctx = LightGBM on F2. Each fit uses 200,000 random training pixels.
- **Alqueva spatial CV:** 2 km blocks, 5 folds by seeded random assignment (seed 45). Training pixels within 300 m of the test blocks are removed. Every pixel is predicted by a model that never saw its block.
- **Box 2 transfer:** the models are trained on all of Alqueva and applied unchanged to box 2 (T10, never used for any choice). A reverse run (train on box 2, test on Alqueva) is a sensitivity check.
- **Same post-processing for every option:** the pixel must be jointly valid on the published pair, it is never SCL water, and only patches of at least 1 ha are kept.
- **Uncertainty:** a 1 km block bootstrap over D (117 blocks in Alqueva, 119 in box 2), 1,000 replicates, seed 45.
- **Checks:**
  - B030 reproduces the published Alqueva increase mask (`ndvi_mask.npz` `inc`) with 0 differing pixels.
  - The pair validity reproduces `ndvi_mask.npz` `joint` with 0 differing pixels.
  - P2 (taken from T39) reproduces T39's box 2 scores exactly (COS 0.762 / 0.657 / 0.706, OSM F1 0.645).

## 2. Head-to-head, all options on the same pixels [obs]

F1 against COS 2025 and OSM on D, with 95% block-bootstrap intervals. On Alqueva the ML rows are out-of-fold. In box 2 every row is out of sample, except that 0.12 and 0.08 were tuned on Alqueva half A.

**Box 2 (out of sample for every option)**

| Option | COS P / R / F1 | COS F1 95% CI | OSM P / R / F1 | OSM F1 95% CI | Accuracy (COS) | ΔF1 vs P2, COS / OSM (95% CI) | Farmland false-flag share |
|---|---|---|---|---|---|---|---|
| Published 0.30 | 0.651 / 0.303 / 0.414 | 0.287–0.526 | 0.627 / 0.314 / 0.419 | 0.283–0.542 | 0.819 | −0.37 to −0.22 / −0.30 to −0.15 | 14.9% |
| Fine grid 0.28 (T31) | 0.687 / 0.371 / 0.482 | 0.367–0.584 | 0.655 / 0.380 / 0.481 | 0.356–0.589 | 0.832 | −0.28 to −0.17 / −0.22 to −0.11 | 15.9% |
| Exact p99 0.2776 (T31) | 0.690 / 0.377 / 0.488 | 0.374–0.588 | 0.657 / 0.387 / 0.487 | 0.362–0.594 | 0.833 | −0.28 to −0.17 / −0.22 to −0.10 | 16.0% |
| Box 2 own 0.15 | 0.747 / 0.633 / 0.685 | 0.590–0.762 | 0.670 / 0.612 / 0.640 | 0.537–0.729 | 0.878 | −0.034 to −0.007 / −0.018 to +0.008 | 18.6% |
| Tuned 0.12 (T36) | 0.725 / 0.663 / 0.692 | 0.597–0.771 | 0.645 / 0.634 / 0.639 | 0.540–0.728 | 0.876 | −0.028 to +0.003 / −0.020 to +0.010 | 19.0% |
| Two-year persistence P2 (T39) | 0.762 / 0.657 / 0.706 | 0.612–0.782 | 0.670 / 0.622 / 0.645 | 0.544–0.734 | 0.885 | (reference) | 17.5% |
| **M1 LightGBM** | **0.955 / 0.829 / 0.888** | **0.843–0.924** | **0.810 / 0.757 / 0.783** | **0.707–0.847** | **0.956** | **+0.12 to +0.25 / +0.08 to +0.20** | **3.7%** |
| M2 random forest | 0.963 / 0.830 / 0.892 | 0.844–0.930 | 0.828 / 0.768 / 0.797 | 0.720–0.859 | 0.958 | +0.12 to +0.26 / +0.09 to +0.22 | 3.7% |
| M1 + 50 m context | 0.954 / 0.830 / 0.887 | 0.839–0.927 | 0.801 / 0.750 / 0.775 | 0.698–0.841 | 0.956 | +0.13 to +0.25 / +0.08 to +0.19 | 3.8% |

Precision difference M1 − P2 in box 2: +0.10 to +0.30 (COS), +0.06 to +0.24 (OSM). Majority-class accuracy in box 2 ("nothing is new") is 0.789 (COS) and 0.804 (OSM).

**Alqueva (5-fold spatial CV; full box)**

| Option | COS P / R / F1 | COS F1 95% CI | OSM P / R / F1 | OSM F1 95% CI | Accuracy (COS) | ΔF1 vs P2, COS / OSM (95% CI) | Farmland false-flag share |
|---|---|---|---|---|---|---|---|
| Published 0.30 | 0.807 / 0.442 / 0.571 | 0.481–0.659 | 0.750 / 0.482 / 0.587 | 0.491–0.681 | 0.748 | −0.23 to −0.13 / −0.20 to −0.09 | 11.9% |
| Fine grid 0.28 | 0.809 / 0.481 / 0.603 | 0.518–0.687 | 0.751 / 0.525 / 0.618 | 0.530–0.708 | 0.760 | −0.19 to −0.11 / −0.16 to −0.06 | 12.7% |
| Exact p99 0.2776 | 0.809 / 0.486 / 0.607 | 0.524–0.690 | 0.752 / 0.530 / 0.622 | 0.534–0.711 | 0.762 | −0.19 to −0.10 / −0.15 to −0.06 | 12.8% |
| Tuned 0.12* | 0.787 / 0.714 / 0.749 | 0.679–0.815 | 0.698 / 0.744 / 0.720 | 0.645–0.791 | 0.818 | −0.028 to +0.021 / −0.035 to +0.018 | 18.9% |
| P2* | 0.827 / 0.687 / 0.751 | 0.684–0.813 | 0.736 / 0.718 / 0.727 | 0.658–0.795 | 0.827 | (reference) | 14.2% |
| **M1 LightGBM** | **0.973 / 0.894 / 0.932** | **0.901–0.954** | **0.839 / 0.905 / 0.871** | **0.830–0.905** | **0.950** | **+0.12 to +0.24 / +0.09 to +0.20** | **6.5%** |
| M2 random forest | 0.976 / 0.875 / 0.923 | 0.890–0.948 | 0.849 / 0.894 / 0.871 | 0.830–0.905 | 0.945 | +0.11 to +0.23 / +0.09 to +0.20 | 6.2% |
| M1 + 50 m context | 0.973 / 0.901 / 0.936 | 0.904–0.958 | 0.835 / 0.907 / 0.869 | 0.829–0.903 | 0.953 | +0.13 to +0.25 / +0.09 to +0.20 | 6.1% |

\* In sample on Alqueva half A, where 0.12 and 0.08 were tuned. On half B only (`T45_head_to_head.csv`, scope `halfB`), M1 scores COS F1 0.922 against P2 0.745 and 0.12 0.728, and OSM F1 0.887 against 0.720 / 0.702. Majority-class accuracy in Alqueva is 0.621 (COS) and 0.677 (OSM).

**Per fold (Alqueva, COS F1):** M1 0.945 / 0.966 / 0.941 / 0.883 / 0.914; 0.12 0.689 / 0.870 / 0.856 / 0.686 / 0.521; 0.30 0.347 / 0.662 / 0.715 / 0.571 / 0.369. M1 is ahead in every fold, and its fold-to-fold spread (0.88-0.97) is much smaller than that of the thresholds (`T45_folds.csv`).

**Reverse transfer (train on box 2, test on Alqueva):** M1 COS F1 0.876 (95% CI 0.828-0.914), OSM 0.819. ΔF1 vs 0.12 is +0.08 to +0.18 (COS) and +0.05 to +0.15 (OSM). The model also carries over in this direction, a little weaker.

## 3. Pre-registered decision [obs]

| Condition (T45_rule.md) | Result |
|---|---|
| (i) Alqueva CV: 95% CI of F1(M1) − F1(0.12) above 0, COS and OSM | yes (+0.12 to +0.25; +0.09 to +0.21) |
| (ii) Box 2 transfer: the same, COS and OSM | yes (+0.14 to +0.27; +0.09 to +0.21) |
| (iii) Farmland false-flag share not more than double that of 0.12, both boxes | yes (Alqueva 6.5% vs 18.9%; box 2 3.7% vs 19.0%) |
| **M1 beats the thresholds** | **yes** |
| F1 ≥ 0.92? | Alqueva CV vs COS: yes (0.932). Alqueva vs OSM: no (0.871). Box 2 vs COS: no (0.888). Box 2 vs OSM: no (0.783) |
| Accuracy ≥ 0.92? | Alqueva vs COS: yes (0.950). Box 2 vs COS: yes (0.956). Alqueva vs OSM: no (0.913). Box 2 vs OSM: no (0.918) |

**p-value (asked for, pre-registered as one number):** paired 1 km block sign-flip test of M1 against 0.12, statistic = correct pixels gained, 10,000 flips. p = 1/10,001 ≈ 0.0001 in Alqueva and in box 2, against both COS and OSM. That is the smallest value the test can give: no flip out of 10,000 reached the observed gain. In box 2, M1 is better in 86 blocks and worse in 8 (COS), and better in 57 and worse in 37 (OSM). Neighbouring blocks are not independent, so this p-value is optimistic. The bootstrap intervals above are the main uncertainty statement.

## 4. Orchards planted on irrigated pivot land (T40's 27 box-2 fields) [obs]

T40 showed that 27 new OSM orchards in box 2 (250.9 ha) were green irrigated summer crops in August 2018. Every one-sided "NDVI increase" rule therefore misses them or calls them decrease. Fields with at least 50% of their pixels flagged:

| Option | 27 pivot-land targets: detected / missed (< 10%) | 5 detected-new controls | 4 pre-2018 orchard controls (should be 0) |
|---|---|---|---|
| 0.30 / 0.28 / 0.2776 / 0.15 | 0 / 27 | 1-5 | 0 |
| 0.12 | 0 / 23 | 5 | 0 |
| P2 | 0 / 25 | 5 | 0 |
| **M1** | **17 / 7** | 5 | 0 |
| M2 | 19 / 6 | 5 | 0 |
| M1 + context | 12 / 8 | 5 | 0 |
| Exploratory, not pre-registered: abs(d_pub) > 0.12 | 27 / 0 | 5 | 0 |

The models were trained on a target that ignores the sign of the change, so they can learn "summer crop in 2018 → orchard in 2025" from the Alqueva examples. They find about two thirds of these fields, and no threshold rule finds any. The two-sided threshold catches all 27, but it is a poor rule overall: box 2 COS precision 0.60, farmland false flags 46% (`T45_head_to_head.csv`, option `X2_absdpub_012_exploratory`).

## 5. What the model uses [obs]

Gain-based importance of M1 trained on all of Alqueva (`T45_importance.csv`), top 5: NDVI slope 2018-2025 (32%), absolute and signed May-to-August 2025 amplitude (10% each), annual NDVI gain 2024 (5%), BSI 2024 (4%). The published-pair change d_pub contributes only 3%.

This matches T36's finding that the stable signals are "greener over the years" and "low seasonal swing". The gain over the thresholds comes from using the whole annual series and the seasonal amplitude together, non-linearly, instead of one pair of dates. The 50 m context features add nothing (F1 within ±0.01), as T36 found for texture at 10 m.

## 6. Where it still fails [obs]

- **Orchards that existed before 2018 but were not mapped as such in COS 2018 (outside D).**
  - In Alqueva, M1 flags 45.5% of the pixels that COS maps as permanent crop in both years, about the same as 0.12 (46.1%) and P2 (50.6%).
  - It flags 2 of the 51 OSM orchards mapped before 2018 (5.2% of their area), against 7 for 0.12.
  - In box 2: 14.8% of the COS both-years permanent-crop pixels, and 0 of 84 pre-2018 OSM orchards.
  - Without a planting date, an orchard planted in 2017 and still small in 2018 looks like new planting. This is the same limit as T39.
- **Vineyards (Alqueva):** 28.8% of the OSM vineyard area is flagged (0.12: 26.5%; 0.30: 0.5%). Box 2 has no OSM vineyards.
- **OSM against COS:** every option scores lower against OSM than against COS. For M1 the gap is 0.06 (Alqueva) and 0.11 (box 2). Part of the COS score is the model learning COS's own view of permanent crop. OSM is the more independent score, and the honest headline numbers are the OSM ones: 0.87 (Alqueva CV) and 0.78 (box 2).
- **Recall in box 2 is lower than in Alqueva** (0.83 against 0.89, COS). This fits box 2's pivot-land plantings, which Alqueva has fewer of [unv].

## 7. Caveats

- **The target is "permanent crop in COS 2025 on land that COS 2018 did not map as permanent crop".** COS has a 0.5 ha minimum mapping unit and its own errors. Some positives and negatives are COS mistakes, and a model that agrees with COS also agrees with its mistakes. The OSM score and the field checks are the guard against that.
- **Spatial dependence:** 2 km blocks and a 300 m buffer limit leakage, but they do not remove it. The box 2 transfer is the stronger test: a different 10 × 10 km area, never used for training or for any choice, where the model scores 0.89 (COS) and 0.78 (OSM).
- **Two boxes in one region, one tile, one orbit, the same scenes.** Nothing here shows that the model transfers to other regions, crops or years without retraining.
- **The pixel F1 and accuracy depend on class balance.** Positives make up 38% of D in Alqueva and 21% in box 2. Accuracy is always shown next to the majority-class accuracy.
- **Single scenes:** one August scene per year and one May scene. The mixed processing baselines (02.08 in 2018) are the same as in T20.
- **No CNN or sequence network** was trained, for the reasons in the rule (10 m pixels do not resolve the rows, 8 time steps, CPU only). Given section 5 and the null context result, a CNN is not expected to add much at 10 m [unv].

## 8. Files

- `T45_rule.md`: the pre-registered design.
- `T45_data/T45_scores.json`: the pre-registered run. Every score, AUC/AP, bootstrap interval, sign-flip test, field and control counts, the decision, the fold assignment, importance and checks.
- `T45_data/T45_compare.json`, `T45_data/T45_head_to_head.csv`: the head-to-head of all options (full box and Alqueva half B), with precision and F1 differences against P2 and 0.12, plus the T40 field table.
- `T45_data/T45_folds.csv`: per-fold F1. `T45_data/T45_importance.csv`: M1 feature importance. `T45_data/T45_fields.csv`: per OSM field, the flagged share for each option.
- `T45_data/T45_masks.npz`: fold map, every option's flag mask for both boxes, and the M1 probability (×1000, uint16) for both boxes.
- `T45_data/*_fetch.json`: scene ids, baselines, offsets, hrefs and valid shares per box. `model_stdout.txt`, `pip_freeze.txt`.
- `T45_scripts/t45_fetch.py`, `t45_model.py`, `t45_compare.py`.

## Deviations, additions and failures

- **Rule timestamp:** the rule first said "~15:25 UTC". It was written at about 15:13, before the fetch had started, and I corrected the time before any feature was read. Nothing else in the rule changed.
- **Check reference:** the model script compared B030 with `T34_masks.npz` `inc` (10,067 px differ). That mask is the published patches rasterised again, not the pixel mask. Against the pixel mask (`ndvi_mask.npz` `inc`) the difference is 0. In box 2, B015 differs from `T38_box2_t015_masks.npz` `inc` by 5,362 px. That is probably the same rasterisation effect, but it was not checked further.
- **Additions after the pre-registered run (requested in the thread):** `t45_compare.py` adds the comparators 0.28 / 0.2776 (T31), P2 (T39 mask), box 2's own 0.15, the T40 pivot-land fields, precision differences against P2, and the Alqueva half-B scope. No model, feature or threshold was changed for this step. The two-sided rule abs(d_pub) > 0.12 was not in any rule. I added it after seeing T40, and it is labelled exploratory.
- There were no crashes. The model run took 891 s.
- No thesis prose was written.
