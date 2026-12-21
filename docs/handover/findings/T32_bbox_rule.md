# T32 box and scene rule, Aljustrel (written before any catalogue query, COS query or imagery read)

Written: 2026-12-19, before any Sentinel-2 item, COS polygon or change result for this area was opened.
Repo commit: 8280ef033b0c95391578a110bb89f0f680596de6 (Hostilian/tesis, main).
Only inputs used to write it: the Neves-Corvo config (pipeline/case_studies/neves_corvo_mine.json) and one
public point for the mine.

## Box
1. Mine point: the coordinate on the English Wikipedia article "Aljustrel mine" (infobox), 37°52'3"N 8°9'38"W
   = 37.86750 N, -8.16056 E (WGS84). Chosen because the Neves box was centred on a public encyclopaedia/
   Mindat point in the same way; no operator or concession outline is used.
2. Box size: same as the Neves-Corvo box, 0.085 deg lon x 0.055 deg lat (Neves: -8.010..-7.925, 37.545..37.600).
3. Box = point +/- 0.0425 deg lon and +/- 0.0275 deg lat, each edge rounded to 3 decimals:
   W -8.203, S 37.840, E -8.118, N 37.895.
4. The box is not moved after seeing imagery, COS or results. If the box is not fully covered by valid data
   of the chosen scenes (step "Scenes" below), report it and stop; do not shift the box.

## Scenes (same dates and rule as Neves-Corvo)
5. Use the four Neves acquisitions: before 2018-08-18, after 2025-08-21, control 2025-08-01 / 2025-08-21
   (relative orbit 037, same datatakes).
6. Tile: 29SNB (the Neves tile, so the items are literally the same: S2A_29SNB_20180818_1_L2A,
   S2C_29SNB_20250821_0_L2A, S2C_29SNB_20250801_0_L2A) if the box lies fully inside the data footprint of all
   three items. Otherwise use the same-date items of tile 29SNC (S2A_29SNC_20180818_1_L2A, S2C_29SNC_20250821_0_L2A,
   S2C_29SNC_20250801_0_L2A, i.e. the Alqueva items), if the box lies fully inside their footprints.
   Footprint test uses only the STAC item geometry.

## Method (unchanged from Neves-Corvo)
7. Copy neves_corvo_mine.json; change only case_id (aljustrel_mine), title, description, selection_rationale,
   bbox and (if step 6 requires) the item ids. Index BSI, primary threshold control_p99, threshold grid
   0.03-0.20, min patch 1 ha, min joint-valid 0.8, SCL 4/5/6, center_delta median, water not excluded.
8. Run `run_case_study.py run`, then `verify_independent.py`, then `run_case_study.py evaluate-cos`
   (COS 2018v4 and 2025v1; mining = level-4 code 1.6.*).
9. Report: threshold, increase/decrease area, and for COS mining 2025 (1.6.x) and new mining the share flagged
   increase / decrease / not flagged, next to the published Neves figures (46.1 % / 6.7 % / 47.2 % for mining 2025).
   Report the result whether or not it agrees with Neves-Corvo. No re-tuning of threshold, box or dates.
