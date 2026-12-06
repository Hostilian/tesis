# Full-text fact notes: papers obtained on 6 Dec 2026

Private. Literature-review support only (CZU Directive 7/2026). These are facts and sources, not results or discussion prose.

- **How:** text was extracted on Eren's laptop with `pdftotext -layout` from the 29 PDFs that became available on 6 Dec (see `library/RECONCILE-2026-12-06.md`), plus the INIAV almond manual.
- **What was read:** the abstract and results; numbers were searched in the first 6 pages. Page numbers are PDF pages.
- **Not yet done:** long reviews were read only at abstract level. Check every number against the PDF before citing it.
- **Authors:** titles come from `library/selection.json`, and authors were not checked against each PDF.
- **One false alarm:** the extractor read different authors for Maldera 2021. The Crossref-checked `literature.bib` entry `Maldera2021two` already lists Maldera, Vivaldi, Iglesias-Castellarnau and Camposeo, so the bib is right.

## B · Rouse 1973 (`B_new_Rouse1973monitoring`)
- Citation: Monitoring vegetation systems in the Great Plains with ERTS (1973), paper A20 in the proceedings of an ERTS symposium. No DOI.
- Scope: Great Plains rangeland. ERTS-1 MSS bands 5 and 7, corrected for sun angle; their band ratio compared with green biomass above ground.
- Findings: (p1) the ratio of MSS bands 5 and 7 tracks green biomass above ground (qualitative). (p5) the summary says the hypotheses were confirmed. The text read gives no coefficient.
- Relevance: where the band-ratio indices used in RQ1 (NDVI) come from. History only.

## E · Zhu & Woodcock 2014 (`E_Zhu2014continuous`)
- Citation: Continuous change detection and classification of land cover using all available Landsat data. DOI 10.1016/j.rse.2014.01.011.
- Scope: the CCDC algorithm.
- Findings: (p1) change detection: producer's accuracy 98%, user's accuracy 86% (spatial); temporal accuracy 80%. (p1) 16-class land-cover map, overall accuracy 90%. (p2) dropping images with more than 10% cloud would lose over 50% of the clear observations.
- Relevance: a benchmark for how to report change-detection accuracy (RQ1), and for using every clear scene (RQ2).

## D · Gao et al. 2006 (`D_Gao2006blending`)
- Citation: On the blending of the Landsat and MODIS surface reflectance: predicting daily Landsat surface reflectance. DOI 10.1109/tgrs.2006.872081.
- Scope: STARFM, which fuses Landsat and MODIS.
- Findings: (p6) patches with a radius above about 330 m were predicted well; below about 300 m, poorly. (p6) the test used circles of 500, 1000 and 2000 m.
- Relevance: a scale limit for mixed pixels. Supports the RQ3 caution at 10 m.

## B · Barnes et al. 2000 (`B_new_Barnes2000coincident`)
- Citation: Coincident detection of crop water stress, nitrogen status and canopy density using ground-based multispectral data. Proceedings, 5th International Conference on Precision Agriculture. No DOI.
- Scope: a 1999 cotton trial crossing water and nitrogen levels, Maricopa, Arizona. 1 ha field, 16 plots of 22 × 22 m, multispectral and thermal sensors.
- Findings: (p3) 4 treatments × 4 replicates. (p13) the indices 1-CCCI, RVI and CWSI separated low-N plots from low-water plots (qualitative).
- Relevance: N stress told apart from water stress at plot scale. Background for the leaf-N goal, not a validation.

## E · Lu et al. 2004 (`E_Lu2004change`)
- Citation: Change detection techniques. DOI 10.1080/0143116031000139863.
- Scope: review, 45 pages. Only the abstract was read.
- Findings: (p1) the abstract names image differencing, principal component analysis and post-classification comparison as the most common methods.
- Relevance: method background for the threshold-based differencing in RQ1.

## E · Pekel et al. 2016 (`E_Pekel2016high`)
- Citation: High-resolution mapping of global surface water and its long-term changes. DOI 10.1038/nature20584.
- Scope: global surface water, 1984–2015, from about three million Landsat images at 30 m.
- Findings: (p2) about 3% of land (4.46 million km²) was water at some point between March 1984 and October 2015. (p2) false water detections under 1%; under 5% of water missed. (p1) over 70% of the net permanent loss is in the Middle East and Central Asia.
- Relevance: an open, validated change product that reports its error rates. A model for RQ2 traceability.

