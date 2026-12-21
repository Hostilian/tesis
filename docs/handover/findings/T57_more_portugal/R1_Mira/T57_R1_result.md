# T57 R1 Mira: result

**Outcome: R1 = none.** No candidate box in the Mira window passes eligibility steps 1 to 4 of `T57_rule.md`. Per the rule, the region is reported as "none" and not replaced. M1 was not applied, nothing was scored, and no Sentinel-2 pixel was read for this region.

## What was done
- Window R1 (lon -8.75 to -8.45, lat 37.45 to 37.85) on the Alqueva-anchored grid gives 8 candidate boxes, cells i094 and i095 by j095 to j098 (see `boxes.json`). None touches the Alqueva box or its neighbours.
- COS 2018v4 and COS 2025v1 polygons were fetched from the DGT OGC API for each box (`scripts/cos_fetch.py`, same split logic as T10).
- Steps 1 to 4 were computed on a 10 m UTM 32629 grid (`scripts/t57_cos.py`, `scripts/t57_elig_run.py`). Results are in `T57_R1_cos_eligibility.csv`.

## Why no box passes
Step 2 needs an agriculture share of at least 0.60 in COS 2018. The best box reaches 0.21. The others are between 0.02 and 0.16. This window is mostly forest, scrub and other non-farm land. The Mira valley irrigated fields are narrow strips, too small to fill a 10 x 10 km box at this share.

Each box fails step 2. Steps 3 and 4 also fail: permanent-crop shares are 0.2% to 3.2%, and target shares are 0.0% to 0.1%.

## Check that the masks work
The same code on the Alqueva box (COS reference files in the repo) gives agriculture share 0.91 and permanent-crop share 0.37. That is in line with the known Alqueva land use, so the zero result for Mira is not a masking bug.

## Notes
- Water is read as COS level-1 code 9 (not 5, which is forest; the rule's "1.x" is a slip, see `T57_R1_pre_score_notes.md` and `T57_deviations.md`). The eligibility table was recomputed with code 9 and the outcome is unchanged: no box passes step 2.
- The 2025 target share is measured against D (the domain), which is what the rule's wording says. Values are in the table.
- No box was replaced and no threshold or rule was changed.
- Because R1 has no box, it adds nothing to the pooled test. The other regions (R2 to R4) are not part of this thread.
