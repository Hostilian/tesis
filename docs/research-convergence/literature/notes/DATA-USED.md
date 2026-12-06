# What data the key almond-nitrogen papers used

Literature-review support only. Facts copied from the papers' own methods sections, read on 6 December 2026 from full-text copies kept outside this repository. **Label: public observation** (what each paper reports). Nothing here was measured or repeated by us.

The citation links for the same papers are in [../citation-map/KEY-PAPERS.md](../citation-map/KEY-PAPERS.md). Datasets and data papers cited by any bib paper are listed in [../citation-map/DATASETS.md](../citation-map/DATASETS.md).

## Read in full

| | P01 `Wang2022evaluating` | P03 `Wang2024assessing` | P17 `Oswald20243d` |
|---|---|---|---|
| Site | Commercial almond orchard, north-west Victoria, Australia; about 1,240 ha (Section 2.1); sandy loam; planted 2006–2007 | Same orchard as P01 | 55 ha almond orchard, Woodland, California; planted 2012 |
| Varieties | Nonpareil 50 %, Carmel 33 %, Price 17 % | Same | Nonpareil and Monterey |
| Seasons | 2019/20 and 2020/21, pre-harvest | Mid-February 2020 and early February 2021 | July 2022 |
| Ground data | 15 plots; 4 trees per plot (2 Nonpareil, 2 Carmel); 20 leaves per tree with Dualex 4, FluorPen FP 110 and PolyPen RP 410; leaf samples to the lab | 12 plots in both years plus 12 more plots (Section 2.1) | 107 trees chosen across four NDVI classes from Planet imagery; 5–6 leaves per tree; Kjeldahl N at a commercial lab (Tulare, CA); 741 leaves measured with an integrating sphere |
| Remote sensing | Airborne Micro-Hyperspec VNIR E-Series (Headwall) and FLIR A655sc thermal camera; thermal mosaic at 60 cm | Sentinel-2B (13 Feb 2020) and Sentinel-2A (23 Jan 2021), L1C converted to L2A with Sen2Cor 2.8.0, 20 m and 60 m bands resampled to 10 m in R; airborne hyperspectral mosaic as the benchmark | Drone hyperspectral: Resonon Pika L (400–1000 nm, 281 bands) on a DJI Matrice 600 at 100 m; Ocean Optics Flame S for irradiance |
| Models | FluSAIL radiative transfer model; chlorophyll (Cab) and solar-induced fluorescence (SIF) | FluSAIL inversion for Cab, leaf water (Cw) and dry matter (Cdm); 16 vegetation indices | PROSPECT-PRO / PROSPECT-D at leaf level; 3D ray tracing at canopy level; PLS, Cubist and XGBoost in R |
| Management facts given | N fertiliser 326 kg/ha (2019/20) and 330 kg/ha (2020/21); irrigation 11,465 and 12,795 m³/ha | Per-variety fertigation in 2020/21: Nonpareil 318.7 kg N/ha, Carmel and Price 340.7 kg N/ha | Not stated in the sections read |

## Not read in full yet

| Paper | What is known now | Where |
|---|---|---|
| P02 `Wang2024monitoring` (Acta Hort. 1395) | Abstract only: Sentinel-2 traits against airborne N estimates, same group | rota-unica-rd `docs/execution/results/david-nitrogen-questions-evidence-2026-12-05.md` |
| P18 `Chakraborty2025integrating` | Same California group as P17 (Pourreza, Brown, Khalsa are co-authors of both); leaf-level hyperspectral radiative transfer plus machine learning, per the title. Not read | [../B-almond-nitrogen.md](../B-almond-nitrogen.md) item 15 |
| `Morgado2022drivers` | Irrigated olive expansion in Alentejo 1990–2017; summary page only, so the land-cover data source is still unknown | [E-fulltext-notes.md](E-fulltext-notes.md) |
| `Doll2021almond` (Acta Hort. 1327) | Almond planting trends and production challenges in Portugal; found 6 Dec, not read | Crossref record in [../crossref_check.json](../crossref_check.json) |