## B · Camino et al. 2018 (`B_Camino2018improved`)
- Citation: Improved nitrogen retrievals with airborne-derived fluorescence and plant traits quantified from VNIR-SWIR hyperspectral imagery in the context of precision agriculture. DOI 10.1016/j.jag.2018.04.013.
- Scope: airborne solar-induced fluorescence (SIF) for nitrogen in semi-arid wheat.
- Findings: (p2) two blocks, of 300 plots (6 × 1.25 m) and 882 plots (7.5 × 1.25 m). (p3) band calibration for the airborne sensor. No accuracy figures were extracted.
- Relevance: SIF as an N indicator for the leaf-N model.

## B · Zarco-Tejada et al. 2018 (`B_new_ZarcoTejada2018previsual`)
- Citation: Previsual symptoms of Xylella fastidiosa infection revealed in spectral plant-trait alterations. DOI 10.1038/s41477-018-0189-7.
- Scope: Xylella infection in olive, detected from fluorescence before symptoms are visible.
- Findings: (p3) the SVM model reached 80.9% overall accuracy; the weakest index-based model 65.4%. (p1) high-resolution fluorescence detected infection with over 80% accuracy before visible symptoms.
- Relevance: early stress detection in olive at leaf and canopy scale. Supports the caution that 10 m pixels may miss decline within a pixel.

## B · Hank et al. 2018 (`B_new_Hank2018spaceborne`)
- Citation: Spaceborne imaging spectroscopy for sustainable agriculture: contributions and challenges. DOI 10.1007/s10712-018-9492-0.
- Scope: review, 38 pages. Only the abstract was read.
- Findings: (p4) the US market for satellite data in farming tripled over ten years (figure text).
- Relevance: context only.

## D · Claverie et al. 2018 (`D_Claverie2018harmonized`)
- Citation: The Harmonized Landsat and Sentinel-2 surface reflectance data set. DOI 10.1016/j.rse.2018.09.002.
- Scope: HLS surface reflectance, with three analysis-ready products: S10 (10/20/60 m), S30 (30 m, adjusted for view angle) and L30 (30 m Landsat).
- Findings: (p1) geolocation error at 90% confidence: 6.2 m for S10, 18.8 m for L30. (p1) L30 and S30 agree with MODIS MCD09CMG, the quality reference, to within about 11%.
- Relevance: a key reference for RQ2 (second source) and for the 10 m geolocation limit in RQ3.

## E · Zhu et al. 2019 (`E_new_Zhu2019benefits`)
- Citation: Benefits of the free and open Landsat data policy. DOI 10.1016/j.rse.2019.02.016. Title from the register; not checked against the PDF header.
- Scope: the US open-data policy; Landsat data have been free since 2008.
- Findings: (p1) citing Pekel et al.: about 180,000 km² of new permanent water and about 90,000 km² lost, from three million Landsat images.
- Relevance: the open-data argument for RQ2.

## E · Wulder et al. 2019 (`E_Wulder2019current`)
- Citation: Current status of Landsat program, science, and applications. DOI 10.1016/j.rse.2019.02.015.
- Scope: the status of the Landsat programme, 22 pages.
- Findings: (p2) at the time of writing, Landsat 9 was authorised for launch in December 2020.
- Relevance: background on the open Landsat archive, used alongside Sentinel-2 in RQ2.

## B · Mohammed et al. 2019 (`B_Mohammed2019remote`)
- Citation: Remote sensing of solar-induced chlorophyll fluorescence (SIF) in vegetation: 50 years of progress. DOI 10.1016/j.rse.2019.04.030.
- Scope: SIF review, 136 pages. Only the abstract was read.
- Findings: (p1) SIF is an optical signal that can be measured at every scale from the leaf to the satellite.
- Relevance: background for SIF features.

## C · Kingma & Ba 2015 (`C_new_Kingma2015adam`)
- Citation: Adam: a method for stochastic optimization. ICLR 2015, arXiv:1412.6980.
- Scope: the optimiser paper.
- Relevance: the optimiser to name in any model training. It is a method reference, not evidence.

## D · Xiao et al. 2019 (`D_new_Xiao2019remote`)
- Citation: Remote sensing of the terrestrial carbon cycle: a review of advances over 50 years. DOI 10.1016/j.rse.2019.111383.
- Scope: review, 132 pages. Only the abstract was read.
- Relevance: background only.

