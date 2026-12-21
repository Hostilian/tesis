# T42 result: does Sentinel-1 backscatter change separate new orchards from annual crops and vineyards? (Alqueva)

- **Status:** done. The design was fixed in `T42_rule.md` (sha256 `9407d80a…3f56f41f`) before any radar pixel was read.
- **Commit:** `8280ef033b0c95391578a110bb89f0f680596de6` (Hostilian/tesis, clean clone). The repo was not edited.
- **Environment:** Python 3.13.18, numpy 2.5.5, rasterio 1.5.2 (GDAL 3.12.2), scikit-learn 1.10.0, pystac-client, shapely, pyproj (venv, unpinned). Run on 20 Dec 2026 (UTC).
- **Commands** (from a work dir, `out/` holds the stacks):
  ```
  python -I T36_scripts/t36_fetch.py <repo> sentinel-handover/T20_data/T20_run.json out   # 20 s, NDVI stack
  python -I T42_scripts/t42_fetch_s1.py <repo> sentinel-handover out                       # 59 s, radar stack
  python -I -W ignore T42_scripts/t42_score.py <repo> sentinel-handover out                # 32 s
  ```
  The stacks (`T36_stack.npz`, `T42_s1_stack.npz`) were not copied; the fetch scripts rebuild them.
- **Data:** Microsoft Planetary Computer `sentinel-1-rtc` (gamma0 RTC, linear power, VV and VH), relative orbit 45 ascending, every scene from 1 Jul to 15 Sep: **12 dates in 2018** (S1A + S1B) and **11 dates in 2025** (S1A + S1C). Every pixel of the grid has all 12 / 11 dates valid. Scene ids are in `T42_data/T42_s1_fetch.json`. NDVI, labels, domain and split are T36's.
- **Checks:** labels match `T34_masks.npz` with 0 differing pixels. D and A match `T36_masks.npz` with 0 differing pixels. R2 tunes to t = 0.12 on A and its mask equals T36's R2 mask with 0 differing pixels.

Labels: **[obs]** = observation-derived result (public imagery scored against public maps). **[unverified]** = interpretation, not checked.

## 1. Design (summary of T42_rule.md)

- **Radar features:** for each year and polarisation, the per-pixel temporal median of the summer scenes. dVH and dVV are the 2025 − 2018 changes in dB. dXR = dVH − dVV is the change in the cross-pol ratio. The expected direction (new orchards higher) was fixed in advance, and AUCs are never flipped.
- **Part 1, field level, half B:** OSM fields of at least 1 ha with at least half their pixels in B. The field value is the mean over the field.
  - NEW_ORCH: OSM orchard, under 50% COS 2018 permanent crop (78 fields in B).
  - YOUNG_MISSED: the NEW_ORCH fields with under 50% of their pixels flagged by the published 0.30 rule (31 in B). These are the young orchards T34/T36 are about.
  - ANNUAL: OSM farmland with at least 50% COS 2.1.x in both 2018 and 2025 (53 in B).
  - VINEYARD: OSM vineyards (19 in B).
  - Verdict: "separates" if AUC ≥ 0.70 and the field-bootstrap 95% lower bound > 0.5; "weak" if only the lower bound > 0.5.
- **Part 2, pixel rules:** T36 framework. Tuned on A against COS 2025, scored on B, then the swap. The new rules are radar only (S1: dVH; S2: dXR), an AND gate (F1), an OR rule (F2) and a logistic model on [d_pub, dVH, dVV] (F3). All are compared with R2, the T36 tuned NDVI threshold.
- **Decision rule:** (1) separation as above; (2) "adds to NDVI" needs the T36 rule on B **and** ΔF1 > 0 in the swap; (3) "recovers young orchards" needs F2 to detect at least 3 more YOUNG_MISSED fields than R2, at no more than +5 points of farmland false flags.

## 2. Part 1: field-level separation on held-out half B [obs]

AUC with the 95% field-bootstrap interval (2,000 replicates, seed 42). d_pub (the NDVI change) is the reference.

