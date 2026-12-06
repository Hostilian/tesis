# Programme B: almond nitrogen, annotated reading list

Literature-review support only, for tasks B-01 to B-09. Not results. Every DOI resolved in Crossref on 5 December 2026 with a matching title ([crossref_check.json](crossref_check.json)). Basis codes as in [A-soil-properties.md](A-soil-properties.md): `CR` Crossref record, `AB` abstract or landing page, `FT` full text.

## 1. The Wang / Zarco-Tejada almond series (B-01, B-03, B-04, B-09)

All three are from the same group (Wang, Suarez, Poblete, Hornero, Gonzalez-Dugo, Ryu, Zarco-Tejada). Crossref confirms the author lists. Read them in date order: 2022 builds the airborne method, 2024 (Acta Hort.) moves to Sentinel-2, and 2024/2025 (Precision Agriculture) validates the Sentinel-2 traits against the airborne ones.

1. **P01 — Wang et al. (2022).** Evaluating the role of solar-induced fluorescence (SIF) and plant physiological traits for leaf nitrogen assessment in almond using airborne hyperspectral imagery. *Remote Sensing of Environment* 279, 113141. [doi:10.1016/j.rse.2022.113141](https://doi.org/10.1016/j.rse.2022.113141). Key `Wang2022evaluating`. Basis: CR.
   **Metadata correction:** the README listed P01 only as "almond nitrogen / physiological traits". Crossref gives the full title above; the paper is about airborne SIF, not Sentinel-2. This is the paper to reproduce in B-01. The method combines radiative-transfer trait retrieval with fluorescence.
2. **P02 — Wang et al. (2024).** Monitoring leaf nitrogen in almond orchards using airborne hyperspectral and Sentinel-2 imagery. *Acta Horticulturae* 1395, 149–156. [doi:10.17660/ActaHortic.2024.1395.20](https://doi.org/10.17660/ActaHortic.2024.1395.20). Key `Wang2024monitoring`. Basis: AB. Full-text lead: [quantalab PDF](https://quantalab.ias.csic.es/pdf/ISHS_Anne.pdf).
   Short conference paper. The README already flags an RMSE inconsistency to check against the full text before citing any number.
3. **P03 — Wang et al. (2024; journal volume 2025).** Assessing plant traits derived from Sentinel-2 to characterize leaf nitrogen variability in almond orchards: modeling and validation with airborne hyperspectral imagery. *Precision Agriculture* 26, 13. [doi:10.1007/s11119-024-10198-x](https://doi.org/10.1007/s11119-024-10198-x). Key `Wang2024assessing`. Basis: AB.
   The core paper for B-09. The programme plan treats its orchards as Australian; confirm the site description in the methods section. Transfer to Portuguese orchards (different cultivars, rootstocks, irrigation and soils) is untested; the thesis can say so, not assume it.

## 2. Leaf models and trait retrieval (B-02, B-04)

4. **Féret et al. (2017).** PROSPECT-D: towards modeling leaf optical properties through a complete lifecycle. *Remote Sensing of Environment* 193, 204–215. [doi:10.1016/j.rse.2017.03.004](https://doi.org/10.1016/j.rse.2017.03.004). Key `Feret2017prospect`. Basis: AB.
5. **Féret et al. (2021).** PROSPECT-PRO for estimating content of nitrogen-containing leaf proteins and other carbon-based constituents. *Remote Sensing of Environment* 252, 112173. [doi:10.1016/j.rse.2020.112173](https://doi.org/10.1016/j.rse.2020.112173). Key `Feret2021prospect`. Basis: AB.
   PROSPECT is the standard leaf reflectance model. PROSPECT-PRO splits dry matter into proteins (which contain nitrogen) and other carbon compounds. That gives a physical route from spectra to nitrogen, instead of going through chlorophyll. Open implementations exist in R (`prospect` package) and Python. Needed for B-02 and for understanding P18.
6. **Gitelson, Gritz & Merzlyak (2003).** Relationships between leaf chlorophyll content and spectral reflectance and algorithms for non-destructive chlorophyll assessment in higher plant leaves. *Journal of Plant Physiology* 160, 271–282. [doi:10.1078/0176-1617-00887](https://doi.org/10.1078/0176-1617-00887). Key `Gitelson2003relationships`. Basis: AB.
   The red-edge chlorophyll indices most Sentinel-2 papers use come from here. Chlorophyll is a proxy for nitrogen, not a measure of it; B-02 should test how tight that link is in almond.
7. **Clevers & Gitelson (2013).** Remote estimation of crop and grass chlorophyll and nitrogen content using red-edge bands on Sentinel-2 and -3. *International Journal of Applied Earth Observation and Geoinformation* 23, 344–351. [doi:10.1016/j.jag.2012.10.008](https://doi.org/10.1016/j.jag.2012.10.008). Key `Clevers2013remote`. Basis: AB.
   Simulated Sentinel-2 red-edge bands before launch. Shows which band pairs carry chlorophyll and nitrogen signal in crops and grass. Tree canopies were not tested.
8. **Frampton et al. (2013).** Evaluating the capabilities of Sentinel-2 for quantitative estimation of biophysical variables in vegetation. *ISPRS Journal of Photogrammetry and Remote Sensing* 82, 83–92. [doi:10.1016/j.isprsjprs.2013.04.007](https://doi.org/10.1016/j.isprsjprs.2013.04.007). Key `Frampton2013evaluating`. Basis: AB.
   Origin of several Sentinel-2 red-edge indices (for example S2REP and IRECI). Cite when the pipeline uses them.
9. **Verrelst et al. (2015).** Optical remote sensing and the retrieval of terrestrial vegetation bio-geophysical properties: a review. *ISPRS Journal of Photogrammetry and Remote Sensing* 108, 273–290. [doi:10.1016/j.isprsjprs.2015.05.005](https://doi.org/10.1016/j.isprsjprs.2015.05.005). Key `Verrelst2015optical`. Basis: AB.
   Sorts retrieval methods into four families: parametric regression (indices), non-parametric regression (machine learning), physically based (model inversion) and hybrid. Useful as the structure for comparing the methods in B-01.
10. **Berger et al. (2020).** Crop nitrogen monitoring: recent progress and principal developments in the context of imaging spectroscopy missions. *Remote Sensing of Environment* 242, 111758. [doi:10.1016/j.rse.2020.111758](https://doi.org/10.1016/j.rse.2020.111758). Key `Berger2020crop`. Basis: AB.
    Review of nitrogen retrieval. It argues that protein content, not chlorophyll, is the more direct nitrogen target. Best single overview for chapter 2.

## 3. Fluorescence (B-03)

11. **Mohammed et al. (2019).** Remote sensing of solar-induced chlorophyll fluorescence (SIF) in vegetation: 50 years of progress. *Remote Sensing of Environment* 231, 111177. [doi:10.1016/j.rse.2019.04.030](https://doi.org/10.1016/j.rse.2019.04.030). Key `Mohammed2019remote`. Basis: AB.
    Standard SIF review. Sentinel-2 cannot measure SIF; it needs very narrow bands (airborne, or satellite missions such as FLEX). So B-03 is literature-only unless airborne data become available.
12. **Camino et al. (2018).** Improved nitrogen retrievals with airborne-derived fluorescence and plant traits quantified from VNIR–SWIR hyperspectral imagery in the context of precision agriculture. *International Journal of Applied Earth Observation and Geoinformation* 70, 105–117. [doi:10.1016/j.jag.2018.04.013](https://doi.org/10.1016/j.jag.2018.04.013). Key `Camino2018improved`. Basis: AB.
    Earlier wheat study from the same group that P01 builds on. It is the methodological parent of the SIF-plus-traits approach.

## 4. Leaf versus canopy, and newer almond work (B-04, B-08)

13. **P05 — Woldenberg et al. (2025).** Bridging the gap between leaf and canopy nitrogen content in almond orchard with UAV-based sensor fusion. *Smart Agricultural Technology* 12, 101355. [doi:10.1016/j.atech.2025.101355](https://doi.org/10.1016/j.atech.2025.101355). Key `Woldenberg2025bridging`. Basis: CR.
    **Metadata correction:** lead author Woldenberg; journal *Smart Agricultural Technology*. Directly on B-04.
14. **P17 — Oswald et al. (2024; volume 2025).** 3D radiative transfer modeling of almond canopy for nitrogen estimation by hyperspectral imaging. *Precision Agriculture* 26, 12. [doi:10.1007/s11119-024-10207-z](https://doi.org/10.1007/s11119-024-10207-z). Key `Oswald20243d`. Basis: CR.
15. **P18 — Chakraborty et al. (2025).** Integrating hyperspectral radiative transfer modeling and machine learning for enhanced nitrogen sensing in almond leaves. *Computers and Electronics in Agriculture* 234, 110195. [doi:10.1016/j.compag.2025.110195](https://doi.org/10.1016/j.compag.2025.110195). Key `Chakraborty2025integrating`. Basis: CR.
    Items 14–15 are from a California group (Pourreza, Brown). They are an independent line to compare with the Wang series: a different team, country and modelling approach.
16. **P04 — Li et al. (2025).** Nitrogen content estimation of apple trees based on simulated satellite remote sensing data. *Frontiers in Plant Science* 16, 1613487. [doi:10.3389/fpls.2025.1613487](https://doi.org/10.3389/fpls.2025.1613487). Key `Li2025nitrogen`. Basis: AB.
17. **P06 — Blanco-Alvarez et al. (2026).** Machine learning for non-destructive nutrient diagnosis in citrus: comparing spectral analysis and hyperspectral imaging with CNNs. *Expert Systems with Applications* 301, 130517. [doi:10.1016/j.eswa.2025.130517](https://doi.org/10.1016/j.eswa.2025.130517). Key `BlancoAlvarez2026machine`. Basis: CR.
    **Metadata correction:** the README calls P06 "Citrus nutrient diagnosis with CNNs". The exact title is above; it compares spectral analysis and hyperspectral imaging with CNNs. Crossref year 2026.

## 5. Water stress as a confounder (B-06)

18. **Gonzalez-Dugo et al. (2012).** Almond tree canopy temperature reveals intra-crown variability that is water stress-dependent. *Agricultural and Forest Meteorology* 154–155, 156–165. [doi:10.1016/j.agrformet.2011.11.004](https://doi.org/10.1016/j.agrformet.2011.11.004). Key `GonzalezDugo2012almond`. Basis: AB.
    Airborne thermal imaging of a California almond orchard with ten irrigation levels. Within-crown temperature spread rose under moderate stress and fell under severe stress.
19. **Gonzalez-Dugo et al. (2019).** Transpiration from canopy temperature: implications for the assessment of crop yield in almond orchards. *European Journal of Agronomy* 105, 78–85. [doi:10.1016/j.eja.2019.01.010](https://doi.org/10.1016/j.eja.2019.01.010). Key `GonzalezDugo2019transpiration`. Basis: AB.
    Builds a non-water-stress baseline for the Crop Water Stress Index in almond and links it to transpiration and yield. Abstract-reported yield RMSE: 1.54 kg per tree, 80 trees, 2014–2015.
    Why items 18–19 matter for B-06: water stress lowers chlorophyll and changes canopy structure, so a nitrogen model can pick up irrigation differences instead of nitrogen. Any almond nitrogen analysis should record irrigation and stress status.

## 6. Context

20. **Weiss, Jacob & Duveiller (2020).** Remote sensing for agricultural applications: a meta-review. *Remote Sensing of Environment* 236, 111402. [doi:10.1016/j.rse.2019.111402](https://doi.org/10.1016/j.rse.2019.111402). Key `Weiss2020remote`. Basis: AB.
    Broad review of what satellites are used for in agriculture, by variable and method. Good opening reference for chapter 2.

## Gaps found in this pass

- B-05 (rootstock): no remote-sensing study comparing almond rootstocks was found. Search again with agronomy databases.
- B-07 (phenology and sampling dates): no paper here gives an almond phenology calendar for Alentejo. A national agronomy source (for example INIAV) is needed. Sampling dates used by the papers read so far, and Doll et al. (2021) on Portuguese planting trends (`Doll2021almond`), are in [notes/B-fulltext-notes.md](notes/B-fulltext-notes.md) §B7–B8.
- No study of almond leaf nitrogen from Sentinel-2 in Portugal was found.
