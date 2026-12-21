# T63 rule: fresh held-out boxes for one final frozen scoring of M1 (pre-registered 2026-12-21, before any box is picked, fetched or scored)

## Why
T60 and T62 tune or motivate fixes on boxes that have already been looked at (box 2, California, Alqueva). A pass there is not independent. T63 picks new boxes that nobody has used, scores the frozen LightGBM M1 (T45, Alqueva only) once on them, and then seals them.

## Frozen model
- M1 = T45 LightGBM, files and sha256 in sentinel-handover/T50_data/models/ (SHA256SUMS.txt). Not refit. Threshold 0.30 as in T45 unless T45 says otherwise (the score rule is taken from T45_rule.md unchanged).

## Box geometry
- Size 0.114 deg lon x 0.090 deg lat (about 10 km x 10 km), the same as the Alqueva and box 2 boxes.
- Candidate lattice: anchored at the Alqueva box lower-left corner (-8.042, 37.907), step 0.114 deg lon, 0.090 deg lat (same grid as T10). Lattice cells are fixed by this rule; no other positions are allowed.

## Step 1: exclusion list (computed by script, frozen with this file)
A candidate cell is excluded if it overlaps (any area, after rounding to 0.001 deg) any of:
a. every bbox quoted in any sentinel-handover file (grep of "bbox" and "lon/lat" strings), including Alqueva, its neighbours, box 2, the Ribatejo and Sado/Mira/Algarve test boxes (T57), California T51 boxes, and the T47 windows;
b. every box listed in sentinel-handover/T60_big_net/training_boxes.json, once its coordinates are fixed (until then, the region names in that file are treated as excluded: any cell whose centre lies in the named region's administrative district);
c. every Ribatejo R3 and California T51 box, and anything within 0.114 deg of a listed box (one-cell buffer).

## Step 2: eligibility (from official data only)
- Fully inside the Sentinel-2 footprint of tiles 29SNB, 29SNC, 29SND, 29SNA or 29TNE that have a complete L2A scene for 2018 and 2025 (checked by the STAC query, no imagery read beforehand).
- COS 2025 (DGT, ogcapi.dgterritorio.gov.pt collection cos2025v1; COS 2018 for the 2018 side) with, inside the cell:
  - permanent crop share (COS 2.2.x) >= 5% of land area, and
  - annual crop share (COS 2.1.1.x) >= 10% (irrigated proxy; cells with no annual crop are dropped).
- Cells with more than 30% urban or water area are dropped.

## Step 3: choice
- Rank eligible cells by permanent crop pixel count in COS 2025, descending. Ties broken by lower-left corner (lon, then lat), ascending.
- Take the top 3 cells that are at least 30 km apart from each other and are not in the same COS-defined district. If fewer than 3 qualify, use the next eligible cell; if fewer than 2 qualify, stop and report.
- Optional fourth cell (outside Portugal): not chosen by this rule. Only if the Portugal cells fail, a California county cell may be added by the same procedure using CDL 2025, and that must be written as a deviation.

## Step 4: what is scored and how
- Score M1 once on each box, with the T45 feature and label definitions. Labels: COS 2025 permanent crop (2.2.x) inside the box, with the same domain rule as T45 (joint valid & not COS 2018 perm). Report patch F1 and pixel F1 with a block bootstrap 95% interval (as T45/T50), and the pixel-level precision and recall.
- No threshold, feature, model or domain change is allowed after the first score is written. Any change is a deviation and is recorded in T63_result.md under "Deviations".
- Aspirations (accuracy about 0.92, p about 0.0001) are not success criteria.

## Step 5: sealing
- After the score is written, the boxes are sealed: their coordinates and label hashes go in T63_boxes_sealed.json with sha256. No one may tune on them. T60 and T62 may do one final frozen scoring on them, without any retraining.

## Pass / fail (fixed now)
- "Holds": box F1 within 0.10 of the Alqueva-box F1 of M1 (T45 box 2 = 0.888) and above P2 (transparent baseline) on the same box.
- "Partial": F1 between 0.40 and the holds line, or above P2 only.
- "Fails": F1 below 0.40 or below P2.

## Honest limits (written before the run)
- The COS 2025 permanent-crop label misses young or sparse canopy (T45, T50). A low F1 can be a label effect; recall is reported separately.
- Three or four boxes give a small sample. The result is a check of transfer to new irrigated ground, not a national accuracy.