| Pair | dVH | dVV | dXR | d_pub (NDVI) |
|---|---|---|---|---|
| New orchards vs annual crops (78 / 53) | **0.754** (0.664–0.840) separates | 0.680 (0.576–0.773) weak | **0.803** (0.722–0.878) separates | 0.805 (0.717–0.889) separates |
| New orchards vs vineyards (78 / 19) | **0.771** (0.678–0.856) separates | 0.763 (0.662–0.845) separates | 0.691 (0.543–0.823) weak | 0.909 (0.847–0.962) separates |
| Young missed vs annual crops (31 / 53) | 0.576 (0.450–0.698) none | 0.503 (0.375–0.623) none | 0.687 (0.572–0.800) weak | 0.695 (0.569–0.815) weak |
| Young missed vs vineyards (31 / 19) | 0.525 (0.358–0.683) none | 0.528 (0.363–0.688) none | 0.538 (0.370–0.711) none | 0.771 (0.637–0.888) separates |
| Pre-2018 orchards vs annual (control, 22 / 53) | 0.629 (0.501–0.744) weak | 0.606 none | 0.621 none | 0.466 none |

Field medians on B (dB for radar):

| Class | dVH | dVV | dXR | d_pub |
|---|---|---|---|---|
| New orchards | 3.59 | 2.11 | 1.68 | 0.32 |
| Young missed | 0.63 | 0.07 | 1.29 | 0.23 |
| Annual crops | 0.42 | 0.31 | 0.12 | 0.02 |
| Vineyards | 1.59 | 0.20 | 0.44 | 0.08 |
| Pre-2018 orchards | 1.13 | 0.81 | 0.33 | 0.01 |

On the whole box (not held out, more fields: 170 / 65 / 96 / 54), dXR reaches "separates" for young missed vs annual crops (0.773, 0.701–0.844), but NDVI is about the same there (0.761). Every value is in `T42_data/T42_scores.json`, and the per-field values are in `T42_fields.csv`.

**Single-pair check (T04 scenes, no temporal median):** the same pattern holds at slightly lower AUCs (new vs annual: dVH 0.706, dXR 0.795; young missed vs annual: dVH 0.526, dXR 0.672). The temporal median helps dVH the most (+0.05).

## 3. Part 2: pixel rules on held-out half B [obs]

| Rule | Parameter (tuned on A) | COS P / R / F1 | ΔF1 vs R2, COS (95%) | OSM F1 | ΔF1 vs R2, OSM (95%) | Farmland false flags | New fields ≥ 50% (of 79) | Young missed ≥ 50% (of 31) | Vineyard share flagged | Pre-2018 share flagged |
|---|---|---|---|---|---|---|---|---|---|---|
| R0 (published) | 0.30 | 0.750 / 0.442 / 0.556 | −0.253 to −0.095 | 0.570 | −0.226 to −0.049 | 17.2% | 47 | 0 | 1.4% | 0.0% |
| **R2** (NDVI tuned) | 0.12 | 0.732 / 0.724 / **0.728** | reference | **0.702** | reference | 28.5% | 69 | 22 | 53.0% | 9.3% |
| S1 (dVH only) | 1.5 dB | 0.657 / 0.640 / 0.649 | −0.158 to −0.009 | 0.608 | −0.169 to −0.026 | 31.6% | 57 | 13 | 53.6% | 27.6% |
| S2 (dXR only) | 0.25 dB | 0.544 / 0.717 / 0.619 | −0.170 to −0.047 | 0.572 | −0.206 to −0.057 | 46.4% | 68 | 21 | 71.6% | 50.4% |
| F1 (AND gate) | 0.12, −2.0 dB | 0.739 / 0.712 / 0.725 | −0.015 to +0.005 | 0.700 | −0.014 to +0.006 | 27.4% | 67 | 20 | 52.9% | 9.3% |
| F2 (OR rule) | 0.16, 2.0 dB | 0.726 / 0.735 / 0.731 | −0.015 to +0.021 | 0.693 | −0.029 to +0.008 | 30.3% | 65 | 18 | 50.2% | 11.0% |
| F3 (logistic) | p* 0.35 | 0.714 / 0.757 / 0.735 | −0.013 to +0.028 | 0.688 | −0.035 to +0.003 | 31.8% | 68 | 21 | 59.4% | 12.3% |

**Swap (tune on B, score on A):** R2 t = 0.10, COS F1 0.768. F1 0.767 (−0.017 to +0.016), F2 0.775 (−0.003 to +0.019), F3 0.769 (−0.017 to +0.024). S1 0.652 and S2 0.602 stay clearly below R2. No fusion interval is above 0 against either target in either direction.

