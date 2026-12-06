# Literature work for programmes A–E

Started 5 December 2026. This folder is the reading list and annotated bibliography for the five research programmes in the [master directive](../README.md). It is the literature-review part of workstream W-A.

## What is here

| File | Programme | Sources |
|---|---|---|
| [A-soil-properties.md](A-soil-properties.md) | A — soil-property estimation | 25 |
| [B-almond-nitrogen.md](B-almond-nitrogen.md) | B — almond nitrogen | 20 |
| [C-super-resolution.md](C-super-resolution.md) | C — super-resolution | 19 |
| [D-multisensor.md](D-multisensor.md) | D — multi-sensor intelligence | 18 |
| [E-change-detection.md](E-change-detection.md) | E — change detection | 23 (+4 in notes/E) |
| [literature.bib](literature.bib) | all | 119 BibTeX entries |
| [notes/](notes/) | A–E, W | Full-text reading notes, citation network, dataset and group notes |
| [TASK-STATUS.md](TASK-STATUS.md) | all | Literature status of all 138 research-plan tasks |
| [CLAIM-MATRIX.md](CLAIM-MATRIX.md) | all | 23 claims with source, page or section, and limit |
| [GAP-ANALYSIS.md](GAP-ANALYSIS.md) | all | Where the thesis can still be original |
| [crossref_check.json](crossref_check.json) | all | DOI check record |

The 119 entries include the 18 DOI-bearing papers already in P01–P19 (P16 is a code repository and has no DOI). The other 101 are new; 13 of them were added with the full-text notes, the citation network and the task sweep.

## Boundary (CZU Rector's Directive 7/2026, Art. 6(4)–(7))

- These files support the **literature review only**: finding sources, checking them and summarising what they say.
- Nothing here is a thesis result, discussion or conclusion. No sentence here should be pasted into those chapters.
- The annotations were drafted with AI help (Claude) and must be declared as AI-assisted literature-review work.
- Eren reads each source before citing it. "Basis" on each entry says how much was checked: `CR` = Crossref record only, `AB` = abstract or landing page, `FT` = full text. Numbers are given only where an abstract or an earlier full-text check reported them.

## How the sources were checked

1. Candidates came from the existing P01–P19 list, the classic papers in each field, and web searches for Portuguese and Iberian studies.
2. Each DOI was looked up in the Crossref REST API on 5 December 2026. All 118 resolved. `Doll2021almond` was added and checked the same way on 6 December 2026. Titles, authors, volumes and pages in `literature.bib` are copied from the Crossref record, not typed from memory.
3. To repeat the check on your own machine:
   `python -I thesis/tools/check_dois.py docs/research-convergence/literature/literature.bib out.json`
4. `literature.bib` is kept separate from `thesis/latex/references.bib`. Move an entry into the thesis file only after it has been read and is actually cited.

## Metadata corrections to the P01–P19 list

Crossref shows these differences from what the [master directive](../README.md) recorded:

| ID | README said | Crossref says |
|---|---|---|
| P01 | "Wang et al. 2022 — almond nitrogen / physiological traits" | Title: *Evaluating the role of solar-induced fluorescence (SIF) and plant physiological traits for leaf nitrogen assessment in almond using airborne hyperspectral imagery*. RSE 279, 113141. |
| P03 | year 2025 | Published online 2024; *Precision Agriculture* vol. 26 (2025), article 13. Cite by volume year. |
| P04 | no author given | Lead author Li, M.; *Frontiers in Plant Science* 16, 1613487. |
| P05 | no author or journal given | Lead author Woldenberg, O.; *Smart Agricultural Technology* 12, 101355. |
| P06 | "Citrus nutrient diagnosis with CNNs" | *Machine learning for non-destructive nutrient diagnosis in citrus: comparing spectral analysis and hyperspectral imaging with CNNs*, Blanco-Alvarez et al., *Expert Systems with Applications* 301, 130517 (2026). |
| P07 | short title | Full title ends "…: Feasibility and Influence of Soil Properties". |
| P13 | year to verify | *Remote Sensing of Environment* 334, 115222, issue year 2026. |
| P17 | no author given | Lead author Oswald, D.; *Precision Agriculture* 26, 12. |
| P18 | no author given | Lead author Chakraborty, M. |
| P19 | short title | *A comparative study of EO data fusion and satellite embeddings for soil organic carbon estimation in mainland Portugal*, *Soil Use and Management* 42, e70310. |

