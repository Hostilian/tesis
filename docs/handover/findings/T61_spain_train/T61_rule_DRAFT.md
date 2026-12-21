# T61 rule (DRAFT, not frozen): Spanish labels for training diversity

Status: DRAFT written 21 Dec 2026. Not pre-registered yet. Nothing has been trained or scored. The label source must be chosen before this rule is frozen.

## Blocker found
- Spanish official sources are refused by this container's proxy (HTTP 403): www.mapa.gob.es / sigpac.mapa.gob.es (SIGPAC), www.juntadeandalucia.es, opendata.juntadeandalucia.es, sige.juntadeandalucia.es, www.ideandalucia.es (SIOSE Andalucia).
- Allowed and reachable: land.copernicus.eu (302), www.eea.europa.eu (301). sdi.eea.europa.eu returned 503 once (retry needed).

## Options for the label source
- A. SIGPAC / SIOSE (parcel-level, best label quality). Needs uE to approve the hosts above.
- B. CORINE Land Cover 2018 (EEA, 25 ha MMU, 100 m). Covers Spain. Permanent crop = classes 2.2.1 vineyards, 2.2.2 fruit trees and berry plantations, 2.2.3 olive groves. Coarse; would need pure-pixel filtering. No new host needed if land.copernicus.eu serves the raster.

## Fixed parts (apply to either option)
- Training areas: Alqueva and box 2 (as T59) plus the Spanish irrigated area(s) chosen before any scoring. The Spanish area must not overlap box 2, California, Ribatejo, or the T60 Portuguese COS boxes.
- Held out and not touched: box 2, California (4 T51 boxes), Ribatejo (T57 R3).
- Arms: frozen M1 (reference), TempCNN and transformer pooled (Alqueva + Spain), LightGBM pooled, same recipe and seeds 45-47 as T59.
- Decision rule: as T59 (patch F1 gap at least 0.02 and 1 km block bootstrap interval above zero).

## Open
- Which label option (A or B).
- Which Spanish area (outside all test areas, selected by a rule written here before scoring).

## Update 21 Dec 2026 (11:5x UTC): what was tried
- uE chose "a and b" on the card. Option A: the Default environment now allows sigpac.mapa.gob.es and opendata.juntadeandalucia.es (approved by uE, saved).
- A still fails from this container: opendata.juntadeandalucia.es returns 502 from the egress proxy (host down or no public DNS, per proxy message). sigpac.mapa.gob.es gives a TLS failure (curl exit 56 with the proxy CA bundle; "unknown CA" with the default store). Not fixable by an allowlist change.
- Option B works: the CORINE 2018 ArcGIS image service at image.discomap.eea.europa.eu (in the allowlist) returns metadata (HTTP 200). Permanent crop classes: 221 vineyards, 222 fruit trees and berry plantations, 223 olive groves.
- Decision: label source = CLC 2018 (B) for this round. SIGPAC/SIOSE can be a later check if the host recovers.
- Still open before freezing: the Spanish box choice rule (grid over irrigated Spanish areas, selection by CLC permanent-crop share, excluding box 2, California, Ribatejo and T60 Portuguese COS boxes). Not written yet. Nothing trained or scored.

## BOX RULE (frozen 21 Dec 2026 before any Spanish box is picked or scored)
- Label source: CORINE 2018 (EEA image service, classes 221 vineyards, 222 fruit trees and berry plantations, 223 olive groves = permanent crop). Read as class colours from the service legend and matched exactly; no other class is changed.
- Search regions (irrigated Spain, outside all test areas): Ebro valley (lon -0.3 to 0.9, lat 41.2 to 41.9, Lleida/Zaragoza) and Murcia-Valencia huerta (lon -1.3 to -0.2, lat 37.6 to 39.3).
- Candidate boxes: 0.12 deg lon x 0.09 deg lat (about 10 x 10 km, the same size as box 2), on a grid anchored at the Ebro region's south-west corner. A box is eligible only if: (a) CORINE coverage >= 99 % of its pixels are classified (no water/sea/no-data), (b) permanent-crop share (221+222+223) in [0.10, 0.30], (c) it does not overlap box 2, Alqueva, California or Ribatejo, or any T60 Portuguese box.
- Choice: the eligible box whose permanent-crop share is closest to 0.20 (the same rule as T10). Ties: the more southerly box. No S2 scene is read before this choice is made.
- Note: CORINE is 25 ha minimum mapping unit at 1:100,000 (T55 found it coarser than COS); a 10 m pixel label from it is a weak label. The result must say so.

## CHOSEN BOX (rule applied 21 Dec 2026, output in /tmp/t61/box_candidates.json; code /tmp/t61/box_pick.py, /tmp/t61/pick_box.py)
- Eligible boxes: 60 of 232 candidates. Closest to 0.20: region murcia_valencia, bbox -0.941, 37.8584, -0.821, 37.9484. CORINE classified 1.000, permanent-crop share 0.1986.
- Runner-up in the same ranking: bbox -0.7017, 38.5792, -0.5817, 38.6692 (share 0.2026) is kept as a fallback only if the chosen box has no S2 coverage.
- Test areas unchanged: box 2, California (4 boxes), Ribatejo. Box 2 is held out in T61 (in T59 it was a training area).
- Status: box chosen; S2 fetch and training not started yet at this line.

## STOP POINT (21 Dec 2026): label does not match the T45/T59 task
- S2 pick (frozen rule: lowest eo:cloud_cover in August, earth-search, cloud < 30 % search): ann2018 S2B_30SXG_20180824_1, ann2025 S2A_30SXG_20250814_0, May 2025 S2B_30SXG_20250529_0. Fetched with T52b t45_fetch.py (31 s). Joint valid share 0.997-0.998 per layer. Files: /tmp/t61/out/spain_huerta_murcia_bands.npz (container only, not in project files yet).
- CORINE 2018 is the only CORINE year that covers 2025 scenes (the image service has no CLC2025). The T45 target is "new permanent crop 2018->2025". CORINE cannot give that label. CORINE 2012 -> 2018 change exists (CHA2012_2018) but is a different time window.
- So a CORINE-trained net here would learn "is permanent crop in 2018" (presence), not change. Scoring it on the change targets (box 2, California, Ribatejo) would compare different tasks. Not run.
- Options for uE: (A) run a presence-only side experiment, labelled as a different task, not compared to M1; (B) wait for a parcel-level 2025 source (SIGPAC, host currently fails TLS through the proxy); (C) stop T61.