The F1 gate tuned to its loosest value (dVH > −2 dB), so it is almost inactive. The logistic weights are positive for d_pub and dVH and negative for dVV in both halves (A: +1.45, +0.84, −0.23; B: +0.95, +0.46, −0.30). That matches dXR carrying the signal.

## 4. Verdict against the pre-registered decision rule

1. **Radar separates new orchards from annual crops: yes** (dXR AUC 0.80, dVH 0.75, held out). **From vineyards: yes** on dVH (0.77). **Young orchards that the 0.30 rule misses: no.** dVH gives no separation, and dXR is only "weak" (0.69) on B, which is no better than NDVI itself (0.70).
2. **Radar adds to NDVI: no robust gain.** No fusion rule beats R2 on B with an interval above 0, and none does in the swap.
3. **Radar recovers young orchards: no.** F2 detects 18 of the 31 YOUNG_MISSED fields in B against 22 for R2, so it recovers fewer, not more.

## 5. What this shows [obs unless marked]

- Sentinel-1 sees most of the same new orchards that NDVI sees, from a physically different signal (structure and moisture, not greenness). That is **independent confirmation** that the NDVI increase in established new orchards is real structural change. It does not come from S2 scene, baseline or threshold choices.
- It does not see the young ones better. A young hedgerow at 2–4 years has little woody volume, so the VH gain is small (median 0.63 dB, close to annual crops at 0.42 dB). The cross-pol ratio still moves up (1.29 dB), but NDVI captures the same fields at least as well. Drip-irrigated soil between the rows may raise VV as well as VH, which would cancel in dXR and blur dVH [unverified].
- Radar alone is a worse flagger than NDVI at 10 m. It flags 28–50% of pre-2018 orchard area, against 9% for R2, because existing orchards grew between 2018 and 2025 and radar responds to that growth.
- The results match T36. Every additional layer tried for the young orchards (annual series, texture, row structure, now radar) is at most equal to a well-tuned single NDVI threshold. The young-orchard miss is a detection-limit problem of 10 m summer change, not a missing-feature problem.

## 6. Caveats

- **Satellites differ:** S1B and S1A in 2018, S1A and S1C in 2025. A cross-calibration offset of a few tenths of a dB would shift every pixel equally. It does not change any AUC, and tuned thresholds absorb it. The box-wide median dVH in D is +0.68 dB (T04's single pair: +1.11 dB).
- **One geometry** (orbit 45 ascending, about 18:34 UTC). Row direction relative to the look direction affects orchard backscatter. That was not tested.
- **Small held-out classes:** only 19 vineyards and 31 young-missed fields in B, so the intervals are wide. The whole-box values are reported, but they are not held out.
- **Label limits are the same as in T36:** COS is the tuning target, OSM is the independent score, and they agree at F1 0.90. OSM "orchard" mixes olive, almond and others.
- **Not computed:** the swap for Part 1. The AUCs use no tuning, so the swap only changes which fields are counted.

## 7. Files

- `T42_rule.md`: the pre-registered design.
- `T42_data/T42_scores.json`: Part 1 AUCs (B and whole box, median-stack and single-pair features), Part 2 scores, bootstrap intervals, swap, logistic coefficients, checks.
- `T42_data/T42_fields.csv`: one row per classed OSM field with its class, B share, COS shares, R0 share and all feature means.
- `T42_data/T42_masks.npz`: each Part 2 rule's flag mask (tuned on A) on the 1014 × 1012 grid.
- `T42_data/T42_radar_features.npz`: dVH, dVV (float16, dB) and scene counts per pixel.
- `T42_data/T42_s1_fetch.json`: every STAC item in both windows, the 23 used, coverage, and timings.
- `T42_scripts/t42_fetch_s1.py`, `T42_scripts/t42_score.py`.

## Deviations and failures

- No run failed, and no rule, grid or class definition was changed after the radar was read.
- The rule file's written time was corrected from "~15:20" to "~15:07 UTC" before any radar fetch. That was a typo; it is the only edit, and the hash above is after it.
- Same-day slice merging (written into the fetch script) was never used: each date had one item covering the whole grid.
- No thesis prose was written.
