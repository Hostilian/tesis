# Programme E: full-text reading notes

Literature-review support only (CZU Directive 7/2026). These are notes on what published papers did and reported. They are not thesis results.

**How these notes were made.** On 5 December 2026 the open-access publisher HTML of each paper was read with an automated web reader, and the reader was asked for methods, numbers and section references. Numbers below are what the paper reports. Each needs a spot-check against the PDF (page, table) before it goes into the thesis. Where the reader could not see a table, the note says so.

---

## E1. Quintela, Campagnolo & Figueira (2025), Alqueva permanent crops

*Refining European crop mapping classification through the integration of permanent crops: a case study in rapidly transitioning irrigated landscapes induced by dam construction.* Remote Sensing 17, 3979. [doi:10.3390/rs17243979](https://doi.org/10.3390/rs17243979). Key `Quintela2025refining`.

**Study area and time**
- Area of influence of the Alqueva dam (EFMA), Alentejo, limited to land the EU Crop Map labels "woodland and shrubland" (§2.1, Fig. 1).
- Context given by the authors: dam completed 2002; reservoir about 25,000 ha; irrigated area about 130,000 ha, about 165,000 ha planned (§1).
- **One year only: 2018** (§2.2–2.3).

**Data**
- Sentinel-1 GRD, IW mode: VV, VH and their ratio; monthly composites for Jan–Dec 2018; 36 layers; no terrain correction (§2.3–2.4, App. A).
- Sentinel-2 L2A, no cloud-cover filter, Cloud Score+ mask (pixels below 0.6 removed); monthly medians of B3, B4, B8, B8A, B11, B12; indices NDVI, NDBI, NDWI, NBR, NDMIR; gaps filled by linear interpolation; 60 layers (§2.4).
- Texture: 3×3 standard deviation of 8 annual-mean products; 8 layers. Total 104 inputs (§2.4, §3.1). §2.5.1 says 96, which is the count without texture.

**Labels**
- 6,349 parcels over 1 ha from the 2018 IFAP parcel system (SIP), photo-interpreted with Google Earth Pro, DGT 2018 orthophotos, Street View, iSIP polygons and COS 2018 (§2.2).
- Random points at about 4 per 100 ha: 25,398 samples (§2.2).
- Eight classes: vineyard; almond grove; traditional olive; high-density olive; super-high-density olive; other permanent crops; forest; other occupations (§2.2, Table A1).

**Model and validation**
- Random forest (scikit-learn), grid search with cross-validation on the training set; Google Earth Engine for data (§2.4–2.5).
- 80/20 train/test split (§2.5.1). **The paper does not say whether the split was random or spatial, or whether points from one parcel can fall in both sets.** With 4 points per 100 ha inside the same parcels, test points may sit next to training points.

**Reported results (test set)**
- Overall accuracy 0.91 (abstract, §4.2).
- F1: forest 0.96; almond 0.90; olive classes 0.78–0.90; vineyard 0.71; other permanent crops 0.48; other occupations 0.40 (abstract, §3.2). Super-high-density olive producer's accuracy 0.72 (§4.2). The per-class table (Table 3) was not visible to the reader.
- With 5 % of training data: overall accuracy still ≥ 0.83, but almond F1 fell to 0.65 and vineyard to 0.18 (§3.3, Fig. 4).
- Against COS 2018: correspondence of 72 % for vineyard, 73 % for forest, 49 % for other permanent crops. COS does not separate olive systems. The authors say this is not a formal validation (§3.4, §4.3).

**Limitations the authors state:** class imbalance; confusion of traditional olive with forest; patchy young plantations; **single year**; COS comparison is not validation (§4.4–4.5).

**Future work they propose:** feature selection, new training-data collection, **validation across several years**, transfer to other regions (§4.5, Conclusions).

**Availability**
- Training table on Zenodo, [doi:10.5281/zenodo.17077905](https://doi.org/10.5281/zenodo.17077905), **CC BY 4.0** (reuse allowed with attribution).
- Code: [github.com/PivotDoMonte/permanent-crop-mapping](https://github.com/PivotDoMonte/permanent-crop-mapping). On 5 December 2026 the repository showed **no licence file**, so the code can be read but not copied without the authors' permission.

**Internal inconsistencies to check before citing:** 96 vs 104 features; §2.3 mentions SLC products but only GRD is used; NDMIR also called "NBR2" in the text.

**Relevance to the thesis:** direct prior art for mapping what grows in the Alqueva area. It is a land-cover classification for 2018, not a change analysis. See [GAP-ANALYSIS.md](../GAP-ANALYSIS.md).

---

## E2. Nogueira et al. (2023), Mostardeira mine

*Mapping the mine: combining portable X-ray fluorescence, spectroradiometry, UAV, and Sentinel-2 images to identify contaminated soils.* Remote Sensing 15, 5295. [doi:10.3390/rs15225295](https://doi.org/10.3390/rs15225295). Key `Nogueira2023mapping`.

- Site: abandoned Mostardeira copper mine, Ossa-Morena Zone (not the Iberian Pyrite Belt, not Neves-Corvo). The Sentinel-2 crop is 89 × 52 pixels at 10 m, about 0.9 × 0.5 km (§3.4).
- One Sentinel-2 L2A scene, 3 July 2021, tile T29SPD; band ratios for iron oxides and gossan; PCA (§3.4, §4.3).
- Ground data: 199 pXRF analyses over 5 campaigns (10 elements) at 47 point sites; about 4,500 field spectra, 350–1000 nm (§3.1–3.3).
- Abstract-reported means: As 1,239 ppm, Cu 435 ppm.
- UAV RGB + 5-band multispectral at 100 m altitude; random forest trained on 10 % of pixels, tested on 90 %; a confusion matrix was computed but **no accuracy figure is reported** (§3.6, §4.4.3).
- Authors' limits: Sentinel-2 too coarse for a site this small (§5.3); pXRF is screening only (§6).
- Data: "available on request due to privacy or ethical restrictions."
- Neves-Corvo appears only in the title of reference 5 (Pelica et al., 2018).

**Relevance:** shows that Sentinel-2 alone is weak at small mine sites; the authors needed ground chemistry and drone imagery. Supports keeping the Neves-Corvo case to "where the surface changed", not "what it is made of".

---

## E3. Neves-Corvo: what the search found

No peer-reviewed remote-sensing study of Neves-Corvo was found on 5 December 2026. The literature found is geology and geochemistry:

- Pereira et al. (2021), *Geological Magazine* 158, 1253–1268, [doi:10.1017/S0016756820001284](https://doi.org/10.1017/S0016756820001284), key `Pereira2021geology`: geology of new sulphide finds at Semblana, Rosa Magra and Monte Branco. Uses drill holes and geophysics, no satellite data.
- Batista et al. (2019), EGU abstract EGU2019-14699: soil geochemistry over the Lombador deposit, 50 points. No remote sensing.

This absence is itself a finding for the literature review: a public, repeatable satellite record of surface change at Neves-Corvo does not appear to exist in the journals searched. Search again in Scopus or Web of Science through the CZU library before stating it in the thesis.

---

## E4. Olive and orchard expansion: related work found on 5 December

| Source | What it did | Satellite change map? | Note |
|---|---|---|---|
| Morgado et al. (2022), *Landscape and Urban Planning* 225, 104429, [doi:10.1016/j.landurbplan.2022.104429](https://doi.org/10.1016/j.landurbplan.2022.104429). Key `Morgado2022drivers`. Basis: FT (open access, CC licence; read 6 Dec 2026). | Irrigated olive expansion in about 13,500 km² of Alentejo, 1990–2017, its drivers and effects on farmland birds. Irrigated olive went from about 0 to about 6 % of points (749 of 12,091); 63 % came from rain-fed annual crops and 21 % from rain-fed olive (§3.1). Drivers (binomial GLM, 10,765 points): public irrigation × farm size, soil pH, earlier irrigated crop; montado and Natura 2000 lowered the odds. Pseudo R² 0.22, AUC 0.85 (§3.2). Alqueva irrigation covers about 9 % of the area (§2.1). | **No.** Land cover per point (50 m buffer, 1 km grid) from COS 1990 (gaps from CORINE 1990) and IACS/LPIS 2017 plus COS 2015 (§2.2). | Uses the same DGT COS maps as the thesis. Covers the period *before* the 2018–2025 window. |
| Murteira, Morais & Novais (2024), book chapter, [doi:10.1007/978-3-031-57956-1_32](https://doi.org/10.1007/978-3-031-57956-1_32). Key `Murteira2024agricultural`. Basis: FT (University of Évora repository copy). | Water quality in Alqueva-area reservoirs, 2010–2019, and olive share of land from EDIA yearbooks (olive 44 % of Alqueva block land cover, 21 % intensive). | No. Uses EDIA statistics. | EDIA yearbooks are an independent, non-satellite source of crop areas per year. Possible cross-check for E-02. |
| Navarro, Wirkus & Dubovyk (2022/2023), *Remote Sensing* 15, 50, [doi:10.3390/rs15010050](https://doi.org/10.3390/rs15010050). Key `Navarro2022spatio`. Basis: FT. | Olive intensification in the Saïss plain, Morocco, 2010 vs 2020, RapidEye and PlanetScope at 5 m, unsupervised k-means, two-date differencing. 5,315 ha newly planted; 4,797 ha given up (§3.2). | Yes, two dates. | Closest method analogue to the thesis (two-date olive change), but commercial imagery and Morocco. Code on GitHub (`rbcnavarro/olive_intensification`). Validation: Google Earth photo-checks, no field data. Abstract and §3.3.2 disagree on one accuracy value (0.94 vs 0.96). |
| Pereira et al. (2021), *Geological Magazine* 158, 1253–1268, [doi:10.1017/S0016756820001284](https://doi.org/10.1017/S0016756820001284). Key `Pereira2021geology`. | Neves-Corvo region geology (see E3). | No. | Crossref-checked. |

---

## E5. Portuguese grey literature found (no DOI; cite as report or thesis)

- **Quental, L. et al. (2020).** *Deteção remota multiespectral e hiperespetral como fonte de conhecimento no sector português da Faixa Piritosa Ibérica.* Comunicações Geológicas 107 (Especial III), 21–39 ([CORE copy](https://core.ac.uk/download/344684723.pdf)). Uses Landsat ETM+ (2000), QuickBird (2004) and a 2017 Sentinel-2 mosaic at São Domingos, Aljustrel and across the Portuguese Pyrite Belt. Neves-Corvo is named only as an area under exploration; **no remote-sensing results for Neves-Corvo**. Closest Portuguese precedent for satellite work on Pyrite Belt mines (E-03).
- **Louro, F. J. A. S. S. (2024).** *Validação da utilização do CCDC em séries temporais Sentinel-2 para a deteção de desflorestação em Portugal.* MSc thesis, NOVA IMS, Universidade NOVA de Lisboa ([RUN copy](https://run.unl.pt/bitstream/10362/178582/1/TSIG3903.pdf)). CCDC on Sentinel-2 NDVI, 2021–2023, 300 eucalyptus stands; stand-level accuracy 0.91, F1 0.86. Not about orchards, but a Portuguese, Sentinel-2 test of CCDC (`Zhu2014continuous`) for E-07.

## E6. Search log, 5 December 2026 (web search; not a systematic database search)

| Query theme | Hits that matter | Result |
|---|---|---|
| Alqueva / EFMA + Sentinel/Landsat + change, incl. Portuguese theses | Quintela 2025; Morgado 2022 (1990–2017); Louro 2024 (not Alqueva) | No post-2018 Alqueva change study found |
| Neves-Corvo + remote sensing | Pereira 2021, Batista 2019 (geology); Quental 2020 (other Pyrite Belt mines); Nogueira 2023 (other mine) | No Neves-Corvo remote-sensing study found |
| Threshold from a no-change reference | Teaching material and unsupervised CD papers; nothing Iberian | Needs a proper database search (G3) |

## E7. Iberian Pyrite Belt remote sensing and no-change references (G2, G3)

Added 6 Dec 2026 from the library gap search. All three papers were read through their full-text web pages. Basis: FT.

| Paper | What it does | Relevance |
|---|---|---|
| Riaza et al. (2011), *Remote Sensing* 3, 2166, [doi:10.3390/rs3102166](https://doi.org/10.3390/rs3102166) | Airborne HyMap hyperspectral imaging over several years at a mine site in Huelva, Spain, in the Iberian Pyrite Belt. Maps salt efflorescence and sulfide oxidation stages on mine waste and links them to acid drainage and the annual climate. | The oldest repeat-image record of mine waste in the same geological belt as Neves-Corvo. It uses airborne hyperspectral data, not free satellite data. G2: the Spanish side of the belt has been monitored; no paper found covers Neves-Corvo. |
| Isgró et al. (2026), *Science of Remote Sensing* 100516, [doi:10.1016/j.srs.2026.100516](https://doi.org/10.1016/j.srs.2026.100516) | Drone hyperspectral imaging plus machine learning to estimate pH, sulfate and iron in nine acid-drainage water bodies at Tharsis and Lagunazo, Spain. Best R²: 0.952 for pH (MLP), 0.861 for Fe and 0.880 for sulfate (random forest with LASSO-selected features). | Shows that the active research at Iberian Pyrite Belt mines uses drone and airborne hyperspectral sensors at site scale. A 10 m Sentinel-2 change record of a whole mine is a different and coarser question. Its reference list points to Farahnakian et al. (2024), *Remote Sensing* 16, 4680, [doi:10.3390/rs16244680](https://doi.org/10.3390/rs16244680): acid-drainage mapping with Sentinel-2 and WorldView-3 (outside Iberia; not yet read). |
| Khadka et al. (2021), *Remote Sensing* 13, 2079, [doi:10.3390/rs13112079](https://doi.org/10.3390/rs13112079) | Tests whether pseudo-invariant calibration sites (desert sites assumed not to change) really stay stable. Builds a 20-year top-of-atmosphere reflectance series from Landsat-7/8, MODIS and Sentinel-2A, then applies inverse-variance weighting and the sequential Mann–Kendall test. Finds significant trends and abrupt shifts at sites assumed to be invariant. | G3: a published case where a "no-change" reference itself changes. This matters for any threshold set from a no-change control pair. The paper also uses a ±1σ rule to flag outlier scenes before inspecting them by eye. |
