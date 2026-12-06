# Workstreams W-C and W-D: public dataset and research-group notes

Literature-review support only. Public web pages read on 5 December 2026. No contact made, no data downloaded. Private correspondence stays out of this public repository.

---

## W-D-02. LUCAS 2018 topsoil: what Portugal-specific data exists

Source: [ESDAC LUCAS 2018 topsoil page](https://esdac.jrc.ec.europa.eu/node/80774). Survey review: `Orgiazzi2017lucas`.

- 18,984 points EU-wide, CSV. Properties: pH (CaCl₂ and H₂O), organic carbon, CaCO₃, N, P, K, electrical conductivity, oxalate Fe and Al. Texture was released separately in March 2025.
- Depth: 0–20 cm for 18,744 points. **141 points in Portugal** also have organic carbon and CaCO₃ at 20–30 cm.
- The page does not give a per-country count. The Portuguese total still has to be counted from the CSV after access is granted.
- Access: free, but a request form is required.
- **Licence terms that affect this public repository:** the licence is personal and non-transferable, with no sub-licensing. Results must be aggregated so individual points cannot be identified, and maps may only be shown where sample locations cannot be detected. **So LUCAS point data must never be committed here or shown on the public site.** Only aggregated results may be published.

## W-D-03. SoilGrids and WoSIS: why they are not independent checks

Sources: `Poggio2021soilgrids` (read in full, [SOIL 7, 217–240](https://soil.copernicus.org/articles/7/217/2021/)); `Batjes2024providing` (WoSIS snapshot 2023, *Earth System Science Data* 16, 4735–4765, [doi:10.5194/essd-16-4735-2024](https://doi.org/10.5194/essd-16-4735-2024)).

- SoilGrids 2.0 was trained on the WoSIS snapshot (196,498 profiles) plus about 42,000 profiles under restricted licences, **including EU-LUCAS** (§2.1). Total about 240,000 profiles.
- Consequence: **LUCAS points, WoSIS profiles and SoilGrids maps are not independent of each other.** Comparing a model with SoilGrids at LUCAS points partly compares it with its own training data.
- SoilGrids validation: 10-fold cross-validation with folds assigned within equal-area hexagons (about 70,000 km² each). All layers of a profile stay in one fold (§2.1.3, §2.4.1). The authors say the metrics "can not be guaranteed" to be unbiased, and that a probability sample would be better but is not available (§3.3).
- About 34 % of profiles have unknown sampling dates (§3.1). SoilGrids is therefore not a map of any one year.
- Resolution 250 m; six depth intervals from 0–5 cm to 100–200 cm (§2.2).
- Headline accuracy: model efficiency 0.31 (coarse fragments) to 0.74 (bulk density); 90 % prediction intervals cover 88–92 % of observations (§3.3, Table 4).
- WoSIS 2023: about 228,000 profiles in 174 countries. Licences vary by provider (CC BY, CC BY-NC, or restricted). The Portugal count is in Table C1, which the reader could not see.

## W-C-10. Soil Chair and Montado Living Lab (University of Évora)

Public pages: [Soil Chair](https://med.uevora.pt/med-collaborations/45-soil-chair-regenerative-soil-practices), [LABscape](https://www.med.uevora.pt/med-units/52-labscape).

- **Soil Chair – Regenerative Soil Practices** ("Cátedra Solo"). Hosted by MED, University of Évora. The page lists Isabel Maria Oliveira Brito as the responsible researcher, "since 2026". The LABscape page describes it as a partnership with the company BOVICER on regenerative soil practices and conservation agriculture in the Alentejo. No remote sensing or open soil data are mentioned.
- **LABscape (Mediterranean Landscape Systems LAB)**, MED and CHANGE, University of Évora. Head: Teresa Pinto Correia. Research lines include monitoring and indicators, and soil and water. Listed expertise includes remote sensing and spatial modelling. Projects SOLVIT and SOLVO study soil restoration in vineyards and olive groves.
- **Montado Living Lab:** coordinated by Teresa Pinto Correia; 40 partners; aims to regenerate the montado agro-sylvo-pastoral system (per the LABscape page).

## W-C-11. Other Portuguese groups found through the literature

| Group | Why relevant | Source |
|---|---|---|
| ISA, University of Lisbon (Quintela, Campagnolo, Figueira) | Alqueva permanent-crop mapping with Sentinel-1/2; open 2018 reference data | `Quintela2025refining` |
| ISA / CEABN, University of Lisbon (Morgado and colleagues) | Irrigated olive expansion in Alentejo 1990–2017 | `Morgado2022drivers` |
| Institute of Earth Sciences, University of Évora (Nogueira and colleagues) | Sentinel-2 and drone mapping of mine soils | `Nogueira2023mapping` |
| UTAD, Vila Real (Guimarães, Sousa, Pádua and colleagues) | Systematic review of remote sensing in almond orchards | `Guimaraes2024remote` |
| University of Évora (Jamal, P19 author) | Sentinel and embedding-based soil carbon mapping in mainland Portugal | `Idrees2026comparative` |
| LNEG (Matos, Batista and colleagues) | Neves-Corvo and Pyrite Belt geology and geochemistry | `Pereira2021geology` |

Any contact with these groups needs Eren's explicit OK, and drafts stay private (the research repository no-send rule and AGENTS.md).

---

## Open literature tasks closed on 5 December

| Task | Source found | What it says | Basis |
|---|---|---|---|
| B-05 rootstock | `Bellvert2021remote` (Frontiers in Plant Science 12, 608967) | IRTA orchard, Lleida, Spain; cultivar Marinada on 10 rootstocks under three irrigation levels; airborne thermal + multispectral, energy-balance model. Cadaman and Garnem showed the highest vigour, water use and yield; Rootpac 20 and Rootpac R the lowest. Water use 1.8–8 mm/day by date and rootstock. | AB (open full text, PMC8006460) |
| D-06 sensor gaps | `Decorte2024missing` (Sensors 24, 2416) | About 1,500 soil-surface temperature IoT sensors, Flanders, 2021; 12 imputation methods compared. Matrix completion best: RMSE 0.304 at 10 % random missingness, 0.493 on a realistic gap pattern; mean imputation 4.259 at 10 %. | AB (open full text, PMC11053546) |
| D-09 cost-benefit | `Comincioli2025towards` (Ann. Public Coop. Econ. 96, 513–542) | Duero basin irrigation district, Spain; soil-moisture sensors at 96 hydrants plus crop shift: benefit–cost ratio 2.71 over 25 years (4 % financial, 3 % social discount rate). **In-ground sensors, not satellites.** No satellite-monitoring cost-benefit study for Iberian orchards was found. | AB (open repository copy) |
| B-07 phenology | — | No Alentejo almond phenology source found. One Portuguese MSc thesis (Elvas, 2017) gives olive flowering dates, not almond. Still open: needs INIAV or grower records. | — |
