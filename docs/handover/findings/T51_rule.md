# T51 rule: the frozen T45 model (M1) applied unchanged outside Portugal (written before any T51 label or image outside Portugal was read)

Written: 2026-12-20 ~17:50 UTC. Repo commit for the pipeline functions: 8280ef033b0c95391578a110bb89f0f680596de6.
Nothing below changes after the first USDA Cropland Data Layer (CDL) pixel is read. Any later change goes in T51_result.md under "Deviations".

What I knew when writing this: T45 (M1 box 2 transfer, COS F1 0.888, OSM F1 0.783; importance led by the 2018-2025 NDVI slope and the May-to-August 2025 amplitude), T47 (M1 run on a large Alentejo window), T39 (P2 rule). I have not looked at any CDL map, Sentinel-2 scene or statistic for the region below. The person hopes for F1 or accuracy near 0.92; that is reported as yes or no, never tuned toward.

## Question
Does M1, trained only on the Alqueva box in Portugal, find new tree and vine crops planted between 2018 and 2025 in a different dry, irrigated region on another continent, with no retraining, no threshold change and no local labels used for any choice?

## Region
- Primary and only region in this run: San Joaquin Valley, California, USA (hot-summer Mediterranean / semi-arid, irrigated, large almond, pistachio and walnut expansion). Labels: USDA NASS Cropland Data Layer, 30 m, public domain.
- Andalusia (SIGPAC / EuroCrops) is not part of this run: EuroCrops holds single years, and no two-date (2018 and 2025) public parcel-use layer was reachable from this environment when this rule was written. It is listed as follow-up, not as a silent omission.

## Frozen model
- M1 exactly as in T45's box-2 transfer: LightGBM, T45_rule.md hyper-parameters, trained on all of Alqueva D with COS 2025 permanent crop as target, 200,000 pixels, numpy default_rng(45). Rebuilt with T51_scripts/t51_freeze.py, saved as T51_data/T51_M1_frozen_lgbm.txt.
- Check done before this rule was written: its box-2 probabilities match T45_masks.npz box2_prob_M1 (max difference 1/1000 in 4 of 1,018,080 pixels, float rounding). sha256 e0aec65f645b9006d046130bf136233acb37c52d0d5e603f7e3823d9ac2939ad.
- Decision threshold p > 0.5. Features: the 44 T45 F1 features, code copied unchanged (T51_scripts/t51_common.py).

## Box selection (labels only, before any Sentinel-2 read)
1. Candidate cells: lon -121.30 + 0.114 i, lat 35.00 + 0.090 j (cell = 0.114 deg x 0.090 deg, about 10 x 10 km), for every cell fully inside lon -121.30 to -118.70, lat 35.00 to 37.80.
2. CDL classes (2018 map unless stated):
   - perennial tree/vine (P): 66 cherries, 67 peaches, 68 apples, 69 grapes, 71 other tree crops, 72 citrus, 74 pecans, 75 almonds, 76 walnuts, 77 pears, 204 pistachios, 210 prunes, 211 olives, 212 oranges, 215 avocados, 217 pomegranates, 218 nectarines, 220 plums, 223 apricots.
   - water (Wt): 83, 111. Agriculture (Ag): codes 1-61, 66-77, 204-254.
3. Per cell, on CDL pixels whose centre is inside the cell: D30 = not P in 2018 and not Wt in 2018. Eligible if Ag share in 2018 >= 0.60 and share of D30 that is P in 2025 >= 0.05.
4. Order the eligible cells by a random permutation (numpy default_rng(51)). Walk the list; a cell is kept if Sentinel-2 passes the scene rule below for all 9 layers; otherwise it is skipped and reported. Stop at 4 kept boxes. Cells that share an edge or corner with an already kept box are skipped (to keep the boxes apart).
5. If CDL 2025 is not published, the target year becomes 2024 (Sentinel-2 features stay 2018-2025), and this is reported.

