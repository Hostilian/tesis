# Where the thesis can still be original: gap analysis from the literature

Prepared 5 December 2026. Literature-review support only (CZU Directive 7/2026). This file lists what published work has and has not done, next to what the thesis pipeline already does. It does not decide the thesis's contribution. That is for Eren and the supervisor.

Sources: the annotated lists in this folder and the full-text notes in [notes/](notes/). Thesis method facts come from [docs/case-study/REPRODUCE.md](../../case-study/REPRODUCE.md).

## What the thesis pipeline does today (from REPRODUCE.md)

- Two-date Sentinel-2 L2A index difference: NDVI for Alqueva, bare-soil index for Neves-Corvo, 2018 → 2025.
- Threshold set *before* looking at the change map: the smallest grid value at or above the 99th percentile of |difference| in a 20-day control pair (August 2025, same sensor).
- Patches of at least 1 ha kept; water masked; Alqueva increases split by May vs August 2025 stability.
- Agreement with DGT COS 2018v4 → 2025v1, described as agreement with another map, not field truth.

## Gap table

| # | Gap in the published work | Evidence | Does the thesis already touch it? | What would still be needed | Risk to a novelty claim |
|---|---|---|---|---|---|
| G1 | **No published multi-year change analysis of Alqueva permanent crops after 2018.** Quintela et al. (2025) classify one year (2018) and list multi-year validation as future work. Morgado et al. (2022) cover 1990–2017. | [E1](notes/E-fulltext-notes.md), [E4](notes/E-fulltext-notes.md) | Yes: 2018 → 2025 NDVI change. | State the 2018–2025 window explicitly as the gap. Optionally use Quintela's CC BY 4.0 2018 labels as a baseline for what was there at the start. | Medium. A search in Scopus/Web of Science through the CZU library is needed before writing "no study". Conference papers and theses may exist. |
| G2 | **No public satellite record of surface change at Neves-Corvo** in the journals searched. Literature found is geology and soil geochemistry. | [E3](notes/E-fulltext-notes.md) | Yes: bare-soil index change. | Same database search; LNEG and DGT grey literature. | Medium–low. Mining companies and consultancies may hold unpublished monitoring. |
| G3 | **Threshold choice in Iberian orchard studies is not tied to a no-change control.** The papers read use trained classifiers (Quintela, Chakhar, Gutiérrez-Cabrera) or k-means (Navarro). Chakhar uses a fixed ±0.5 dB radar rule. | [D notes](notes/D-fulltext-notes.md), [E1](notes/E-fulltext-notes.md) | Yes: control-pair threshold fixed before viewing results. | A short search of the change-detection literature for "no-change reference" or "pseudo-invariant" threshold methods, to place the control pair correctly. Do not call it new until that search is done. | High. Similar ideas exist in radiometric normalisation and CVA thresholding. Frame as a transparent, pre-registered choice, not an invention. |
| G4 | **Validation designs are weak in every Iberian orchard paper read.** None states a spatially separated test set; Quintela samples 4 points per 100 ha inside the same parcels with an 80/20 split; Chakhar's counts imply about 28 % recall for irrigated parcels. | [D notes](notes/D-fulltext-notes.md), [E1](notes/E-fulltext-notes.md) | Partly: COS agreement plus a control pair. | Sample-based area estimation with confidence intervals following `Olofsson2014good`, on a probability sample of points photo-interpreted from DGT orthophotos. | Low as a method (it is standard practice), but it would make the thesis's area figures more defensible than those in the Iberian papers. |
| G5 | **Open, traceable pipelines are rare.** Of the five Iberian/Portuguese papers read, one shares data under an open licence (Quintela, CC BY 4.0) and its code repository has no licence. The others give data "on request" or "in the article" and no code. | [D notes](notes/D-fulltext-notes.md), [E notes](notes/E-fulltext-notes.md) | Yes: hashed manifests, CLI reruns, public site. | Nothing new; cite this contrast in the literature review. | Low. Reproducibility is the registered thesis aim. |
| G6 | **Sentinel-2 super-resolution has not been tested on Portuguese orchards or against Portuguese orthophotos.** The one downstream test found (Mühlhaus 2026) is field boundaries in Europe, with 1–3 F1 points gain for transformers and a loss for diffusion. | [C notes](notes/C-fulltext-notes.md) | No (programme C, outside the registered thesis). | Same-day Sentinel-2 / DGT orthophoto pairs and `opensr-test`. Needs orthophoto licence and dates. | Medium. Large groups (ESA OpenSR) are active; a small, local evaluation is feasible but narrow. |
| G7 | **Almond leaf-N models from Sentinel-2 have not been tested outside the Victoria, Australia orchard.** The Wang series uses one orchard, 15 plots, two years, leave-one-out validation. | [B notes](notes/B-fulltext-notes.md) | No. | Permitted, dated Portuguese leaf-N lab data with matching imagery. | Low for novelty, high for feasibility: without lab data it cannot be done. |
| G8 | **Satellite soil-carbon change is undetectable over short windows.** Broeg et al. needed 25–30 years before change exceeded prediction noise; decade-scale change showed no correlation. | [A notes](notes/A-fulltext-notes.md) | No. | — | This is a limit to cite, not a gap to fill. It argues against adding a 2018 → 2025 soil-carbon change claim. |

## What the literature says the thesis should *not* claim

- First to map Alqueva orchards from Sentinel data (Quintela 2025 did, for 2018).
- First to apply Sentinel-2 to soil carbon in Portugal (Farzamian 2025, P07; Idrees 2026, P19).
- That a change flag shows *why* land changed (no paper read attributes cause from spectral change alone).
- Any accuracy figure from the Wang Sentinel-2 model with RMSE attached, until the year swap in the Acta Hort. paper is resolved.

## Searches still to run (need CZU library access)

1. Scopus / Web of Science: ("Alqueva" OR "EFMA") AND (Sentinel OR Landsat) AND (change OR "time series"), 2018–2026.
2. Same for "Neves-Corvo" OR "Neves Corvo".
3. Change-detection threshold from a no-change or pseudo-invariant reference (for G3).
4. Portuguese master's theses (RCAAP repository) on Alqueva land-cover change.