## B · Weiss et al. 2020 (`B_Weiss2020remote`)
- Citation: Remote sensing for agricultural applications: a meta-review. DOI 10.1016/j.rse.2019.111402.
- Scope: meta-review, 41 pages. Only the abstract was read; no numbers were extracted.
- Relevance: background for how the thesis frames agriculture.

## B · Berger et al. 2020 (`B_Berger2020crop`)
- Citation: Crop nitrogen monitoring: recent progress and principal developments in the context of imaging spectroscopy missions. DOI 10.1016/j.rse.2020.111758.
- Scope: review of crop N retrieval from hyperspectral data.
- Findings: (p3) leaf N is 0.3–6.4% of leaf dry weight. (p3) in C3 plants, Rubisco holds 15–30% of all leaf N. (p4) about 70% of leaf N is bound in the leaf's molecules; about 19% goes to light-harvesting complexes.
- Relevance: the physical basis of the leaf-N signal that the goal of r ≈ 0.8 depends on.

## C · Salgueiro Romero et al. 2020 (`C_SalgueiroRomero2020super`)
- Citation: Super-resolution of Sentinel-2 imagery using generative adversarial networks. DOI 10.3390/rs12152424.
- Scope: Sentinel-2 super-resolution trained on WorldView-class imagery.
- Findings: (p1) Sentinel-2 has four bands at 10 m; WorldView reaches about 1.2 m but is costly. (p2) background on CNN super-resolution of Sentinel-2.
- Relevance: a method source for super-resolution (programme C).

## A · Ploton et al. 2020 (`A_Ploton2020spatial`)
- Citation: Spatial validation reveals poor predictive performance of large-scale ecological mapping models. DOI 10.1038/s41467-020-18321-y.
- Scope: forest biomass models tested with random and with spatial validation.
- Findings: (p1) random validation overstates performance; spatial validation shows the models predict poorly. (p2) spatial autocorrelation reaches beyond 100 km, so randomly chosen test pixels are not independent of their neighbours. (p2) the sampled area is near 100,000 ha.
- Relevance: strong support for spatial (block) validation instead of random splits, for example in the leaf-N model.

## D · Jiao et al. 2021 (`D_new_Jiao2021multisensor`)
- Citation: Multi-sensor remote sensing for drought characterization: current status, opportunities and a roadmap for the future. DOI 10.1016/j.rse.2021.112313.
- Scope: drought review. Only the abstract was read.
- Relevance: background only.

## B · Maldera et al. 2021 (`B_gap_Maldera2021`, bib `Maldera2021two`)
- Citation: Two almond cultivars trained in a super-high density orchard show different growth, yield efficiencies and damages by mechanical harvesting. DOI 10.3390/agronomy11071406.
- Findings, as cited by the paper: (p1) super-high-density almond covers about 6,700 ha worldwide. (p1) a traditional orchard has under 350 trees/ha, at about 8 × 8 m. (p1) world almond production was 2.4 million t in 2018.
- Relevance: orchard geometry, tree spacing against the 10 m pixel (RQ3).

## A · Chen et al. 2021 (`A_new_Chen2021digital`)
- Citation: Digital mapping of GlobalSoilMap soil properties at a broad scale: a review. DOI 10.1016/j.geoderma.2021.115567.
- Scope: review of 244 articles, 2003–2021.
- Findings: (p1) 74.6% of the articles are applications, not method work. About 78% map soil organic carbon or organic matter. About 21.7% study deep soil (100–200 cm).
- Relevance: soil context only.

## D · Brown et al. 2022 (`D_Brown2022dynamic`)
- Citation: Dynamic World, near real-time global 10 m land use land cover mapping. DOI 10.1038/s41597-022-01307-4.
- Findings: (p1) land use and land cover at 10 m in near real time, from Sentinel-2 with deep learning. (p1) compared with MCD12Q1 (500 m), ESA CCI (300 m) and CGLS (100 m).
- Relevance: a candidate second source for RQ2. Check its class definitions before comparing it with COS.