## Sentinel-2 scene rule (per box, T20-style)
1. Earth Search v1, sentinel-2-l2a. Tile: among MGRS tiles of items intersecting the box, the tile whose 10 m grid contains the whole box (repo reference_grid, not clipped) and whose footprint centre is nearest the box centre. All relative orbits of that tile are allowed (T20 fixed one orbit; here the tile is fixed instead).
2. One acquisition with several items: keep the highest processing baseline, then the higher item version.
3. Annual layers ann2018 to ann2025: window 25 July to 5 September; filter A = cloud < 1 % and box valid share (SCL 4, 5, 6) >= 0.95; pick closest to 15 August, tie = earlier; else filter B = cloud < 10 %, same; else the box fails.
4. Published pair: pub2018 = ann2018 and pub2025 = ann2025 (there is no published run here, so d_pub equals the 2025 annual gain). May layer may2025: window 1 May to 15 June 2025, same filters, closest to 23 May.
5. Reflectance and SCL read with repo functions (fetch_items, item_metadata, reference_grid, load_observation) exactly as T45_scripts/t45_fetch.py.

## Domain and labels (10 m Sentinel-2 grid)
- CDL resampled from EPSG:5070 30 m to the box's 10 m UTM grid by nearest neighbour.
- D = jointly valid on the pair, not P in CDL 2018, not Wt in CDL 2018 (same definition as T45 D with CDL in place of COS).
- Primary target: P in CDL 2025 inside D ("new tree or vine crop").
- Secondary target (scoring only, label-noise check): D' = D and not P in CDL 2017; target' = P in both CDL 2024 and CDL 2025; pixels of D' that are P in only one of 2024/2025 are left out of this score.

## Post-processing (every option, as T45)
Flag only where jointly valid, never SCL water on either pair date, then 8-connected patches >= 100 px (1 ha), repo keep_patches_ge, on the whole box.

## Comparators (same pixels, same post-processing)
- B012: d_pub > 0.12; B030: d_pub > 0.30; P2: gain 2024 > 0.08 and gain 2025 > 0.08 (T39). All transferred unchanged.
- Majority class ("nothing is new") for accuracy.

## Scores
1. Pooled over the 4 boxes and per box, on D: precision, recall, F1, accuracy, balanced accuracy, majority-class accuracy; AUC and average precision of the M1 probability (before post-processing).
2. 1 km block bootstrap (100 x 100 px blocks, all boxes pooled, blocks with any D pixel), 1,000 replicates, seed 51: 95 % intervals for F1, accuracy, F1(M1) - F1(B012), F1(M1) - F1(P2).
3. Paired 1 km block sign-flip test, M1 vs B012, statistic = correct pixels gained, 10,000 flips, seed 51, one-sided. Smallest p = 1/10,001. Neighbouring blocks are not independent, so this p is optimistic; the interval in 2 is the main statement.
4. Recall of M1 by CDL 2025 crop: almonds, pistachios, walnuts, grapes, citrus/oranges, other P.
5. False-flag shares: CDL non-P agriculture in both 2018 and 2025 inside D; P in both 2018 and 2025 (outside D, all valid pixels).
6. Secondary target scores (P/R/F1/accuracy, pooled).

## Decision rule (fixed here)
- "Transfers" if, pooled against the primary target: the lower end of the 95 % interval of F1(M1) is >= 0.70, the intervals of F1(M1) - F1(B012) and F1(M1) - F1(P2) are above 0, and M1 has a higher F1 than B012 in at least 3 of the 4 boxes.
- "Partial" if M1 beats B012 and P2 (both intervals above 0) but the F1 lower end is < 0.70.
- "Does not transfer" otherwise.
- Why 0.70: about the lower end of M1's box-2 F1 against OSM (0.707), the most independent label score in Portugal.
- F1 >= 0.92 and accuracy >= 0.92: plain yes or no, not part of the decision.
- Whatever the outcome, it is reported, including a failure. Any analysis added after the first score is labelled exploratory.

## Compute
CDL clips are fetched by a GitHub Actions job on branch claude/project-thread-l9fj8j of Hostilian/tesis (this environment cannot reach the NASS server); the job also runs the box-selection step 1-3 and writes the eligible list. Sentinel-2 reads, the model and scoring run here.
