# Thesis chapter map (structure, sources, data pointers)

**AI-use declaration.** Structure, headings, sources and data pointers were prepared with AI help (Claude, Anthropic). AI was used for literature-review key points and source checks. No results, discussion or conclusion prose is written here. Under CZU Rector's Directive 7/2026, Art. 6(4)–(7), any other AI use must be allowed in the assignment and declared.

**Status:** private working map. Not for the tesis thesis text and not for public pages. Sentences are yours to write.

Source tags: **[bib]** literature.bib key (look up the DOI there; check with `python -I thesis/tools/check_dois.py`). **[CS]** case study, docs/case-study/ (regenerate with `python pipeline/run_case_study.py run pipeline/case_studies/<case>.json`). **[PR n]** rota-unica-rd pull request. **[GAP G#]** thesis-literature/GAP-ANALYSIS.md. **[CM M##]** thesis-literature/CLAIM-MATRIX.md.

---

## 0. Front matter
- Title (registered): *Space-Based Economic Intelligence: Detecting Hidden Resource Anomalies Using Open Satellite APIs*
- Declaration of AI use [Directive 7/2026] (to be finalised with supervisor)
- Abstract (write last, from the chapters)
- Acknowledgements (yours)
- Table of contents, list of figures, list of tables, list of abbreviations (appendix F keys in thesis/latex/chapters/appendix_f_acronyms.tex)

## 1. Introduction
Headings:
1.1 Why free satellite data matters for resource questions
1.2 The problem: change is seen, but not explained
1.3 Research questions (RQ1–RQ3, see §2)
1.4 Scope and case regions (Alqueva, Neves-Corvo)
1.5 Structure of the thesis

Planned points: free Sentinel-2 data; open APIs; traceability; uncertainty visible; the two cases; the COS comparison.
Sources: [CS] for the cases; [bib] Veefkind2012tropomi only if a contrast with coarse data is needed.
Figures/tables: none required. Optional: study area map from docs/case-study/ (regenerate; do not copy coordinates into text).

## 2. Aims and research questions
2.1 Aim
2.2 RQ1 How much change can a simple, transparent method find in free Sentinel-2 data, and how sensitive is it to the threshold?
2.3 RQ2 Can each result be traced from the catalogue entry to the map, and what does adding a second source take?
2.4 RQ3 At 10 m, what can and cannot be said about orchard-scale change?
Note: wait for supervisor confirmation before calling these final (AGENTS.md §1).

## 3. Literature review
3.1 How satellites measure the surface [bib: Sentinel-2 sources; CM M23 for TROPOMI contrast]
3.2 Spectral indices (NDVI, bare-soil index) [bib]
3.3 Limits of optical data (cloud, resolution) [bib]
3.4 Open satellite data and how to reach it [bib; catalogue sources used in CS]
3.5 Detecting change with an index and a threshold [bib; GAP G3]
3.6 Checking a change map without field data (COS comparison, sample-based area estimates) [CM M21 Olofsson2014good; CM M22 Ploton2020spatial; CM M23]
3.7 Irrigation and orchard expansion in Alentejo [CM M01, M02, M03, M04, M14 (see v6 flags), M15, M27]
3.8 Almond nitrogen from remote sensing [CM M05–M07 (see v6 source flag), M20, M24, M25, M26]
3.9 Super-resolution of Sentinel-2 [CM M11, M12, M13; GAP G6]
3.10 Soil data and its limits [CM M08–M10, M17, M18, M19; GAP G8]
3.11 Gap and position of this thesis [GAP G1–G8; "what not to claim" list]
Key-point content per section: v6 draft §3 (THESIS-KEYPOINTS-DRAFT-v6-2026-12-06.md).
Figures/tables: Table: claim → source → limit (from CLAIM-MATRIX.md). Figure: none needed.

## 4. Data and methods
4.1 Data sources: Sentinel-2 L2A, COS 2018v4 and 2025v1 [CS]
4.2 Study areas: Alqueva irrigation area, Neves-Corvo mine [CS]
4.3 Change index: NDVI (Alqueva), bare-soil index (Neves-Corvo) [CS]
4.4 Threshold: control pair (20-day, August 2025), set before viewing the change map [CS]
4.5 Patch rule (≥ 1 ha), water mask, increase split by stability [CS]
4.6 Reproducibility: manifests, hashes, CLI [CS]
4.7 Agreement with COS (method, not field truth) [CS; CM M21]
4.8 Super-resolution method for orchard work (DSen2 port, fallbacks, SHA-256 pinned weights) [PR 41, 43, 49]
4.9 Leaf-N comparison design: pre-registration, leave-one-orchard-out, held-out tests, canopy control [PR 46, 49, 65, 74]
Figures/tables: Figure: workflow diagram (draw from REPRODUCE.md steps). Table: input data, dates, sources and licences.

## 5. Results (numbers and figure list only; write the prose yourself)
5.1 Alqueva change 2018 → 2025: area by class, patch count, threshold sensitivity [CS manifests]
5.2 Neves-Corvo change 2018 → 2025 [CS manifests]
5.3 Agreement with COS 2018 and 2025 (class table) [CS]
5.4 Threshold sensitivity table [CS]
5.5 Super-resolution 2025 season: 20 orchards, 24 runs; DSen2 vs bilinear RMSE 65–91 vs 128–168 before the offset fix; after fix RMSE 48–65 [PR 43, 49]
5.6 Leaf N 2025: all orchards r −0.66; mature orchards r 0.37 (n = 13); held-out best r 0.56 [PR 46, 49]
5.7 Leaf N 2026 round 1 (pre-registered): leave-one-orchard-out r −0.17 (CI −0.43 to 0.12) [PR 65]
5.8 Leaf N 2026 round 2 (pre-registered): within-orchard r 0.59 (CI 0.38–0.75); shuffle 95th percentile 0.40; between orchards −0.23; best of 27 combinations 0.34; Wang-mirror −0.25 [PR 74]
5.9 Geometry checks: 16 of 20 orchard areas within 0.3 %; 3 self-crossing outlines understated [PR 60, 66, 69]
Figures/tables: Table 5.1 area by class (CS). Figure 5.1 change map (CS). Figure 5.2 threshold sensitivity curve (CS). Figure 5.3 season chart (outputs/s2-superres-2026-12-05/season-2025/). Figure 5.4 leaf-N scatter, held-out orchards (PR 74 output). Table 5.2 all leaf-N results with n and CI.
Honesty: never state r ≥ 0.8. Report r with its design and n.

## 6. Discussion (points and sources only)
6.1 What the threshold choice does (5.4)
6.2 Agreement with COS is agreement with another map
6.3 Leaf N: within-orchard signal weak; canopy dilution; no between-orchard skill [PR 65, 74]
6.4 Comparison with Wang et al. and Iberian papers [CM M05–M07, M14 (flag), M15; GAP G4]
6.5 Super-resolution vs bilinear baseline; no field test yet [PR 41, 43, 49; CM M11–M13]
6.6 Soil carbon: decade-scale change hard to detect [CM M08–M10]
6.7 Reproducibility as the main contribution [CS; GAP G5]

## 7. Limitations
7.1 One case per region, two dates [CS]
7.2 COS agreement, not field truth [CS]
7.3 Threshold is a choice [CS]
7.4 Leaf-N sample size: 17 orchards (2025); 50 zone samples (2026) [PR 46, 65]
7.5 Private lab data and GPS points are not public [PR 46, 65]
7.6 Model weights fetched at run time [PR 41]
7.7 Cause not shown [AGENTS rule]
7.8 Literature searches still open [GAP searches 1–4]

## 8. Future work
8.1 Sample-based area estimation with confidence intervals [GAP G4; CM M21]
8.2 Second independent check for Neves-Corvo [GAP G2]
8.3 Real leaf-N test at r ≥ 0.8 design: see outputs/s2-leaf-n-2026/README-ROUND2.md [PR 74]
8.4 Super-resolution against same-day orthophoto pairs [GAP G6; CM M13]
8.5 Scopus / WoS searches (CZU library) [GAP searches 1–4]

## 9. Conclusion (points only, written by you)
9.1 RQ1 answer pointer → 5.1, 5.4
9.2 RQ2 answer pointer → 4.6
9.3 RQ3 answer pointer → 5.8, 6.3

## 10. References
- Source list: thesis-literature/literature.bib (119 entries as of 6 Dec, Crossref-checked)
- Rule: every cited key resolves to a real DOI. Add nothing without a check.
- Check: `python -I thesis/tools/check_dois.py thesis/latex/references.bib out.json`

## Appendices
- A Repository map [docs/ folder listing]
- B APIs used [CS; catalogue sources]
- C Metadata [CS manifests]
- D Visualisations [CS figures]
- E Glossary [yours]
- F Acronyms [thesis/latex/chapters/appendix_f_acronyms.tex]

## Open items before writing
1. Supervisor confirmation of RQs (AGENTS §1).
2. Acta Hortic. vs Precision Agriculture Wang numbers: read both PDFs, cite each with its own n (see v6 flag).
3. Chakhar 28 % recall withdrawn; do not use.
4. Scopus / WoS searches need CZU library access.
5. Tesis PR 76/77 evidence table: cite EVIDENCE.csv for each claim.
