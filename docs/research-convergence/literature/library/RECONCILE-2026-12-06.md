# Library reconciliation (6 Dec 2026, 15:15 UTC)

Private. Literature-review support only. A read-only check on Eren's laptop compared the PDFs on disk with this library and with the register left by another AI tool in `Downloads\thesis-papers\continuation-2026-12-06`. The full per-file table is on the laptop: `continuation-2026-12-06\VERIFY-2026-12-06.csv` (not in Git; it holds private paths).

## Why the counts differed

| Source | Count | What it counts |
|---|---|---|
| This library (PR #70) | 67 of 267 | PDFs from the open-access run, in `Downloads\thesis-papers\library` |
| Other tool's register (`FINAL-REGISTER.csv`) | 301 records; 72 verified-existing + 35 verified-new = 107 | Its own list: our 267 plus 34 other sources, including our 44-source scan |
| PDFs actually on disk | 108 | 67 in `library`, 37 in `continuation-2026-12-06`, 4 saved to `Downloads` today |

All 108 files start with `%PDF-`. One pair is byte-identical: `Apple2025_simulated_satellite.pdf` (continuation) and `B_Li2025nitrogen.pdf` (library). One of the two names is wrong; check by opening it.

## Result

- **96 of the 267 selection papers now have a verified PDF**, up from 67. The list is in `held-2026-12-06.json`. `ACCESS-CHECK-2026-12-06.md` and the request lists were rebuilt from it.
- Among the 29 new ones are three papers that the request lists had marked as locked: Barnes 2000, Zarco-Tejada 2018 (Nature Plants) and Wang 2024 (Acta Horticulturae). They were removed from the lists.
- **12 PDFs fall outside the selection.** 9 are `SCAN_` files from `LITERATURE_SCAN_2026-12-06.md`: 10.1016/j.ophoto.2022.100018, 10.3390/rs14164101, 10.1029/2020gh000310, 10.3390/rs15092420, 10.1109/jstars.2021.3110313, 10.3390/rs16183393, 10.1257/jel.20171452, 10.1098/rsif.2016.0690, 10.1016/j.rse.2018.03.017. The other 3 have no register entry: `Apple2025_simulated_satellite.pdf` (the duplicate above), `INIAV_Amendoeira_manual.pdf` (INIAV almond manual, grey literature) and `s11119-024-10207-z.pdf` (Oswald 2024, already held as W4405399379).
- Of the 14 papers fetched through the Évora login earlier today, only 3 reached the disk (Gao 2006, Lu 2004, Pekel 2016). Chrome's multiple-download block stopped the other 11. They are listed as "open through the Évora login" in `ACCESS-CHECK-2026-12-06.md`.
- **171 selection papers still have no PDF.** The register marks 193 of its rows "unresolved".
- **No T01–T05 prompt files exist** under `Downloads`. The only matches for the pattern are unrelated course files.
