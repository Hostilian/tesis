# T56 rule: the frozen M1 applied unchanged in southern France (written before any RPG parcel or any France Sentinel-2 pixel was read)

Written: 2026-12-21 (UTC). Companion to T51_rule.md (California). Reported next to California and Andalusia, never merged with them.
Nothing below changes after the first RPG parcel or Sentinel-2 pixel is read. Any later change goes in T56_result.md under "Deviations".

## Question
Does M1, trained only on the Alqueva box in Portugal (T45, unchanged, same model file as T51), find new orchard, olive and vineyard parcels planted between 2018 and the latest RPG year in irrigated Mediterranean farmland in southern France, with no retraining, no threshold change and no local labels used for any choice?

## Region
- Candidate area: Occitanie and Provence-Alpes-Côte d'Azur, irrigated Mediterranean plains only (lower Durance, Rhône delta, Languedoc irrigated plains, Roussillon). Dry-land garrigue and forest are not eligible.
- Labels: RPG (Registre Parcellaire Graphique, IGN / ASP), annual, open licence (Licence Ouverte 2.0). Two dates: RPG 2018 (baseline, not permanent crop) and the latest published RPG year (target).
- Crop groups are taken from the official RPG nomenclature document for each year. Before the first parcel is read, the code list (orchards: apple, pear, peach, apricot, cherry, plum, walnut and other fruit; olive; vineyard; other permanent) is copied from that document into T56_codes.csv and its sha256 written here. Until that is done, no label is read.

## Frozen model
- M1 exactly as in T45 and T51: LightGBM, trained on all of Alqueva D with COS 2025 permanent crop as target, p > 0.5, 44 features. Model file and sha256 as in T51_data/T51_frozen_model.json. Not refitted.

## Box selection (labels only, before any Sentinel-2 read)
1. Candidate cells: 0.10 x 0.08 degree cells (about 9 x 9 km) on a regular grid over the region above.
2. Per cell, on RPG 2018: baseline-eligible if the cell's agricultural area is at least 60 % of the cell, and the share of agricultural area that is orchard, olive or vineyard in 2018 is below 0.10 for the new-crop stratum (so new planting can happen).
3. Target in the latest RPG year: at least 5 % of the cell's agricultural area is orchard, olive or vineyard parcels that were not orchard, olive or vineyard in 2018.
4. Irrigation: the cell must sit inside the irrigated perimeter in the official irrigated-area layer used for T52 (or, if that is not reachable, the cell must have at least 50 % of its 2018 orchard area within 1 km of a canal or river). The check is recorded per cell.
5. Order eligible cells by a random permutation (numpy default_rng(56)). Walk the list; keep a cell if the Sentinel-2 scene rule below passes for every layer, else skip and report. Stop at 4 kept boxes. Cells sharing an edge or corner with a kept box are skipped.

## Sentinel-2 scene rule
Same as T51_rule.md section "Sentinel-2 scene rule": Earth Search v1, sentinel-2-l2a, one tile per box, annual layers 2018 to the latest year with window 25 July to 5 September, filter A (cloud < 1 %, valid share >= 0.95), then filter B (cloud < 10 %). A box that fails the rule is skipped and reported.

## Domain and labels (10 m grid)
- RPG polygons rasterised to the 10 m UTM grid of each box.
- D = jointly valid on the pair, not orchard/olive/vine in RPG 2018, not water.
- Primary target: orchard, olive or vineyard in the latest RPG year inside D ("new permanent crop").
- Secondary target (label-noise check): as primary, but only parcels that are the same crop group in the latest RPG year and the year before it. Pixels that change group are left out of that score.

## Post-processing and comparators
- As T51: flag only where jointly valid, SCL water off, 8-connected patches >= 100 px, keep_patches_ge.
- Comparators unchanged: B012 (d_pub > 0.12), B030 (d_pub > 0.30), P2 (gain > 0.08 in both years, T39). Majority class for accuracy.

## Scores
1. Pooled over the boxes and per box, on D: precision, recall, F1, accuracy, balanced accuracy, majority-class accuracy; AUC and average precision of M1 probability.
2. 1 km block bootstrap, 1,000 replicates, seed 56: 95 % intervals for F1, accuracy, F1(M1) - F1(B012), F1(M1) - F1(P2).
3. Recall by RPG crop group (orchard by type, olive, vineyard).
4. False-flag shares: RPG non-permanent agriculture in both years; permanent crop in both years (outside D).
5. Secondary target scores.

## Decision rule (fixed here, same as T51)
- "Transfers": the lower end of the 95 % interval of F1(M1) is >= 0.70, the intervals of F1(M1) - F1(B012) and F1(M1) - F1(P2) are above 0, and M1 beats B012 in at least 3 of the boxes.
- "Partial": M1 beats B012 and P2 (both intervals above 0) but the F1 lower end is < 0.70.
- "Does not transfer" otherwise.
- F1 >= 0.92 and accuracy >= 0.92: reported as plain yes or no, not part of the decision.
- A failure is reported as a failure. Any analysis added after the first score is labelled exploratory.

## Status
- Rule written. No RPG parcel, code list or France Sentinel-2 pixel has been read yet.
- Blocked: this environment cannot reach www.data.gouv.fr, www.geoportail.gouv.fr, data.geopf.fr or geoservices.ign.fr (proxy 403). Options: (a) allow those hosts for this environment, or (b) fetch the RPG shapefiles in a GitHub Actions job as was done for CDL in T51, then score here.

## Status update (21 Dec, after the host change)
- Hosts: static.data.gouv.fr and www.data.gouv.fr tunnels failed (ws_closed_mid_exchange). The RPG is read from the IGN Geoplateforme WFS on data.geopf.fr (open, Licence Ouverte), layers RPG.2018:parcelles_graphiques and RPG.2024:parcelles_graphiques (9.58 M and 9.75 M parcels nationally). Layer RPG.2024:codes_cultures gives the 147-code list, fetched 21 Dec.
- Code groups fixed before any parcel was read (T56_codes.csv, sha256 in that file's run): orchard = VRG, AGR, NOX, CBT, PRU, PVT, PWT; olive = OLI; vine = VRC. The 2018 code list was not fetched separately: the 2018 codes are read against this list, and any 2018 code not in it is reported.
- Not yet run: box selection (step 2-3 need agricultural area per cell, i.e. all parcels), Sentinel-2 scene rule, scoring. Scope decision pending with the owner.
