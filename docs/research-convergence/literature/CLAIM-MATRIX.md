# Claim-to-source matrix (W-A-11)

Literature-review support only. Each row is a statement a reader might want to use in chapter 2, the source that supports it, where in the source, and the limit on using it. "Basis" is how the locator was checked: `FT` full text (automated read, spot-check before citing), `AB` abstract or landing page, `CR` Crossref only. The nine claims already in [ledger.json](../ledger.json) (CL01–CL09) are not repeated.

| # | Claim | Source key | Locator | Basis | Limit |
|---|---|---|---|---|---|
| M01 | Alqueva permanent crops were mapped for 2018 with Sentinel-1/2 and random forest at overall accuracy 0.91. | `Quintela2025refining` | Abstract; §3.2 | FT | Single year; split type not stated. |
| M02 | In that map, almond F1 was 0.90 and "other permanent crops" F1 was 0.48. | `Quintela2025refining` | Abstract; §3.2 | FT | Test points may sit in the same parcels as training points. |
| M03 | Quintela et al.'s 2018 reference table is open under CC BY 4.0. | `Quintela2025refining` | Data Availability Statement; Zenodo 10.5281/zenodo.17077905 | FT | Code repository had no licence on 5 Dec 2026. |
| M04 | Irrigated olive in Alentejo expanded mostly onto rain-fed annual crops (63 %) and traditional olive (21 %), 1990–2017. | `Morgado2022drivers` | Abstract; §3.1 | FT | Land cover from COS 1990 and IACS/LPIS 2017 on a 1 km point grid, not from satellite images. |
| M05 | Wang et al.'s almond nitrogen orchard is about 1,200 ha in the Mallee region, Victoria, Australia, with 15 plots in 2020 and 2021. | `Wang2024monitoring`; `Wang2022evaluating` | p. 150–151; p. 3 | FT | One orchard. `Wang2024assessing` p. 4 gives 12 plots (2020) and 24 (2021) for the same campaigns. |
| M06 | Airborne chlorophyll + SIF explained leaf N with r² 0.91 (2020). | `Wang2024monitoring` | p. 153–154 | FT | Leave-one-out over 15 plots; no held-out orchard or year. |
| M07 | Sentinel-2 traits gave r² 0.79 (2020) and 0.72 (2021), RMSE 0.12 and 0.08 % leaf N. | `Wang2024assessing` | p. 16 | FT | Resolves the swapped RMSE in `Wang2024monitoring` pp. 153–154. Trained on airborne-map pixels. |
| M08 | Satellite soil-carbon *levels* can be mapped at R² about 0.6 under spatial cross-validation (Bavaria). | `Broeg2024spatiotemporal` | Table 2 | FT | One region; 0–15 cm. |
| M09 | Satellite-predicted soil-carbon *trends* matched measured trends at R² 0.16, and 10-year changes showed no significant correlation. | `Broeg2024spatiotemporal` | Abstract; §3.4 | FT | §3.4 gives 0.17. |
| M10 | Change exceeded prediction noise only after about 25–30 years of record. | `Broeg2024spatiotemporal` | §2.6.1, §4.3 | FT | Specific to that data and model. |
| M11 | On real Sentinel-2 field-boundary detection, transformer SR gained about 1–3 F1 points over bicubic; diffusion SR was worse than bicubic. | `Muhlhaus2026evaluating` | Table 5 | FT | One task, two tiles. |
| M12 | A diffusion SR model scored best on FID but worst on PSNR/SSIM. | `Muhlhaus2026evaluating` | Tables 2–3 | FT | Illustrates `Blau2018perception`. |
| M13 | OpenSR-test scores SR output for omission, improvement and hallucination against same-day high-resolution references. | `Aybar2024comprehensive` | §II–III | FT | RGB bands only; small datasets. |
| M14 | Irrigated vs rain-fed orchard classification in Albacete reached 88.4 % overall accuracy, but the reported counts imply about 28 % recall for irrigated parcels. | `Chakhar2024irrigation` | §3.3, Table 2 | FT | Recall computed from counts in the text; check Table 2. |
| M15 | Irrigated vs rain-fed olive with Sentinel-2 NDVI reached 0.80 accuracy with seven seasons and about 0.79 with three. | `GutierrezCabrera2025machine` | Table 2, Fig. 6 | FT | Labels assumed constant 2017–2024. |
| M16 | Sentinel-2 alone was too coarse to map contamination at the small Mostardeira mine site. | `Nogueira2023mapping` | §5.3 | FT | One site; validation qualitative. |
| M17 | SoilGrids 2.0 was trained on WoSIS plus about 42,000 restricted profiles including EU-LUCAS. | `Poggio2021soilgrids` | §2.1 | FT | So LUCAS is not independent of SoilGrids. |
| M18 | The SoilGrids authors state their cross-validation metrics cannot be guaranteed unbiased. | `Poggio2021soilgrids` | §3.3 | FT | — |
| M19 | LUCAS 2018 point data may only be published in aggregated form. | ESDAC licence page | Licence terms | AB | Not a journal source; cite with access date. |
| M20 | Portugal accounts for 4 % of almond remote-sensing studies (2010–2023); USA 51 %, Spain 26 %, Australia 11 %. | `Guimaraes2024remote` | §3.1 | FT | Review's own search (Scopus, WoS, 82 studies). |
| M21 | Change area should be estimated from a probability sample of reference points with confidence intervals, not from pixel counts. | `Olofsson2014good` | Whole paper | AB | Standard practice; read the full text before citing specifics. |
| M22 | A spatially separated test can show much lower skill than a random split for the same map model. | `Ploton2020spatial` | Abstract | AB | Counter-view in `Wadoux2021spatial`. |
| M23 | Sentinel-5P/TROPOMI measures atmospheric composition at kilometre scale, not surface reflectance. | `Veefkind2012tropomi` | Abstract | AB | — |
| M24 | Airborne chlorophyll + SIF explained almond leaf N with r² 0.95 over two years; chlorophyll alone r² 0.49. | `Wang2022evaluating` | p. 1; p. 11 | FT | 15 plots, one orchard; p. 11 also prints 0.96. Airborne only. |
| M25 | In a 107-tree Californian orchard, the best hyperspectral leaf-N model reached R² 0.25; most single indices did worse than the mean. | `Oswald20243d` | pp. 11–12, 15–16 | FT | One date, narrow high-N range (1.96–3.17 %). |
| M26 | At leaf level, protein absorption at 2100–2200 nm carries the N signal; a PROSPECT-PRO hybrid reached R² 0.54. | `Chakraborty2025integrating` | §3.1–3.2 | FT | Lab spectra, not images. |
| M27 | Irrigated almond near the Tejo and Guadiana covered about 6,000 ha bearing plus 6,000 ha young around 2021. | `Doll2021almond` | Abstract | AB | Full text not accessible via CZU. |
