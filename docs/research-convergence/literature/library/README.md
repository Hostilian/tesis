# Private reading library (2026-12-06)

This folder supports the literature review only (CZU Directive 7/2026). It lists the papers to keep as full-text PDFs and records whether each one was obtained.

**The PDFs themselves are never committed.** They stay on Eren's laptop in `Downloads\thesis-papers\library` and in the private project files. Copyright stays with the publishers.

## Files

| File | What it holds |
|---|---|
| `selection.json` | The 267 papers to fetch: OpenAlex id, DOI, title, venue, programme, target file name, and why each one was picked. |
| `manifest.json` | Written by the fetch run, one line per paper: status, size, SHA-256, source URL and licence. Not present until the first run. |
| `../tools/fetch_library.py` | Fetches legal open-access copies through OpenAlex, with Unpaywall as a fallback. It uses only the Python standard library and can be re-run safely. |

## How the 267 papers were chosen

| Group | Papers | How chosen |
|---|---|---|
| Reading list (`role: bib`) | 119 | Every entry in `literature.bib`. |
| Citation neighbours (`role: new`) | 125 | From the [citation map](../citation-map/README.md) snapshot: the 25 most connected works per programme A–E (details below). |
| Gap-targeted (`role: gap`) | 23 | Crossref searches aimed at task B-07 and gaps G1–G7 in [GAP-ANALYSIS.md](../GAP-ANALYSIS.md). Each DOI was resolved in Crossref and OpenAlex on 6 Dec 2026. |

How the citation neighbours were ranked:
- A work's score is the number of reading-list papers that cite it, are cited by it or are listed as related to it.
- Links to ledger papers (P01–P19) add one point each.
- Only works with at least three such links qualify.

**Label: public observation.** A high score means a work is well connected to the reading list. It does not mean the work is relevant to the thesis. The neighbour list includes general classics (Random Forests, Adam, ResNet, VGG). They are cited widely but add little to a literature review.

## Open-access status at selection (OpenAlex, 6 Dec 2026)

| Group | Papers | Open access (any route) | With a direct PDF link |
|---|---|---|---|
| A, reading list | 26 | 19 | 19 |
| B, reading list | 27 | 17 | 12 |
| C, reading list | 19 | 16 | 15 |
| D, reading list | 20 | 15 | 14 |
| E, reading list | 27 | 16 | 14 |
| A, neighbours | 25 | 19 | 17 |
| B, neighbours | 25 | 12 | 8 |
| C, neighbours | 25 | 18 | 15 |
| D, neighbours | 25 | 21 | 17 |
| E, neighbours | 25 | 17 | 11 |
| **Total (bib + neighbours)** | **244** | **170** | **142** |

The 23 gap-targeted papers break down as follows:
- 16 are gold, diamond or green open access.
- 3 are hybrid.
- 4 are closed: Oliveira 2024, Arquero 2011, Queirós 2026 and Sun 2025.

The closed papers, and every open-access paper without a working PDF link, have to come through the CZU library login.

## Gap-targeted additions

