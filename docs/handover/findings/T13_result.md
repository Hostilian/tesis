# T13_result — Literature baseline: Sentinel-2 maps validated against COS or CORINE

- **Status:** done (10 rows, all DOIs resolve). Some values are partial, as flagged per row.
- **Repo commit (for the record):** `8280ef033b0c95391578a110bb89f0f680596de6` (`git rev-parse HEAD` on a fresh clone of https://github.com/Hostilian/tesis, 2026-12-19). This task does not use the repo code.
- **Python:** 3.13.18
- **DOI check command:** `python3 -I T13_data/crossref_check.py T13_data/crossref_raw.json <doi> ...` (queries `https://api.crossref.org/works/<doi>`, saves title, journal, year, authors and abstract). Run 2026-12-19 between 19:55 and 20:05 UTC, about 2 minutes of query time.
- **Output:** `T13_baseline_papers.csv`. Raw Crossref records are in `T13_data/crossref_raw.json`.

## Method and deviations

- **OpenAlex could not be used.** `api.openalex.org` is blocked by this session's network (proxy 403). Candidates came from web search, the repo's own bibliography and literature notes, and prior knowledge. Every DOI was then checked in Crossref.
- **Title match:** for each DOI, the title Crossref returned was compared by eye with the title on the search result or landing page. All 10 match. The Crossref title is stored in the `title_crossref` column.
- **Values:** taken from the Crossref abstract where it has a number. Otherwise from the article page via a web-reading tool working from a stored copy, because MDPI and the publisher PDF hosts are blocked here. The `value_label` column says which. Rows read via the tool should be spot-checked against the PDF before you quote them.
- **Strictness:** few papers *validate a Sentinel-2 map against COS/CORINE as the reference*. Rows 1–5 do exactly that. Rows 6–10 use COS/CORINE in a weaker role (strata, labels, training data or comparator). The `fit_to_task` column says which role. No row was dropped, and the weaker ones are labelled rather than presented as the same thing.

## The 10 rows (summary; full detail in the CSV)

| # | DOI | Year | Region | Reference | Fit | Metric → value |
|---|---|---|---|---|---|---|
| 1 | 10.3390/rs17243979 (Quintela) | 2025 | Alentejo PT | COS 2018 | direct | F1 vs COS, olive 0.60 (Table 6) |
| 2 | 10.3390/rs12203428 (Fonte) | 2020 | Portugal | COS 2018 | direct | OA 55–78% |
| 3 | 10.3390/land12020490 (Duarte) | 2023 | Portugal | COS 2018 | direct (map vs map) | Agreement 52% |
| 4 | 10.3390/rs13040777 (Dabija) | 2021 | ES/PL/RO | CLC 2018 | direct | OA 76–86% |
| 5 | 10.5194/isprs-archives-XLIII-B3-2022-175-2022 (Stará) | 2022 | ES/MK/TR | CLC 2018 | direct | F1 76.7–98.7% by class |
| 6 | 10.3390/rs16091504 (Fonte) | 2024 | Portugal | COS 2018 strata | partial | OA 42–72% (six 10 m maps) |
| 7 | 10.5220/0011993100003473 (Alves) | 2023 | Central PT | COSc 2021 labels | partial, change | OA 72.34% ±1.86 |
| 8 | 10.3390/land10010055 (Close) | 2021 | Wallonia BE | CLC comparison | partial, change | OA 93.6–98.1% (algebraic) |
| 9 | 10.3390/rs13122301 (Venter) | 2021 | Europe | CLC comparator | partial | OA 90% |
| 10 | 10.3390/rs12213523 (Malinowski) | 2020 | Europe | CLC training | partial | OA 86.1% |

All values are labelled **public observation**. None is observation-derived, and none is unverified for the DOI itself. For row 6, the six per-map OA values could not be read and are marked **unverified**. Only the range from the abstract is given.

## Checked and not included (DOI resolves)

- 10.3390/rs71114876, Balzter et al. 2015: CORINE 2006 reference, OA 68.4%, but **Sentinel-1** only.
- 10.3390/rs9010095, Inglada et al. 2017: uses CLC 2012 as reference for some classes, kappa 0.86, but **Landsat-8 only**.
- 10.3390/rs14081865, Costa et al. 2022 (COSsim, OA 81.3% ±2.1): Sentinel-2 national map from the DGT COS programme, validated with its own sample, not against COS.
- 10.5194/isprs-archives-XLIII-B3-2020-83-2020, Hernandez et al. 2020 (OA 76%): auxiliary maps used for training labels. Validation reference not confirmed.
- 10.5194/isprs-annals-V-3-2021-133-2021, Knoefel et al. 2021 (LaVerDi): S2 change layer for the German LBM-DE, not CORINE itself.
- 10.3390/rs12071186, 10.3390/rs14184585, 10.3390/rs12203303, 10.3390/app15010240, 10.5194/isprs-archives-XLIII-B3-2021-319-2021: no COS/CORINE reference role found in the abstract.

## Failures

- OpenAlex search: not run (host blocked, proxy 403).
- Direct PDF download for MDPI papers: not possible (www.mdpi.com and mdpi-res.com blocked). Values were read through a web-reading tool instead.
- The first Crossref call returned HTTP 429 (rate limit). The script retries with backoff, and all 21 DOIs then resolved.
