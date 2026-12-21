# T41 scene-pair rule (written before any pixel was read)

Written: 2026-12-20 ~15:20 UTC. Code: Hostilian/tesis 8280ef0 + T24 series (tree 20fde07).
Only the Earth Search catalogue listing (no pixels) had been looked at when this was written.

## Candidates (one item per acquisition)
1. Earth Search v1, sentinel-2-l2a, MGRS 29SNC, relative orbit 037 (the only orbit listed for the box), 1 Jul - 30 Sep of 2018 and 2025.
2. One item per acquisition date: highest processing baseline, then highest item version.
3. Cloud-free = eo:cloud_cover < 1 % AND share of valid SCL (4, 5, 6) inside the Alqueva box >= 0.95.
4. Main set: processing baseline 05.xx (the published date rule). Extended set: also 2018-08-13 (exists only at PB 02.08; offset handled by the repo's item_metadata).

## Pairs
- Every 2018 candidate x every 2025 candidate. Config otherwise = published pipeline/case_studies/alqueva_olive.json.
- Control-pair rule (fixed, the repo's own rule in run_sensitivity._scene_rule / robustness note): control_after = the 2025 after item;
  control_before = scene closest to (after - 20 days), same tile and orbit, cloud < 1 %, PB 05.xx, ties -> earlier date.
  The rule depends only on the 2025 date.
- Threshold = control_p99 snapped to the config grid (0.05 ... 0.4), as published.
- Also reported for every pair: the same pair at the published control pair (S2C 2025-08-01 -> 2025-08-21, threshold 0.30),
  which isolates the imagery from the threshold.

## Outputs per pair
control p99 (continuous), threshold, increase / decrease ha (>= 1 ha patches, water excluded), joint valid share,
COS 2018v4 -> 2025v1 new-permanent-crop pixel P / R / F1 (repo robustness.reference_definition + confusion, live DGT),
Jaccard of increase / decrease masks with the published pair.
Summary: min, quartiles, max over the main set; where 2018-08-18 -> 2025-08-21 ranks.
