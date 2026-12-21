# T57 R2 Sado valley: result

Outcome: **none**. No candidate box passed the COS screen (T57_rule.md, Eligibility 2 to 4). By rule, no replacement box was chosen, and no Sentinel-2 read, model run or score was made for R2.

Window: lon -8.75 to -8.45, lat 38.00 to 38.35. Grid anchored at the Alqueva lower-left corner (-8.042, 37.907). Four candidates lie fully inside the window: (i,j) = (-6,2), (-5,2), (-6,3), (-5,3).

| i | j | bbox (lon, lat) | agriculture 2018 | permanent crop 2018 | water 2018 | target share of box (COS 2025 perm in D) | status |
|---|---|---|---|---|---|---|---|
| -6 | 2 | -8.726 to -8.612, 38.087 to 38.177 | 0.054 | 0.018 | 0.000 | 0.0017 | excluded |
| -5 | 2 | -8.612 to -8.498, 38.087 to 38.177 | 0.065 | 0.028 | 0.004 | 0.0009 | excluded |
| -6 | 3 | -8.726 to -8.612, 38.177 to 38.267 | 0.061 | 0.026 | 0.001 | 0.0004 | excluded |
| -5 | 3 | -8.612 to -8.498, 38.177 to 38.267 | 0.121 | 0.037 | 0.001 | 0.0059 | excluded |

All four have COS coverage of 1.00 in both 2018 and 2025. All four fail the agriculture rule (need at least 0.60) and the target rule (need at least 0.03). Three of the four also fail the permanent-crop rule (0.10 to 0.30). The dominant classes across the cached window are forest (5), pasture (3), agro-forestry (4) and urban (1). The screen is therefore not a parsing failure: this part of the window is mostly woodland and grazing, not irrigated farmland.

Method: `R2_cos_screen.json` and `cos_screen.py` (polygon-area shares in EPSG:32629, from the DGT OGC API, collections cos2018v4 and cos2025v1; the bbox is split when DGT would need offset 1000 or more). Shares are area shares, not 10 m pixel shares. The cover and agriculture results are far from the thresholds, so a pixel-level recheck would not change the outcome.

## Deviations (also in T57_deviations.md)
- Water is COS level-1 code 9 (9.x), as the parent thread recorded. The rule text "1.x" is a slip. My first screen run used code 7 by mistake; I corrected it to 9 and reran from the cache before writing any result. The outcome did not change.
- The target share is recorded against the box area (and D is recorded separately). The rule is silent on the denominator.
