# T57 result: frozen M1 per tile, two irrigated Alqueva-side tiles (29SNC, 29SPC)

Request (coordinator, 21 Dec 2026): the manuscript's Table S2 gave only area agreement for the two irrigated tiles of the all-Alentejo run. Re-run the frozen M1 on those two tiles and score F1 against COS 2025 like the other transfer tests. Manuscript not edited.

Labels: [obs] = observation-derived result, checked against a public map (DGT COS 2018 v4 and 2025 v1). Not ground truth.

## Result [obs]

Scored domain: the tile core clipped to Alentejo, farmland D, with the two training/test boxes (Alqueva box and box 2) excluded. Target: COS 2025 permanent crop that COS 2018 did not map as permanent crop or water. 95% intervals: 2 km block bootstrap, 1,000 replicates, seed 47 (same as the branch's aggregate step).

| Tile | Rule | P | R | F1 (95% CI) | Flagged ha | COS target ha |
|---|---|---|---|---|---|---|
| 29SNC (west) | M1 | 0.688 | 0.661 | **0.674 (0.640–0.706)** | 25,447 | 26,514 |
| 29SNC | P2 | 0.487 | 0.492 | 0.489 (0.449–0.522) | 26,764 | 26,514 |
| 29SNC | M1 − P2 | | | +0.164 to +0.206 | | |
| 29SPC (east) | M1 | 0.828 | 0.752 | **0.788 (0.762–0.813)** | 20,852 | 22,963 |
| 29SPC | P2 | 0.647 | 0.581 | 0.612 (0.578–0.645) | 20,594 | 22,963 |
| 29SPC | M1 − P2 | | | +0.156 to +0.198 | | |

Restricted to fields established by 2023 (the same scope as the branch's second table):
- 29SNC: M1 F1 0.732 (0.696–0.764); P2 0.540.
- 29SPC: M1 F1 0.843 (0.819–0.865); P2 0.668.

Agreement with the area figures already in Table S2: 29SNC flags 25,447 ha against 26,514 ha of COS target (−4%), and 29SPC flags 20,852 ha against 22,963 ha (−9%).

## Reading
- In both irrigated tiles M1 beats the threshold-only rule P2 by 0.16 to 0.21 F1, and both intervals are above zero.
- The two tiles differ: 29SPC scores 0.79 and 29SNC 0.67. The 29SNC interval reaches 0.64, so the claim for it is weaker.
- These are pixel-level F1 values on the tile domain. They are not a test on dryland tiles, which the earlier all-Alentejo summary already flagged as over-flagged (about 2 to 2.5 times COS area).
- The earlier W pilot (0.81 in the 2,977 km² window) is a different area, so the 29SNC figure is not expected to match it exactly.

## Method (what was re-run)
- Frozen model: `t47_m1_frozen_lgbm.txt`, sha256 e0aec65f645b9006d046130bf136233acb37c52d0d5e603f7e3823d9ac2939ad. The same hash is `sentinel-handover/T50_data/models/M1_all.txt` (checked). The run loaded the copy in branch `claude/alentejo-orchard-run` (commit 32dfaeb, pipeline/regional/).
- Code: `pipeline/regional/alentejo_run.py tile <T>` from that branch, unchanged. Run in a separate git worktree.
- Scene picks: regenerated with the `plan` step from Earth Search. The picks match the layer IDs in the branch's `docs/regional/tile_29SNC.json` and `tile_29SPC.json` exactly (`plan_regenerated.json`).
- Tile runs: 29SNC 2,367 s, 29SPC 2,128 s, 16 sub-windows each, on 4 cores. Logs were not kept in this folder.
- Scoring: `score_tiles.py` reproduces the branch's aggregate formulas for one tile (P, R, F1, 2 km block bootstrap, paired difference). Output: `T57_alentejo_tiles_scores.json`. Per-tile `done.json` and `blocks.json` are in `tiles/`.

## Limits
- COS is a map, not ground truth. Precision and recall are agreement with COS 2025 permanent crop, not orchards on the ground.
- Both tiles mix irrigated and rainfed land inside their domain. The tile F1 does not separate irrigated from dryland pixels; the claim is for irrigated farmland only.
- The model was frozen on Alqueva; the scoring domain excludes the Alqueva box and box 2, so the scores are out-of-sample.
- Block bootstrap is over 2 km blocks (1,924 blocks for 29SNC, 1,557 for 29SPC). Intervals are as wide as those blocks allow, not design-based.
- One seed, one run of each tile. The runs are not repeated, and the timings are from this sandbox.

## Files
- T57_result.md (this file), T57_alentejo_tiles_scores.json, score_tiles.py, plan_regenerated.json, tiles/29SNC/, tiles/29SPC/
