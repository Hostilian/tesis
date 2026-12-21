# T47 rule: scaled pilot of the open orchard-expansion pipeline (written before any T47 imagery or COS feature was read)

Written: 2026-12-20 ~15:45 UTC. Repo commit: 8280ef033b0c95391578a110bb89f0f680596de6.
Nothing below changes after the first T47 array is computed. Any change goes in T47_result.md under "Deviations".

What I already knew (not a blind design): T20 (annual Aug scenes 29SNC R037), T36 (Alqueva checkerboard;
d_pub > 0.12 and min(g2024,g2025) > 0.08 tuned on half A), T39 (P2 = g2024 > 0.08 and g2025 > 0.08 holds up
in box 2), T42 (S1 is a confirmation, not a detector). T45 (ML) and T46 (water) were still running.
The person hopes for accuracy around 0.92; that is reported against, never tuned toward.

## Part A: official region-wide baseline (COS)
- DGT COS 2018 v4 and COS 2025 v1 (OGC API, CC BY 4.0), features with level-2 code 2.2 (permanent crops),
  inside the Alentejo NUTS II bounding box. Keyset paging (T19). Report area by level-4 class in 2018 and
  2025, and the area that is 2.2.x in 2025 but not 2.2.x in 2018 (polygon overlay, EPSG:3763).
- This is the official, photo-interpreted answer to "how much new orchard". The satellite pilot is judged against it.

## Part B: satellite pilot window W
- W = tile 29SNC pixels x 560,000-609,780, y 4,190,220-4,250,000 (EPSG:32629), about 2,976 km2, about 30 M px.
  Chosen as the part of 29SNC that holds the western Alqueva perimeter (Beja, Ferreira, Aljustrel north,
  Cuba, Vidigueira west). Fixed by coordinates before any read.
- Scenes: the eight T20 annual rule scenes 2018-2025 exactly (T20_data/T20_run.json). NDVI via repo
  functions (item_metadata, reference_grid, load_observation, valid SCL 4/5/6).
- Domain D: valid in the 2018 and 2025 annual scenes, not COS 2018 permanent crop (2.2.x), not COS 2018 water
  (9.x), not SCL water (6) in 2018 or 2025.
- Primary rule P2 (T39, unchanged): g(2024) > 0.08 and g(2025) > 0.08, g(y) = NDVI(y) - NDVI(2018).
  Comparator C12: g(2025) > 0.12. Both: 8-connected patches >= 1 ha (repo keep_patches_ge).
- Year of establishment (P2 flags only): first year Y in 2019-2025 with g(Y) > 0.08 and g > 0.08 in every
  later year with a valid value.

## Validation
- Target: COS 2025 permanent crop (2.2.x) inside D (new permanent crop). Scores: pixel P, R, F1, overall
  accuracy (OA) on D, and OA's majority-class baseline. Areas: flagged ha vs COS new-perm ha.
- Held-out: pixels inside the Alqueva box and box 2 (where 0.08/0.12 were tuned or tested) are removed from
  every score. Everything else in W was never used for any choice.
- Uncertainty: 2 km block bootstrap (1,000 reps, seed 47) over blocks of D.
- Spatial block CV of the threshold: 10 km blocks, 5 folds (seeded permutation, seed 47); tune the single
  P2 threshold on 4 folds (grid 0.02-0.30 step 0.02, max COS F1), score on the 5th. Reports whether the
  transferred 0.08 is near the CV optimum and the CV F1.
- Spatial variation: F1 per 10 km cell (cells with >= 50 ha of COS new perm).
- OSM: scored as a secondary target only if the Overture land-use read for W finishes in reasonable time.

## Water link (observation only; m3 left to T46)
- Area flagged by year of establishment, and the median NDVI gain per cohort in 2025, to show how much of the
  new canopy is still young (not yet at full water demand).

## Decision rule (fixed now)
- "Scales": held-out COS F1 for P2 within 0.10 of box 2's 0.706, and CV-optimal threshold within 0.06 of 0.08.
- "Region-wide map is new": no peer-reviewed or official map gives year of establishment 2018-2025 at
  field scale for the region (literature check, Part 0).
