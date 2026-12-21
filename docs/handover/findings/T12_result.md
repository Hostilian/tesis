# T12_result — Quintela 2025 comparison

- **Status:** done. One caveat: the PDF was read through a web-reading tool, not downloaded (see below).
- **Repo commit:** `8280ef033b0c95391578a110bb89f0f680596de6` (fresh clone of https://github.com/Hostilian/tesis, 2026-12-19)
- **Our numbers taken from:** `docs/case-study/data/alqueva_olive/reference_cos.json` at that commit (copied, not re-run)
- **Python:** 3.13.18. **Run time:** about 10 min of reading and checking, 2026-12-19 19:54–20:05 UTC.
- **Commands:** `python3 -I T13_data/crossref_check.py ... 10.3390/rs17243979` (DOI check), plus the inline consistency script whose output is in `T12_data/consistency_check.txt`.
- **Output:** `T12_quintela.md`

## Key numbers

| Quantity | Value | Label | Where |
|---|---|---|---|
| Quintela OA (test points) | 0.91 | public observation | Table 3, p. 11 |
| Quintela F1 vs COS 2018, olive groves (merged) | 0.60 (PA 0.90, UA 0.45) | public observation | Table 6, p. 15 |
| Quintela F1 vs COS 2018, vineyard / almond / other permanent | 0.60 / 0.24 / 0.00 | public observation | Table 6, p. 15 |
| Quintela kappa | 0.836 | derived by me from Table 4; the paper reports no kappa | Table 4, p. 11 |
| Ours: F1 new permanent crop, pixel-level | 0.570 (P 0.807, R 0.441) | observation-derived result | reference_cos.json |
| Ours: F1 new permanent crop, polygon-level | 0.387 (P 0.857, R 0.250, 147 units) | observation-derived result | reference_cos.json |

**Direct comparison:** units match only for Quintela Table 6 (area-based) against our pixel-level F1. Their olive F1 is 0.60 and ours is 0.570, a gap of 0.03. The targets differ (a static 2018 class against a 2018→2025 transition), so this is context, not a ranking. No numeric comparison is made with their point-based Table 3 or with our polygon-level F1.

## Failures and caveats

- `www.mdpi.com` and `mdpi-res.com` are blocked here (proxy 403), so the PDF could not be downloaded. The tables came from a web-reading tool working from a stored copy of the official PDF. Rebuilding Table 3 from the Table 4 confusion matrix reproduces all 24 per-class values. The only difference is one value that the paper rounds 0.325 up to 0.33 where my script rounds it down. Even so, check Tables 3 and 6 against the PDF once before citing.
- Quintela's study area total is not stated in the paper, so no area comparison is given.