| Gap or task | Paper | Why it matters |
|---|---|---|
| B-07 | Oliveira (2024). Modern almond production in Portugal: cultivar selection, orchards evolution, and flowering dynamics. *Scientia Horticulturae* 331, 113151. [doi](https://doi.org/10.1016/j.scienta.2024.113151) | A review covering Portuguese cultivars, the spread of modern orchards in Alentejo, and flowering dynamics. It is the most likely published source for an Alentejo almond calendar. Paywalled. |
| B-07 | Arroyo, Herencia & Capote (2022). Phenology, growth, and yield of almond cultivars under organic and conventional management in southwestern Spain. *Span. J. Agric. Res.* 20, e0901. [doi](https://doi.org/10.5424/sjar/2022203-18828) | Five cultivars (including Lauranne and Marcona), 2017–2021, irrigated Guadalquivir valley. Phenology recorded on the BBCH scale (Hack et al. 1992 is cited). Open access; only the abstract has been read so far. |
| B-07 | Prudencio, Martínez-Gómez & Dicenta (2018). *Scientia Horticulturae* 235, 39–46. [doi](https://doi.org/10.1016/j.scienta.2018.02.073) | Flowering of extra-late cultivars in cold and warm seasons, south-east Spain. |
| B-07 | Arquero et al. (2011). *Acta Horticulturae* 912, 95–97. [doi](https://doi.org/10.17660/ActaHortic.2011.912.12) | Flowering and maturation dates of early Spanish varieties. Only through ISHS. |
| B-07 | Freitas et al. (2023). *Climatic Change* 176, 89. [doi](https://doi.org/10.1007/s10584-023-03569-2) | Chill and heat accumulation for almond. Covers north-east Portugal, not Alentejo. |
| B-07 / G7 | Queirós et al. (2026). *Acta Horticulturae* 1457. [doi](https://doi.org/10.17660/ActaHortic.2026.1457.11) | Super high-density almond with Soleta and Lauranne. Only through ISHS. |
| G7 | Maldera et al. (2021), *Agronomy* 11, 1406; Maldera et al. (2023), *Agronomy* 13, 874 | Canopy structure in super high-density almond. Relevant when the orchard type differs from the open-vase Australian orchard in the Wang series. |
| G1 | do Nascimento et al. (online 2023; issue 2024). *Science of the Total Environment*. [doi](https://doi.org/10.1016/j.scitotenv.2023.168151) | Effects of the Alqueva irrigation scheme and climate on the Gabros de Beja aquifer. Background on Alqueva, not a satellite change study. |
| G2 | Riaza et al. (2011), *Remote Sensing* 3, 2166; Isgró et al. (2021), *Mine Water Environ.*; Isgró et al. (2026), *Science of Remote Sensing* 100516 | Hyperspectral and drone monitoring of mine drainage in the Spanish part of the Iberian Pyrite Belt. Neves-Corvo is in the same belt. These are the closest remote-sensing precedents found; none of them covers Neves-Corvo. |
| G3 | Khadka et al. (2021). *Remote Sensing* 13, 2079. [doi](https://doi.org/10.3390/rs13112079) | Change-point detection on pseudo-invariant calibration sites: change in places that should not change. This is a reference point for a threshold set from a no-change control. |
| G3 / D | Li & Roy (2017). *Remote Sensing* 9, 902. [doi](https://doi.org/10.3390/rs9090902) | Revisit intervals of Sentinel-2A/B and Landsat-8, which bound how close two control dates can be. |
| G6 | Salgueiro et al. (2021), *Remote Sensing* 13, 5007; Zabalza et al. (2022), *Remote Sensing* 14, 2890 | Super-resolution of Sentinel-2 bands from Iberian groups (Spain), not tested on orchards. |
| G6 | Ziaja et al. (2026), *ESWA* 135000; Cai et al. (2026), *Eur. J. Remote Sens.*; Sun et al. (2025), *COMPAG* 109897; Chanev et al. (2025), *Remote Sensing* 17, 957 | Super-resolution judged by how well a downstream task works (field boundaries, crop type, yield) rather than by image scores. This is the evaluation question G6 raises. |
| A | van Wesemael et al. (2023), *Remote Sensing* 15, 3464; Radočaj et al. (2024), *Agriculture* 14, 1005; Khazaei et al. (2025), *Can. J. Remote Sens.* | Recent reviews and an open Earth Engine tool for bare-soil composites. No Portuguese soil-lab study was found in this search either. |

## Status (6 Dec 2026, after the laptop run)

- **67 of 267 PDFs** are in the private library. By group: 39 from the reading list, 26 citation neighbours and 2 gap-targeted papers. See `manifest.json`.
- **200 are still missing**, listed best first in [STILL-MISSING.md](STILL-MISSING.md):
  - 76 have no open copy.
  - 63 were blocked by the publisher for automated download. MDPI, Elsevier and Wiley refuse scripts; a normal browser usually works.
  - 34 have no PDF link.
  - 25 links led to a web page instead of a PDF.
  - 2 failed with network errors.
- Several missing open-access papers have been read through their web pages instead. See the notes B9, B10, E7 and C-G6.
- [LITERATURE_SCAN_2026-12-06.md](LITERATURE_SCAN_2026-12-06.md) holds a separate keyword and citation scan: 44 sources mapped to RQ1–RQ3, all DOIs checked.
- University library licences usually forbid bulk or scripted downloading. Get paywalled papers through the CZU login one at a time, most important first.

## Access check (6 Dec 2026, CZU and Évora logins in Chrome)

[ACCESS-CHECK-2026-12-06.md](ACCESS-CHECK-2026-12-06.md) sorts the 200 missing papers by route, built by `tools/access_lists.py`:

- 3 are already held as private PDFs.
- 14 were fetched as PDFs through Eren's Universidade de Évora login: 7 IEEE, 6 Taylor & Francis, 1 Nature. They are in his Downloads folder.
- 159 can be downloaded now through the CZU login, b-on, or as open access. Elsevier ones wait until ScienceDirect lifts a temporary block on Eren's connection.
- 10 have a free legal copy elsewhere (CVF, arXiv, the authors' site, NASA, open access on Oxford Academic).
- 14 stay locked after every route: 4 Acta Horticulturae, 3 Science, 2 Nature subscription journals, 2 Oxford, 1 Cambridge, 1 Springer book chapter, 1 without DOI. They are split into request lists for [Paul](PAYWALLED-FOR-PAUL-2026-12-06.md) (programmes A, B, E: 12) and [Saad](PAYWALLED-FOR-SAAD-2026-12-06.md) (programmes C, D: 2).
