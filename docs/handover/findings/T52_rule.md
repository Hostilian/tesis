# T52 rule: the frozen T45 model (M1) applied unchanged in Andalusia, two dates (2018 and 2025)

Written: 2026-12-21, before any Andalusian Sentinel-2 scene or CORINE 2018 tile was read. Pipeline commit: 8280ef033b0c95391578a110bb89f0f680596de6 (same as T45 and T51).
Nothing below changes after the first CORINE or Sentinel-2 pixel for Andalusia is read. Changes go in T52_result.md under "Deviations".

## Question
Same as T51, in a Spanish dry irrigated region: does the frozen M1 (Portugal-trained, no retraining, no threshold change) find new permanent crop (olive, vine, orchard) planted between 2018 and 2025?

## Reference data (two dates, public)
- 2018: Copernicus CORINE Land Cover 2018 (CLC 2018), level 3 class 223 (olive groves), 222 (fruit trees and berry plantations), 221 (vineyards), 244 is not permanent. Permanent crop 2018 = codes 221, 222, 223. Source: land.copernicus.eu / EEA ArcGIS image service (image.discomap.eea.europa.eu), 100 m minimum mapping unit.
- 2025: EuroCrops Spain (ES_2023.zip in Zenodo record 14094196) is the only public Spanish parcel layer found, and it is 2023, not 2025. Decision: the target year is 2023 (the latest public Spanish parcel layer). The Sentinel-2 features stay 2018-2025 as in T45, and the 2025 scene is used only as the second date of the scene pair.
- Consequence to report: the target is "permanent crop in EuroCrops 2023 on land not permanent in CLC 2018". The 2018-to-2023 window is 5 years, not 7; this is a known difference from T51 and is stated in every table.
- Permanent crops in EuroCrops are taken from the HCAT name field (EC_hcat_n): olive, vine, fruit trees, citrus, nuts. The exact code list is written into the T52 scripts before the first pixel is read.

## Domain
- Pixels valid on the pair, not permanent in CLC 2018, not water (CLC 512, 521, 523) in 2018.

## Boxes
- Four boxes of about 10 x 10 km inside Andalusia, drawn from a grid in EPSG:4326 over the search window lon -6.00 to -3.50, lat 36.00 to 38.50 (cell 0.114 x 0.090 deg as in T51). Boxes may fall in any Andalusian province; the province of each kept box is reported.
- Eligibility: at least 60 % agriculture in CLC 2018 (codes 211-244), and at least 5 % of the domain that is permanent in EuroCrops 2023 but not in CLC 2018.
- Order: random permutation with numpy default_rng(52). Walk the list; keep the first 4 passing the scene rule (below) and not touching a kept box.

## Scene rule (as T51, ann and May layers)
Earth Search v1, one tile per box (the tile whose grid contains the whole box, nearest to the box centre), annual window 25 Jul to 5 Sep, filter A (cloud < 1 %, valid SCL 4-6 >= 0.95), else filter B (cloud < 10 %), closest to 15 August. May 2025 layer: 1 May to 15 Jun, closest to 23 May.

## Model, post-processing, comparators
Identical to T51_rule.md: M1 frozen (T51_data/T51_M1_frozen_lgbm.txt, sha e0aec65f...939ad), p > 0.5, patches >= 100 px, never SCL water. Comparators B012 (d_pub > 0.12), P2 (T39). Only the scoring target changes.

## Scores and decision
- Pooled over the four boxes: F1, precision, recall, accuracy with the majority-class accuracy next to it. 1 km block bootstrap (1,000 reps, seed 52) for F1 and dF1 vs B012 and P2. Paired sign-flip test vs B012 (10,000 flips, seed 52).
- Decision rule: same as T51, with the same thresholds (lower end of pooled F1 >= 0.70 for "transfers"; both dF1 intervals above 0 and M1 ahead of B012 in >= 3 of 4 boxes). Because the target differs (5-year window, EuroCrops labels), the result is reported next to T51, not merged with it.
- F1 >= 0.92 and accuracy >= 0.92: yes or no, not part of the decision.
- Any failure is reported as a failure.