## The most important new finds

1. **Quintela, Campagnolo & Figueira (2025)**, [doi:10.3390/rs17243979](https://doi.org/10.3390/rs17243979). Maps permanent crops, including almond and olive, in the Alqueva irrigation area with Sentinel-1 and Sentinel-2, and compares the result with COS 2018. This is direct prior art for the thesis's main case. It also has an open reference dataset that could serve as an independent check. See [E-change-detection.md](E-change-detection.md) item 1.
2. **Olofsson et al. (2014)**, [doi:10.1016/j.rse.2014.02.015](https://doi.org/10.1016/j.rse.2014.02.015). Change area should be estimated from a reference sample with confidence intervals, not from pixel counts. This affects how the thesis reports hectares of change.
3. **Aybar et al. (2024)**, [doi:10.1109/LGRS.2024.3401394](https://doi.org/10.1109/LGRS.2024.3401394). An open benchmark for super-resolution that measures invented detail. Programme C can use it instead of designing its own test.
4. **Gonzalez-Dugo et al. (2012, 2019).** Almond water stress changes canopy signals. Any almond nitrogen model has to account for irrigation (B-06).

## How this maps to the seven workstreams (W-A to W-G)

Only the literature side of each workstream is in scope here.

| Workstream | What this folder gives it | What it does not do |
|---|---|---|
| W-A Scientific evidence and literature | All of it: W-A-01 (verification), W-A-07 (competing papers and alternatives), W-A-09 (gaps and limits), W-A-10 (DOI and BibTeX database). | W-A-02 to W-A-06 still need full-text reading of the Wang papers and their citation lists. |
| W-B Mathematical and scientific competence | Reading list for the statistics: spatial cross-validation (A §5), area of applicability, false discovery rate, change-point methods, accuracy assessment (E §2 and §4), perception–distortion trade-off (C §4). | No worked exercises or derivations. |
| W-C Professors and collaboration | Public authorship leads in Portugal: Quintela, Campagnolo and Figueira (University of Lisbon, ISA) for Alqueva crop mapping; Nogueira and colleagues (University of Évora) for Sentinel-2 mine mapping; P19's authors (already noted in [SOIL-EVIDENCE-FOLLOWUP.md](../SOIL-EVIDENCE-FOLLOWUP.md)). | No contact made and no emails drafted. Any contact needs Eren's OK. |
| W-D Datasets | Dataset papers: LUCAS Soil, SoilGrids, SEN2NAIP, HLS, ERA5, ISMN, Dynamic World, global mining areas, global surface water, and the Quintela et al. reference set on Zenodo. | No data downloaded. Licences still to be read. |
| W-E Interactive workspace | `literature.bib` and `crossref_check.json` are machine-readable, so the workspace can load them. | The workspace ledger (`ledger.json`) was not changed. |
| W-F Technical qualifications | Not a literature task. | — |
| W-G Deliverables | This folder is a deliverable for the literature review. | No thesis chapter text. |

## Open gaps (collected from the five files)

- No public Portuguese soil-lab dataset with N, P, K or pH found yet (A).
- No almond rootstock remote-sensing study, and no Alentejo almond phenology calendar (B).
- No super-resolution study validated on Portuguese orchards or against Portuguese orthophotos (C).
- No Iberian cost-benefit study of satellite orchard monitoring (D).
- No peer-reviewed remote-sensing study of Neves-Corvo itself (E).

## Next steps

1. Eren reads the `AB` entries that matter most for chapter 2 and upgrades them to `FT`.
2. Read Quintela et al. (2025) in full, and check the licence of its Zenodo reference set.
3. Run `check_dois.py` locally on `literature.bib` and keep the output.
4. Search agronomy sources (INIAV, LNEG, DGT) for the gaps above. Those are often reports without DOIs and need a different check.
