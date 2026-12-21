# T57 rule: the frozen M1 applied unchanged to other irrigated areas in Portugal (written before any COS read for these windows, any Sentinel-2 read, or any score)

Written: 2026-12-21 (thread session for uE). Pipeline functions: repo commit 8280ef033b0c95391578a110bb89f0f680596de6 (same as T10 and T51).
Nothing below changes after the first COS or Sentinel-2 pixel for the new boxes is read. Any later change goes in T57_result.md under "Deviations".

What I knew when writing this: T45 (M1 trained on Alqueva only, COS 2025 permanent crop as target, box-2 F1 0.888 vs COS), T10 (box-selection rule and second Alqueva-style box), T51 (M1 in California, outcome "Partial"), T47 (M1 over a 2,977 km2 Alentejo window). I have not read COS or Sentinel-2 for any window below. The paper's claim is about irrigated farmland like the training area; COS does not map irrigation, so this test checks permanent-crop change in irrigated-type lowlands, not irrigation itself.

## Question
Does M1, trained only on the Alqueva box, find new permanent crops (COS 2018 to 2025) in other Portuguese lowland farming areas that are known for irrigated orchards and vines (Mira, Sado valley, Ribatejo, Algarve), with no retraining, no threshold change and no local labels used for any choice? Every number is scored against COS 2018 and COS 2025 next to the same threshold baselines as T51.

## Regions (chosen from public geography before any label was read)
Windows in lon/lat (WGS84). A candidate box must lie fully inside its window.
- R1 Mira (Odemira, Mira valley irrigation): lon -8.75 to -8.45, lat 37.45 to 37.85
- R2 Sado valley (Alcacer do Sal, Santiago do Cacem): lon -8.75 to -8.45, lat 38.00 to 38.35
- R3 Ribatejo (Tejo valley, Santarem to Almeirim): lon -8.85 to -8.45, lat 38.95 to 39.35
- R4 Algarve (Silves to Portimao lowlands): lon -8.60 to -8.20, lat 37.10 to 37.40
The Alqueva box and its 8 grid neighbours are excluded (T10 step 2c). Windows R1 to R4 do not overlap each other.

## Candidate grid
Boxes 0.114 deg lon x 0.090 deg lat (about 10 x 10 km, as Alqueva). Grid anchored at the Alqueva box lower-left corner (-8.042, 37.907): lon = -8.042 + 0.114 i, lat = 37.907 + 0.090 j, for integers i, j. Keep a candidate only if fully inside its window.

## Eligibility (COS 2018 v4 and COS 2025 v1, DGT OGC API; box area in EPSG:32629)
1. Coverage: COS polygons cover at least 99 % of the box (T10 step 3). Otherwise the box is dropped and reported.
2. Agriculture share in COS 2018 (level-1 code 2, all 2.x) at least 0.60.
3. Permanent-crop share in COS 2018 (level-4 codes starting "2.2.") between 0.10 and 0.30 inclusive (T10 step 4).
4. Target share: permanent crop in COS 2025 within D at least 0.03, where D = not permanent in COS 2018 and not water (COS 1.x water classes) in COS 2018. A box with fewer target pixels is not scored.
5. Sentinel-2 scene rule (below) passes for all layers. Boxes that fail are skipped and reported, not replaced by hand.

## Selection
Per region, among eligible boxes, pick the one whose COS 2018 permanent-crop share is closest to 0.20. Ties (equal to 4 decimals): southernmost, then westernmost. A region with no eligible box is reported as "none" and not replaced. This gives at most 4 boxes, one per region. Boxes from different regions cannot touch because the windows are separated.

## Sentinel-2 scene rule (as T51, T20-style)
1. Earth Search v1, sentinel-2-l2a. Tile: among MGRS tiles of items intersecting the box, the tile whose 10 m grid contains the whole box and whose footprint centre is nearest the box centre. All relative orbits allowed.
2. One acquisition with several items: keep the highest processing baseline, then the higher item version.
3. Annual layers ann2018 to ann2025: window 25 July to 5 September; filter A = cloud < 1 % and valid share (SCL 4, 5, 6) >= 0.95, closest to 15 August, tie = earlier; else filter B = cloud < 10 %, same; else the box fails.
4. Published pair: pub2018 = ann2018, pub2025 = ann2025 (no published change map exists for these areas; "d_pub" is the 2025 annual gain). May layer may2025: window 1 May to 15 June 2025, same filters, closest to 23 May.
5. Reflectance and SCL read with the repo functions exactly as T51_scripts/t51_fetch_s2.py.

## Frozen model
M1 exactly as T51: LightGBM file T51_data/T51_M1_frozen_lgbm.txt (sha256 e0aec65f645b9006d046130bf136233acb37c52d0d5e603f7e3823d9ac2939ad), 44 features from T51_scripts/t51_common.py, decision threshold p > 0.5. No retraining.

## Domain, target and post-processing
- Domain D (10 m grid): jointly valid on the pair, not permanent in COS 2018, not water in COS 2018. COS 30 m is resampled to the box's 10 m UTM grid by nearest neighbour (as T51 with CDL).
- Primary target: permanent crop in COS 2025 inside D.
- Flag only where jointly valid, never SCL water on either pair date, then 8-connected patches >= 100 px (1 ha), on the whole box (T51 post-processing).

## Comparators (same pixels, same post-processing, transferred unchanged)
B012: d_pub > 0.12. B030: d_pub > 0.30 (reported only). P2: gain 2024 > 0.08 and gain 2025 > 0.08 (T39). Majority class ("nothing is new") for accuracy.

## Scores
1. Pooled over boxes and per box, on D: precision, recall, F1, accuracy, balanced accuracy, majority-class accuracy; AUC and average precision of M1 probability before post-processing.
2. 1 km block bootstrap (100 x 100 px blocks, pooled, blocks with any D pixel), 1,000 replicates, seed 57: 95 % intervals for F1, accuracy, F1(M1) - F1(B012), F1(M1) - F1(P2).
3. Paired 1 km block sign-flip test, M1 vs B012, 10,000 flips, seed 57, one-sided. Optimistic because neighbouring blocks are not independent; the bootstrap interval is the main statement.
4. Recall by COS 2025 crop class (olive, vineyard, fruit orchard, other permanent) where the class is in the box.

## Decision rule (fixed here, identical to T51)
- "Transfers": pooled F1 lower end of 95 % interval >= 0.70, both delta intervals above 0, and M1 has higher F1 than B012 in at least 3 of the boxes scored.
- "Partial": M1 beats B012 and P2 (both intervals above 0), but F1 lower end < 0.70.
- "Does not transfer": otherwise.
- F1 >= 0.92 and accuracy >= 0.92: reported as plain yes or no, not part of the decision.
- Any analysis added after the first score is labelled exploratory.

## Limits stated in advance
- The labels are COS, a map, not ground truth. Agreement with COS is not agreement with orchards on the ground.
- COS does not map irrigation. A box in an irrigated area can be dryland, and the test does not separate the two.
- These are all Portuguese areas, so this is a regional test inside one country, not a second country (T51 covers California).
- Outcome, including failure, is reported whatever it is.
