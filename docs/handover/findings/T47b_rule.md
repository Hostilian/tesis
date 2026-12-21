# T47b rule: what are the frozen M1's extra flags in dryland? (written before any T47b pixel was read)

Written: 2026-12-21 ~02:05 UTC. Nothing below changes after the first T47b array is computed.
Known beforehand: the Alentejo-wide run (T47 section 12.1) found M1 flags 16,260 ha vs 7,392 ha COS new
permanent crop in D for tile 29SNB as a whole; no per-class or per-patch detail was looked at.

- Window W2: tile 29SNB, x 540,000-590,000, y 4,130,000-4,190,000 (EPSG:32629), 3,000 km2; scored only inside
  the CAOP 2025 Alentejo NUTS II polygon. Fixed by coordinates before any read.
- Scenes: the plan.json picks for 29SNB from the Alentejo run (same date rules as the workflow; relative orbit 037):
  annual Aug 2018-2025, pub2018 = 2018-08-18, pub2025 = 2025-08-21, may2025 = 2025-05-23.
- Model and flag: frozen M1 (sha256 e0aec65f...39ad), T45 features, p > 0.5, jointly valid on pub pair, not SCL
  water, patches >= 1 ha. Same code path as pipeline/regional/alentejo_run.py.
- D: jointly valid on the pub pair, not SCL water, not COS 2018 permanent crop (2.2), not COS 2018 water (9),
  inside Alentejo.
- False flag (FF): M1 flag in D and not COS 2025 permanent crop (2.2).
- Breakdown of FF pixels: by COS 2025 level-2 and level-4 class; by COS 2018 level-2 class; and by NDVI
  persistence: "persistent gain" = NDVI(Aug Y) - NDVI(Aug 2018) > 0.08 in both 2024 and 2025 (P2 test);
  "no persistent gain" otherwise. Also the median annual NDVI gain 2019-2025 per FF group.
- Scores (context): P, R, F1, kappa of M1 in D vs COS 2025 permanent crop.
- Orthophoto check: the 20 largest FF patches (8-connected, ranked by area, FF pixels only). For each, DGT
  ortos2018-rgb and ortos2025-rgb (25 cm, CC BY 4.0) at the patch bounding box + 50 m, one sheet per 5 patches.
  Per patch I record, from the images only: trees_2018 / trees_2025 (rows or regular tree canopies over most of the
  patch: yes / no / unclear), what the 2025 image shows (orchard, scattered trees/montado, pasture/grass,
  annual crop/stubble, bare/other), and "COS may have missed an orchard" = trees_2025 yes with regular rows and
  trees_2018 no. One AI analyst's reading of photos, not field truth; flight dates unknown.
