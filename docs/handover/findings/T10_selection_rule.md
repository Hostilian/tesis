# T10 selection rule (written before any run)

Written: 2026-12-19 ~20:05 UTC, before any COS query, imagery read or pipeline run for the new box.
Repository commit at time of writing: 8280ef033b0c95391578a110bb89f0f680596de6

Inputs allowed: box geometry, the public Sentinel-2 tile footprint of 29SNC, and DGT COS2018v4 only.
Not used: any change result, the Alqueva screening file (screening_29SNC.json), COS2025, farm or parcel outlines.

1. Candidate grid. Lat/lon boxes the same size as the Alqueva box (0.114 deg lon x 0.090 deg lat,
   about 10 km x 10 km), on a grid anchored at the Alqueva box lower-left corner (-8.042, 37.907),
   stepping 0.114 deg in longitude and 0.090 deg in latitude.
2. Keep a candidate only if
   a. it lies fully inside the data footprint of S2C_29SNC_20250821_0_L2A (so the same two scenes
      as Alqueva cover it and dates/orbit/processing are held fixed);
   b. its west edge is at or east of -8.45 deg (keeps the box clear of the Atlantic coast and of the
      Setubal-peninsula municipalities that are not in NUTS II Alentejo);
   c. it is not the Alqueva box and not one of its 8 grid neighbours (at least one full box between them).
3. For each remaining candidate, compute from COS2018v4 (OGC API, collection cos2018v4) the share of the
   box area (in EPSG:32629) mapped as permanent crop (level-4 code starting "2.2.").
   Drop candidates where COS polygons cover less than 99 % of the box.
4. Keep candidates with permanent-crop share between 0.10 and 0.30 inclusive.
5. Pick the one whose share is closest to 0.20. Ties (equal to 4 decimals): southernmost, then westernmost.
6. Run the unchanged pipeline on it: same items, index, thresholds, SCL classes, min patch and other
   settings as pipeline/case_studies/alqueva_olive.json; only case_id, title, description,
   selection_rationale and bbox change. Then run evaluate-cos.
7. Report the result whether or not it agrees with Alqueva. If no candidate passes step 4, report that
   and stop rather than change the rule.
