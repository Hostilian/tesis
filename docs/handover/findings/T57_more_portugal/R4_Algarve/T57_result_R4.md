# T57 result, region R4 Algarve (Silves to Portimao lowlands)

Rule: T57_rule.md (repo commit 8280ef033b0c95391578a110bb89f0f680596de6). Written 2026-12-21 by the thread session for R4.
Status: **none**. No candidate box in the R4 window passed the eligibility rule, so no Sentinel-2 scenes were read, M1 was not applied, and no scores exist for R4. Nothing was replaced by hand.

## Candidates (window lon -8.60 to -8.20, lat 37.10 to 37.40; grid anchored at -8.042, 37.907)
Four boxes lie fully inside the window. Shares are of the box area in EPSG:32629. Data: DGT COS 2018 v4 and COS 2025 v1, OGC API, fetched 2026-12-21.

| cell | bbox (lon/lat) | COS cover 2018 / 2025 | agriculture 2018 (2.x) | perm. crop 2018 (2.2.*) | target share (COS 2025 perm. in D, of box) | eligible |
|---|---|---|---|---|---|---|
| i-04j-08 | -8.498 37.187 -8.384 37.277 | 1.00 / 1.00 | 0.137 | 0.118 | 0.0037 | no (agriculture < 0.60; target < 0.03) |
| i-04j-07 | -8.498 37.277 -8.384 37.367 | 1.00 / 1.00 | 0.010 | 0.005 | 0.0014 | no |
| i-03j-08 | -8.384 37.187 -8.270 37.277 | 1.00 / 1.00 | 0.570 | 0.500 | 0.0103 | no (agriculture 0.57 < 0.60; perm. 0.50 > 0.30; target < 0.03) |
| i-03j-07 | -8.384 37.277 -8.270 37.367 | 1.00 / 1.00 | 0.057 | 0.023 | 0.0016 | no |

Failure reasons do not depend on the water definition below. Agriculture and permanent-crop shares do not use water, and the target share stays below 0.03 whether it is measured against the box or against D.

## Outcome
R4 Algarve: **none**. Per the rule, the region is reported as "none" and is not replaced. The pooled score in the other-regions thread receives no R4 box.

## Deviations (recorded after the first COS read for these windows, as the rule requires)
1. **Water class code.** The rule says "not water (COS 1.x water classes)". In COS 2018 v4 nomenclature, code 1.x is artificial surfaces (1.1.1.1 ... 1.8.1.1), not water. Water is level-1 code 9 (9.1.1.1 natural watercourses, 9.1.2.1 artificial lakes, 9.1.2.3 dam reservoirs, 9.1.2.5 ponds). I applied the water classes as 9.x, which is the intent of the rule. Effect on R4: none (see above). Eligibility uses the 2018 agriculture share and 2018 permanent share, neither of which uses water.
2. **Target share.** The rule does not say whether the 2025 target share is measured against the box or against D. I computed both, and the table reports both. Both are below 0.03 for all four boxes, so the outcome is the same either way.

No other change. Eligibility code: T57 scratch scripts (elig.py, cosfetch.py), results in elig_r4.json and R4_eligibility.csv in this folder.
