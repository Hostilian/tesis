# Programme E: geospatial change detection, annotated reading list

Literature-review support only, for tasks E-01 to E-09. This programme is closest to the registered thesis (Alqueva and Neves-Corvo case studies), so most of chapter 2 will draw on it. Not results. Every DOI resolved in Crossref on 5 December 2026 with a matching title ([crossref_check.json](crossref_check.json)). Basis codes as in [A-soil-properties.md](A-soil-properties.md).

## 1. Portuguese prior work (E-02, E-03)

1. **Quintela, Campagnolo & Figueira (2025).** Refining European crop mapping classification through the integration of permanent crops: a case study in rapidly transitioning irrigated landscapes induced by dam construction. *Remote Sensing* 17, 3979. [doi:10.3390/rs17243979](https://doi.org/10.3390/rs17243979). Key `Quintela2025refining`. Basis: AB.
   **The most important new find for E-02.** It studies the Alqueva irrigation area (EFMA) with Sentinel-1 and Sentinel-2 for 2018, and compares against the EU Crop Map 2018 and COS 2018. Abstract-reported: 91 % overall accuracy; almond F1 0.90; olive systems F1 ≥ 0.78; other permanent crops F1 0.48. The reference data are on Zenodo. Consequences: (a) the thesis cannot claim to be first to map Alqueva orchards from Sentinel data; (b) the open reference set may serve as an independent check for E-08 (licence to confirm); (c) the authors are at the University of Lisbon (ISA), a possible academic contact for W-C.
2. **Nogueira et al. (2023).** Mapping the mine: combining portable X-ray fluorescence, spectroradiometry, UAV, and Sentinel-2 images to identify contaminated soils — application to the Mostardeira mine (Portugal). *Remote Sensing* 15, 5295. [doi:10.3390/rs15225295](https://doi.org/10.3390/rs15225295). Key `Nogueira2023mapping`. Basis: AB.
   A different mine (abandoned Mostardeira copper mine, Ossa-Morena Zone), not Neves-Corvo. Useful for E-03 as a Portuguese example of linking Sentinel-2 bare-surface signals to ground chemistry. University of Évora group.
3. **Maus et al. (2020).** A global-scale data set of mining areas. *Scientific Data* 7, 289. [doi:10.1038/s41597-020-00624-w](https://doi.org/10.1038/s41597-020-00624-w). Key `Maus2020global`. Basis: AB.
   Hand-digitised mine polygons from satellite imagery worldwide. Check whether Neves-Corvo is included; if so, it is a free reference outline for E-03.

## 2. Change-detection methods: from two dates to full time series (E-06, E-07)

4. **Singh (1989).** Digital change detection techniques using remotely-sensed data. *International Journal of Remote Sensing* 10, 989–1003. [doi:10.1080/01431168908903939](https://doi.org/10.1080/01431168908903939). Key `Singh1989digital`. Basis: AB.
5. **Lu et al. (2004).** Change detection techniques. *International Journal of Remote Sensing* 25, 2365–2401. [doi:10.1080/0143116031000139863](https://doi.org/10.1080/0143116031000139863). Key `Lu2004change`. Basis: AB.
   Items 4–5 are the classic reviews of two-date methods (image differencing, ratioing, post-classification comparison). The thesis's 2018 → 2025 NDVI difference with a threshold is in this family; cite them to place the method.
6. **Tucker (1979).** Red and photographic infrared linear combinations for monitoring vegetation. *Remote Sensing of Environment* 8, 127–150. [doi:10.1016/0034-4257(79)90013-0](https://doi.org/10.1016/0034-4257(79)90013-0). Key `Tucker1979red`. Basis: AB.
   The standard citation for NDVI.
7. **Verbesselt et al. (2010).** Detecting trend and seasonal changes in satellite image time series (BFAST). *Remote Sensing of Environment* 114, 106–115. [doi:10.1016/j.rse.2009.08.014](https://doi.org/10.1016/j.rse.2009.08.014). Key `Verbesselt2010detecting`. Basis: AB.
8. **Kennedy, Yang & Cohen (2010).** Detecting trends in forest disturbance and recovery using yearly Landsat time series: 1. LandTrendr. *Remote Sensing of Environment* 114, 2897–2910. [doi:10.1016/j.rse.2010.07.008](https://doi.org/10.1016/j.rse.2010.07.008). Key `Kennedy2010detecting`. Basis: AB.
9. **Zhu & Woodcock (2014).** Continuous change detection and classification of land cover using all available Landsat data (CCDC). *Remote Sensing of Environment* 144, 152–171. [doi:10.1016/j.rse.2014.01.011](https://doi.org/10.1016/j.rse.2014.01.011). Key `Zhu2014continuous`. Basis: AB.
10. **Zhu (2017).** Change detection using Landsat time series: a review of frequencies, preprocessing, algorithms, and applications. *ISPRS Journal of Photogrammetry and Remote Sensing* 130, 370–384. [doi:10.1016/j.isprsjprs.2017.06.013](https://doi.org/10.1016/j.isprsjprs.2017.06.013). Key `Zhu2017change`. Basis: AB.
    Items 7–10 are the main time-series methods. BFAST splits a series into trend, season and breaks; LandTrendr fits straight segments to yearly values; CCDC fits harmonic models and flags departures. All have open implementations (R `bfast`; LandTrendr and CCDC in Google Earth Engine). They answer *when* a change happened, which a two-date difference cannot. Zhu (2017) is the best single review.
11. **Killick, Fearnhead & Eckley (2012).** Optimal detection of changepoints with a linear computational cost (PELT). *Journal of the American Statistical Association* 107, 1590–1598. [doi:10.1080/01621459.2012.737745](https://doi.org/10.1080/01621459.2012.737745). Key `Killick2012optimal`. Basis: AB.
    General statistical change-point method, implemented in the R `changepoint` and Python `ruptures` packages. A model-light alternative to items 7–9 for E-07.
12. **Chandola, Banerjee & Kumar (2009).** Anomaly detection: a survey. *ACM Computing Surveys* 41(3), article 15. [doi:10.1145/1541880.1541882](https://doi.org/10.1145/1541880.1541882). Key `Chandola2009anomaly`. Basis: AB.
13. **Liu, Ting & Zhou (2008).** Isolation forest. *Proc. 8th IEEE International Conference on Data Mining*, 413–422. [doi:10.1109/ICDM.2008.17](https://doi.org/10.1109/ICDM.2008.17). Key `Liu2008isolation`. Basis: AB.
    Items 12–13 cover E-06. Isolation forest is in scikit-learn. Note the vocabulary rule in `docs/WRITING_STYLE.md`: the thesis says "candidate change", not "anomaly", for its own flags.
14. **Benjamini & Hochberg (1995).** Controlling the false discovery rate: a practical and powerful approach to multiple testing. *Journal of the Royal Statistical Society Series B* 57, 289–300. [doi:10.1111/j.2517-6161.1995.tb02031.x](https://doi.org/10.1111/j.2517-6161.1995.tb02031.x). Key `Benjamini1995controlling`. Basis: AB.
    Testing millions of pixels produces many false flags by chance. FDR control is the standard correction and is already referenced in the soil pipeline.

## 3. Data sources and preprocessing (E-04, E-05)

15. **Main-Knorn et al. (2017).** Sen2Cor for Sentinel-2. *Proc. SPIE 10427, Image and Signal Processing for Remote Sensing XXIII*. [doi:10.1117/12.2278218](https://doi.org/10.1117/12.2278218). Key `MainKnorn2017sen2cor`. Basis: CR.
    The processor that makes the L2A surface reflectance the pipeline uses, including the scene classification (cloud, shadow) layer. **Metadata note:** Crossref gives page "3"; use the SPIE article number from the publisher page when citing.
16. **Woodcock et al. (2008).** Free access to Landsat imagery. *Science* 320, 1011. [doi:10.1126/science.320.5879.1011a](https://doi.org/10.1126/science.320.5879.1011a). Key `Woodcock2008free`. Basis: AB.
17. **Wulder et al. (2019).** Current status of Landsat program, science, and applications. *Remote Sensing of Environment* 225, 127–147. [doi:10.1016/j.rse.2019.02.015](https://doi.org/10.1016/j.rse.2019.02.015). Key `Wulder2019current`. Basis: AB.
    Items 16–17 support E-05 and the thesis's "open data" argument: the 2008 free-data policy is what made time-series methods practical. Landsat extends the record before Sentinel-2 (2015), which matters for Alqueva, where irrigation began earlier.
18. **Reiche et al. (2021).** Forest disturbance alerts for the Congo Basin using Sentinel-1. *Environmental Research Letters* 16, 024005. [doi:10.1088/1748-9326/abd0a8](https://doi.org/10.1088/1748-9326/abd0a8). Key `Reiche2021forest`. Basis: AB.
    Operational radar-only change alerts (RADD). A worked example for E-04 of change detection where clouds block optical data.
19. **Hansen et al. (2013).** High-resolution global maps of 21st-century forest cover change. *Science* 342, 850–853. [doi:10.1126/science.1244693](https://doi.org/10.1126/science.1244693). Key `Hansen2013high`. Basis: AB.
20. **Pekel et al. (2016).** High-resolution mapping of global surface water and its long-term changes. *Nature* 540, 418–422. [doi:10.1038/nature20584](https://doi.org/10.1038/nature20584). Key `Pekel2016high`. Basis: AB.
    Items 19–20 are the best-known global change products built on free Landsat data. The surface-water layer shows the Alqueva reservoir filling (from 2002), so it can serve as a sanity check for the study area.

## 4. Validation and accuracy (E-08, E-09)

21. **Foody (2002).** Status of land cover classification accuracy assessment. *Remote Sensing of Environment* 80, 185–201. [doi:10.1016/S0034-4257(01)00295-4](https://doi.org/10.1016/S0034-4257(01)00295-4). Key `Foody2002status`. Basis: AB.
22. **Olofsson et al. (2014).** Good practices for estimating area and assessing accuracy of land change. *Remote Sensing of Environment* 148, 42–57. [doi:10.1016/j.rse.2014.02.015](https://doi.org/10.1016/j.rse.2014.02.015). Key `Olofsson2014good`. Basis: AB.
23. **Stehman & Foody (2019).** Key issues in rigorous accuracy assessment of land cover products. *Remote Sensing of Environment* 231, 111199. [doi:10.1016/j.rse.2019.05.018](https://doi.org/10.1016/j.rse.2019.05.018). Key `Stehman2019key`. Basis: AB.
    Items 21–23 are the rules for E-08. Olofsson et al. is the key one: change area should be estimated from a probability sample of reference points, with confidence intervals, not by counting flagged pixels. Pixel counts are biased by omission and commission errors. This applies directly to the thesis's "hectares of change" figures and should be cited where they are reported.
    Also see `Roberts2017cross`, `Ploton2020spatial`, `Wadoux2021spatial` and `Meyer2021predicting` in [A-soil-properties.md](A-soil-properties.md) section 5, for spatial dependence and transfer (E-09).

## Gaps found in this pass

- No peer-reviewed remote-sensing study of Neves-Corvo itself was found in this pass. LNEG (Portuguese geological survey) reports are the next place to look.
- The official COS methodology documents from DGT are not journal articles and have no DOI. They should be cited as technical reports with access date.
- Whether Maus et al. (item 3) include Neves-Corvo is not yet checked.
