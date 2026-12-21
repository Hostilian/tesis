# T53 rule: linear probe on Prithvi-EO-2.0 300M embeddings (written before any embedding is computed)

Written: 2026-12-21. Nothing below changes after the first embedding array is computed. Any later change goes in T53_result.md under "Deviations".

## Question
Does a linear probe on frozen open geospatial foundation-model embeddings, trained on Alqueva only, find new permanent crop 2018-2025 as well as the frozen LightGBM model M1 (T45) and the threshold rules, on the second box, the California boxes (T51) and the dryland window (T47b)?

## Model and inputs
- Model: ibm-nasa-geospatial/Prithvi-EO-2.0-300M, weights Prithvi_EO_V2_300M.pt. Weights fetched on a GitHub runner (run 50722912281, artifact t53-prithvi-eo-2-300m, SHA-256 in SHA256SUMS.txt). Not retrained, not fine-tuned.
- Bands: Sentinel-2 L2A blue, green, red, NIR narrow, SWIR1, SWIR2 (6 bands, Prithvi order), valid SCL 4, 5, 6 only.
- Time steps: the same published pair as T45 (2018-08-18 and 2025-08-21, same tile 29SNC), plus the seasonal 2025-05-23 scene. Pair order fixed before any read.
- Chips: 224 x 224 px (2.24 km), stride 224 px, inside domain D (T36 D for Alqueva, T39 D for box 2). A chip is used only if at least 90% of its pixels are valid on every time step.

## Labels and training
- Target: COS 2025 v1 permanent crop (2.2.x) inside D, read from T34_masks.npz `c25perm` (Alqueva) and T38_box2_t015_masks.npz `c25perm` (box 2).
- Chip label: positive if at least 20% of its pixels are c25perm, negative if none are, otherwise dropped.
- Training: Alqueva chips only. Box 2, California and the dryland window are never used for fitting, thresholds, or any choice.
- Probe: L2-regularised logistic regression on the mean-pooled encoder embedding, C chosen by 5-fold block CV on Alqueva (blocks of 4 x 4 chips). One fit, then frozen.

## Scoring
- Score each chip with the frozen probe; a pixel is flagged when its chip score is at least the threshold fixed on Alqueva block CV (not tuned on the scoring boxes).
- Report pixel F1 and area against COS 2025 c25perm on box 2, California (T51) and the dryland window, in one table next to M1 (T45), the 0.30 rule and the 0.12 rule. Same domain, same masks.
- Secondary target (OSM orchard or vineyard, osm_perm) is reported, never used for training.

## Limits I already accept
- 10 m pixels and 2.24 km chips: orchard-scale change is coarse; expect lower resolution than M1.
- Prithvi was pretrained on US imagery; transfer to Portugal is a test, not an assumption.
- Pass criterion is set before the run: the probe is reported as "not better than M1" if its box-2 pixel F1 is below M1's on the same mask.

## Status
- Weights: done (run 50722912281).
- Chip extraction and embedding job: not started at the time of writing.
