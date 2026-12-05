# Programme D: agricultural multi-sensor intelligence, annotated reading list

Literature-review support only, for tasks D-01 to D-09. Not results. Every DOI resolved in Crossref on 5 December 2026 with a matching title ([crossref_check.json](crossref_check.json)). Basis codes as in [A-soil-properties.md](A-soil-properties.md).

D-02 to D-04 depend on *authorized* farm, lab and irrigation records. No literature replaces that permission. The sources below cover the methods and public data around it.

## 1. Data fusion reviews (D-01)

1. **Schmitt & Zhu (2016).** Data fusion and remote sensing: an ever-growing relationship. *IEEE Geoscience and Remote Sensing Magazine* 4(4), 6–23. [doi:10.1109/MGRS.2016.2561021](https://doi.org/10.1109/MGRS.2016.2561021). Key `Schmitt2016data`. Basis: AB.
   Short, readable definition of fusion levels (observation, feature, decision). Good for one paragraph in chapter 2.
2. **Ghamisi et al. (2019).** Multisource and multitemporal data fusion in remote sensing: a comprehensive review of the state of the art. *IEEE Geoscience and Remote Sensing Magazine* 7(1), 6–39. [doi:10.1109/MGRS.2018.2890023](https://doi.org/10.1109/MGRS.2018.2890023). Key `Ghamisi2019multisource`. Basis: AB.
   Longer review covering pansharpening, spatio-temporal fusion and optical–radar fusion. Use as the map of method families.

## 2. Radar plus optical (D-01, D-07)

3. **Torres et al. (2012).** GMES Sentinel-1 mission. *Remote Sensing of Environment* 120, 9–24. [doi:10.1016/j.rse.2011.05.028](https://doi.org/10.1016/j.rse.2011.05.028). Key `Torres2012gmes`. Basis: AB.
   The C-band radar mission paper. Radar sees through cloud and responds to structure and moisture, not colour.
4. **Veloso et al. (2017).** Understanding the temporal behavior of crops using Sentinel-1 and Sentinel-2-like data for agricultural applications. *Remote Sensing of Environment* 199, 415–426. [doi:10.1016/j.rse.2017.07.015](https://doi.org/10.1016/j.rse.2017.07.015). Key `Veloso2017understanding`. Basis: AB.
   Compares radar backscatter and NDVI over a season for several crops in southern France, with field data. Shows when each sensor carries information the other lacks.
5. **Inglada et al. (2016).** Improved early crop type identification by joint use of high temporal resolution SAR and optical image time series. *Remote Sensing* 8, 362. [doi:10.3390/rs8050362](https://doi.org/10.3390/rs8050362). Key `Inglada2016improved`. Basis: AB.
   Shows radar plus optical classifies crops earlier in the season than optical alone.
6. **Chakhar et al. (2024).** Irrigation detection using Sentinel-1 and Sentinel-2 time series on fruit tree orchards. *Remote Sensing* 16, 458. [doi:10.3390/rs16030458](https://doi.org/10.3390/rs16030458). Key `Chakhar2024irrigation`. Basis: AB.
   Albacete, Spain, about 133 km², June–September 2020. A linear SVM separated irrigated from rain-fed orchards with 88.4 % overall accuracy (abstract). Labels came from the Spanish parcel register (SIGPAC). The closest published analogue to D-04 and D-07 for Iberian orchards.
7. **Gutiérrez-Cabrera, Tarquis & Borondo (2025).** A machine learning approach to generate high-resolution maps of irrigated olive groves. *Land* 14, 1001. [doi:10.3390/land14051001](https://doi.org/10.3390/land14051001). Key `GutierrezCabrera2025machine`. Basis: AB.
   Southern Spain, Sentinel-2 NDVI series of one to seven seasons. XGBoost reached about 0.79 accuracy with three seasons, close to its 0.80 peak (abstract). Useful for how many years of data an irrigation map needs.

## 3. Combining sensors in time and space (D-05)

8. **Gao et al. (2006).** On the blending of the Landsat and MODIS surface reflectance: predicting daily Landsat surface reflectance (STARFM). *IEEE Transactions on Geoscience and Remote Sensing* 44, 2207–2218. [doi:10.1109/TGRS.2006.872081](https://doi.org/10.1109/TGRS.2006.872081). Key `Gao2006blending`. Basis: AB.
9. **Zhu et al. (2010).** An enhanced spatial and temporal adaptive reflectance fusion model for complex heterogeneous regions (ESTARFM). *Remote Sensing of Environment* 114, 2610–2623. [doi:10.1016/j.rse.2010.05.032](https://doi.org/10.1016/j.rse.2010.05.032). Key `Zhu2010enhanced`. Basis: AB.
   Items 8–9 are the two standard methods for predicting a fine-resolution image on a date when only a coarse one exists. They are the classical alternative to deep-learning SR (Programme C). They assume land cover does not change between dates, which fails during orchard planting.
10. **Claverie et al. (2018).** The Harmonized Landsat and Sentinel-2 surface reflectance data set. *Remote Sensing of Environment* 219, 145–161. [doi:10.1016/j.rse.2018.09.002](https://doi.org/10.1016/j.rse.2018.09.002). Key `Claverie2018harmonized`. Basis: AB.
    NASA's HLS product puts Landsat 8 and Sentinel-2 on one 30 m grid with matched band responses. Use it, rather than writing our own harmonisation, if Landsat and Sentinel-2 are combined (also E-05).

## 4. Weather, soil moisture and water use (D-02, D-07)

11. **Hersbach et al. (2020).** The ERA5 global reanalysis. *Quarterly Journal of the Royal Meteorological Society* 146, 1999–2049. [doi:10.1002/qj.3803](https://doi.org/10.1002/qj.3803). Key `Hersbach2020era5`. Basis: AB.
    Free hourly global weather at about 31 km. The paper describes 1979 onwards; ECMWF later extended the archive back to 1940. The default public weather covariate. Too coarse for within-farm differences.
12. **Dorigo et al. (2021).** The International Soil Moisture Network: serving Earth system science for over a decade. *Hydrology and Earth System Sciences* 25, 5749–5804. [doi:10.5194/hess-25-5749-2021](https://doi.org/10.5194/hess-25-5749-2021). Key `Dorigo2021international`. Basis: AB.
    Public in-situ soil moisture stations. Check whether any Portuguese station is near Alqueva before planning D-02.
13. **Anderson et al. (2011).** Mapping daily evapotranspiration at field to continental scales using geostationary and polar orbiting satellite imagery. *Hydrology and Earth System Sciences* 15, 223–239. [doi:10.5194/hess-15-223-2011](https://doi.org/10.5194/hess-15-223-2011). Key `Anderson2011mapping`. Basis: AB.
    The ALEXI/DisALEXI thermal energy-balance approach to crop water use. Background for D-07; Sentinel-2 has no thermal band, so this needs Landsat thermal or another sensor.

## 5. Platforms, data standards and farm data (D-08, D-09)

14. **Gorelick et al. (2017).** Google Earth Engine: planetary-scale geospatial analysis for everyone. *Remote Sensing of Environment* 202, 18–27. [doi:10.1016/j.rse.2017.06.031](https://doi.org/10.1016/j.rse.2017.06.031). Key `Gorelick2017google`. Basis: AB.
15. **Wilkinson et al. (2016).** The FAIR guiding principles for scientific data management and stewardship. *Scientific Data* 3, 160018. [doi:10.1038/sdata.2016.18](https://doi.org/10.1038/sdata.2016.18). Key `Wilkinson2016fair`. Basis: AB.
    Findable, accessible, interoperable, reusable. The reference for D-08 and for the thesis aim that every number is traceable.
16. **Brown et al. (2022).** Dynamic World, near real-time global 10 m land use land cover mapping. *Scientific Data* 9, 251. [doi:10.1038/s41597-022-01307-4](https://doi.org/10.1038/s41597-022-01307-4). Key `Brown2022dynamic`. Basis: AB.
    Per-image 10 m land-cover probabilities from Sentinel-2. A free second opinion next to COS (also E-08).
17. **Wolfert et al. (2017).** Big Data in smart farming: a review. *Agricultural Systems* 153, 69–80. [doi:10.1016/j.agsy.2017.01.023](https://doi.org/10.1016/j.agsy.2017.01.023). Key `Wolfert2017big`. Basis: AB.
    Covers who owns and controls farm data. Relevant to the "authorized data only" rule in D-02 to D-04.
18. **Gebbers & Adamchuk (2010).** Precision agriculture and food security. *Science* 327, 828–831. [doi:10.1126/science.1183899](https://doi.org/10.1126/science.1183899). Key `Gebbers2010precision`. Basis: AB.
    Short, widely cited framing of why within-field variation matters economically. Context for D-09.

## Gaps found in this pass

- D-09: no peer-reviewed cost-benefit study of satellite monitoring for Iberian orchards was found. Do not state a value figure without one.
- D-06: no source here deals specifically with sensor failure or missing data in farm sensor networks. Search again.
- Satellite embeddings (as in P19, `Idrees2026comparative`) are a new fusion route; the original embedding-model paper still needs to be found and checked.