## C · Michel et al. 2022 (`C_new_Michel2022senvens`)
- Citation: SEN2VENµS, a dataset for the training of Sentinel-2 super-resolution algorithms. DOI 10.3390/data7070096.
- Findings: (p2) 29 sites; 132,955 patches of 256 × 256 pixels at 5 m. (p2) covers 8 Sentinel-2 bands at 10 m and 20 m, with VENµS targets at 5 m.
- Relevance: ready-made training data for a Sentinel-2 super-resolution model. Check its licence before use.

## B · Wang et al. 2024 (`B_Wang2024monitoring`)
- Citation: Monitoring leaf nitrogen in almond orchards using airborne hyperspectral and Sentinel-2 imagery. Acta Horticulturae 1395. DOI 10.17660/actahortic.2024.1395.20.
- Scope: a 1,200 ha almond orchard in Victoria, Australia. Airborne hyperspectral imagery at 40 cm; Sentinel-2 bands resampled to 10 m.
- Findings: (p1) leaf N estimated with r² = 0.79 in 2020 and 0.72 in 2021. (p4) leaf N concentration: r² = 0.71 in 2020 and 0.50 in 2021. Check which of the two pairs is the Sentinel-2 result before citing.
- Relevance: the closest published match to the leaf-N goal: almond, leaf N, at 10 m. r² = 0.72 equals r ≈ 0.85, and r² = 0.50 equals r ≈ 0.71.

## C · Donike et al. 2025 (`C_new_Donike2025trustworthy`)
- Citation: Trustworthy super-resolution of multispectral Sentinel-2 imagery with latent diffusion. DOI 10.1109/jstars.2025.3542220.
- Findings: (p1) 4× enhancement of the Sentinel-2 RGB and NIR bands, from 10 m to 2.5 m. (p3) the loss is a weighted sum of wavelet, MAE, GAN and LPIPS terms.
- Relevance: a model reference for super-resolution. Check its reported metrics before citing a number.

## D · Gutiérrez-Cabrera et al. 2025 (`D_GutierrezCabrera2025machine`)
- Citation: A machine learning approach to generate high-resolution maps of irrigated olive groves. DOI 10.3390/land14051001.
- Scope: irrigated and rainfed olive groves, Villanueva de Córdoba, mapped from multi-temporal Sentinel-2 NDVI.
- Findings: (p1) XGBoost reaches 0.79 with about three seasons of data (the paper's own metric). (p3) olive is over 91% of land use in parts of the area. (p4) median parcel 0.50 ha, mean 2.08 ha; irrigated parcels average 3.81 ha, rainfed 2.80 ha.
- Relevance: the parcel sizes matter for RQ3: a 0.50 ha parcel holds about 50 Sentinel-2 pixels of 10 m.

## B · Sánchez-Virosta et al. 2025 (`B_SanchezVirosta2025remote`)
- Citation: Remote and proximal sensing assessment of water status and its correlation with yield on almond orchards in Southeast Spain. DOI 10.1007/s11119-025-10290-w.
- Scope: two almond orchards with contrasting irrigation, SE Spain, 2023. Drone multispectral and thermal imagery.
- Findings: (p1) the drone-based crop water stress index (CWSI) correlates with stem water potential, R² above 0.85.
- Relevance: a water-stress benchmark for almond. It is not an N result.

## B · Verrelst et al. 2026 (`B_Verrelst2026retrieval`)
- Citation: Retrieval of vegetation nitrogen from hyperspectral remote sensing: a critical review of recent methodological advances. DOI 10.3390/rs18183093.
- Scope: review of 2020–2026 work combining radiative transfer models with machine learning. Only the abstract was read.
- Relevance: a method guide for the leaf-N model.

## PT · INIAV almond manual (`INIAV_Amendoeira_manual.pdf`)
- Citation: Amendoeira: Manual de Boas Práticas de Fruticultura. INIAV, I.P., Estação Nacional de Fruticultura Vieira Natividade. No DOI; 13 pages, in Portuguese.
- Findings: (p1–2) the Alentejo is now Portugal's second-largest almond region (the manual citing INE 2019). (p4) phenological stages: bud swelling, flowering, petal fall, leaf fall, bud break. (p3) cultivars differ in chilling and heat needs, which splits them into early- and late-flowering groups. (p5) too much nitrogen pushes vegetative growth; the timing of post-harvest fertilisation is discussed.
- Relevance: almond phenology in the Alentejo, for choosing Sentinel-2 dates (gap B-07). No leaf-sampling or N-threshold tables were found.
