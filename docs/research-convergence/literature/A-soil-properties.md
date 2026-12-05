# Programme A: soil-property estimation, annotated reading list

Literature-review support only. These notes say what each source is about and why it matters for tasks A-01 to A-09. They are not results. Every DOI below resolved in Crossref on 5 December 2026, and the title matched (see [crossref_check.json](crossref_check.json)). "Basis" says how much of the source was read for the note.

**Basis codes.** `CR` = Crossref record only. `AB` = publisher abstract or landing page. `FT` = full text read in an earlier pass (see [SOIL-EVIDENCE-FOLLOWUP.md](../SOIL-EVIDENCE-FOLLOWUP.md)). Nothing here is `FT` unless that file says so.

## 1. Foundations of digital soil mapping (A-08, A-09)

1. **McBratney, Mendonça Santos & Minasny (2003).** On digital soil mapping. *Geoderma* 117, 3–52. [doi:10.1016/S0016-7061(03)00223-4](https://doi.org/10.1016/S0016-7061(03)00223-4). Key `McBratney2003digital`. Basis: AB.
   Sets out the *scorpan* model: soil is predicted from soil, climate, organisms, relief, parent material, age and space. This is the standard frame for choosing covariates in A-08. Cite it when explaining why terrain and climate enter the model.
2. **Wadoux, Minasny & McBratney (2020).** Machine learning for digital soil mapping: applications, challenges and suggested solutions. *Earth-Science Reviews* 210, 103359. [doi:10.1016/j.earscirev.2020.103359](https://doi.org/10.1016/j.earscirev.2020.103359). Key `Wadoux2020machine`. Basis: AB.
   Review of machine-learning use in soil mapping. It criticises weak validation, lack of uncertainty and treating models as black boxes. Useful as the "what goes wrong" checklist for A-09.
3. **Hengl et al. (2017).** SoilGrids250m: global gridded soil information based on machine learning. *PLOS ONE* 12, e0169748. [doi:10.1371/journal.pone.0169748](https://doi.org/10.1371/journal.pone.0169748). Key `Hengl2017soilgrids250m`. Basis: AB.
4. **Poggio et al. (2021).** SoilGrids 2.0: producing soil information for the globe with quantified spatial uncertainty. *SOIL* 7, 217–240. [doi:10.5194/soil-7-217-2021](https://doi.org/10.5194/soil-7-217-2021). Key `Poggio2021soilgrids`. Basis: AB.
   Items 3–4 describe the global soil maps that `pipeline/src/soil_link.py` already compares against. Version 2.0 adds prediction intervals, which matters for A-09. At 250 m these maps cannot resolve field-scale variation, so treat them as a coarse prior, not a reference.
5. **Orgiazzi et al. (2018).** LUCAS Soil, the largest expandable soil dataset for Europe: a review. *European Journal of Soil Science* 69, 140–153. [doi:10.1111/ejss.12499](https://doi.org/10.1111/ejss.12499). Key `Orgiazzi2017lucas` (Crossref issue date 2017). Basis: AB.
   Describes the EU topsoil survey (sampling design, lab methods, access rules). LUCAS is the most likely public label source for Portugal in A-01 to A-04. Read the access conditions before any download.

## 2. Bare soil and multitemporal composites (A-06)

6. **Diek et al. (2017).** Barest pixel composite for agricultural areas using Landsat time series. *Remote Sensing* 9, 1245. [doi:10.3390/rs9121245](https://doi.org/10.3390/rs9121245). Key `Diek2017barest`. Basis: AB.
7. **Rogge et al. (2018).** Building an exposed soil composite processor (SCMaP) for mapping spatial and temporal characteristics of soils with Landsat imagery (1984–2014). *Remote Sensing of Environment* 205, 1–17. [doi:10.1016/j.rse.2017.11.004](https://doi.org/10.1016/j.rse.2017.11.004). Key `Rogge2018building`. Basis: AB.
8. **Demattê et al. (2018).** Geospatial Soil Sensing System (GEOS3): a powerful data mining procedure to retrieve soil spectral reflectance from satellite images. *Remote Sensing of Environment* 212, 161–175. [doi:10.1016/j.rse.2018.04.047](https://doi.org/10.1016/j.rse.2018.04.047). Key `Dematte2018geospatial`. Basis: AB.
   Items 6–8 are the three main recipes for building a bare-soil image from many dates. They differ in how they pick "bare" pixels (index thresholds, per-pixel rules, spectral filters). P07 (`Farzamian2025predicting`) compares median, R90 and maxBSI mosaics in Portugal, so these papers explain where those options come from.
9. **Dvorakova et al. (2020).** Soil organic carbon mapping from remote sensing: the effect of crop residues. *Remote Sensing* 12, 1913. [doi:10.3390/rs12121913](https://doi.org/10.3390/rs12121913). Key `Dvorakova2020soil`. Basis: AB.
   Shows that dry crop residue on "bare" fields biases soil carbon predictions. Residue needs to be masked or tested for before building composites in A-06; check which index the paper used before copying it.
10. **Lobell & Asner (2002).** Moisture effects on soil reflectance. *Soil Science Society of America Journal* 66, 722–727. [doi:10.2136/sssaj2002.7220](https://doi.org/10.2136/sssaj2002.7220). Key `Lobell2002moisture`. Basis: AB.
    Classic lab study: wetter soil is darker across the shortwave infrared. This is the physical reason to control moisture in A-05 and to prefer dry-season dates.

## 3. Sentinel-2 soil carbon and texture studies (A-01, A-02)

11. **Castaldi et al. (2019).** Evaluating the capability of the Sentinel 2 data for soil organic carbon prediction in croplands. *ISPRS Journal of Photogrammetry and Remote Sensing* 147, 267–282. [doi:10.1016/j.isprsjprs.2018.11.026](https://doi.org/10.1016/j.isprsjprs.2018.11.026). Key `Castaldi2019evaluating`. Basis: AB.
12. **Vaudour et al. (2019).** Sentinel-2 image capacities to predict common topsoil properties of temperate and Mediterranean agroecosystems. *Remote Sensing of Environment* 223, 21–33. [doi:10.1016/j.rse.2019.01.006](https://doi.org/10.1016/j.rse.2019.01.006). Key `Vaudour2019sentinel`. Basis: AB.
13. **Gholizadeh et al. (2018).** Soil organic carbon and texture retrieving and mapping using proximal, airborne and Sentinel-2 spectral imaging. *Remote Sensing of Environment* 218, 89–103. [doi:10.1016/j.rse.2018.09.015](https://doi.org/10.1016/j.rse.2018.09.015). Key `Gholizadeh2018soil`. Basis: AB.
    Items 11–13 are the early Sentinel-2 soil studies most later papers compare with. Vaudour et al. include Mediterranean sites, which is the closest climate to Alentejo. Gholizadeh et al. compare lab, airborne and satellite sensors on the same fields, which helps A-07.
14. **P07 — Farzamian et al. (2025).** Predicting soil organic carbon from Sentinel-2 imagery and regional calibration approach in salt-affected agricultural lands: feasibility and influence of soil properties. *Remote Sensing* 17, 2877. [doi:10.3390/rs17162877](https://doi.org/10.3390/rs17162877). Key `Farzamian2025predicting`. Basis: FT (sections 3.3–3.4).
    Portuguese prior art. Any thesis claim of novelty from geography alone is ruled out by this paper.
15. **P08 — van Wesemael et al. (2024).** A European soil organic carbon monitoring system leveraging Sentinel 2 imagery and the LUCAS soil data base. *Geoderma* 452, 117113. [doi:10.1016/j.geoderma.2024.117113](https://doi.org/10.1016/j.geoderma.2024.117113). Key `vanWesemael2024european`. Basis: AB.
16. **P09 — Wetterlind et al. (2025).** Influence of soil texture on the estimation of soil organic carbon from Sentinel-2 temporal mosaics at 34 European sites. *European Journal of Soil Science* 76, e70054. [doi:10.1111/ejss.70054](https://doi.org/10.1111/ejss.70054). Key `Wetterlind2025influence`. Basis: FT (sections 3.3–3.5).
17. **P10 — Broeg et al. (2024).** Spatiotemporal monitoring of cropland soil organic carbon changes from space. *Global Change Biology* 30, e17608. [doi:10.1111/gcb.17608](https://doi.org/10.1111/gcb.17608). Key `Broeg2024spatiotemporal`. Basis: AB. Replication data: [doi:10.5281/zenodo.14191435](https://doi.org/10.5281/zenodo.14191435) (CC BY-NC-ND 4.0).
18. **P19 — Idrees, Cabral & Jamal (2026).** A comparative study of EO data fusion and satellite embeddings for soil organic carbon estimation in mainland Portugal. *Soil Use and Management* 42, e70310. [doi:10.1111/sum.70310](https://doi.org/10.1111/sum.70310). Key `Idrees2026comparative`. Basis: AB.
19. **P11 — Moussaid et al. (2026).** Artificial intelligence for soil organic carbon prediction, mapping, and monitoring: a systematic review of methods, validation, and interpretability. *Ecological Processes* 15, 110. [doi:10.1186/s13717-026-00769-3](https://doi.org/10.1186/s13717-026-00769-3). Key `Moussaid2026artificial`. Basis: AB.
    For items 14–19 the reported numbers are already in [SOIL-EVIDENCE-FOLLOWUP.md](../SOIL-EVIDENCE-FOLLOWUP.md). They are not repeated here, so there is one source of truth.

## 4. Soil spectroscopy and lab methods (A-03, A-04, A-07)

20. **Viscarra Rossel et al. (2016).** A global spectral library to characterize the world's soil. *Earth-Science Reviews* 155, 198–230. [doi:10.1016/j.earscirev.2016.01.012](https://doi.org/10.1016/j.earscirev.2016.01.012). Key `ViscarraRossel2016global`. Basis: AB.
    Lab vis–NIR spectra for soils from many countries, linked to measured properties. It shows which soil properties have a direct spectral signal (organic carbon, clay, iron oxides, carbonates) and which only correlate with them. Nitrogen, phosphorus, potassium and pH (A-03, A-04) fall mostly in the second group. That limit should be stated, not hidden.
21. **Ben-Dor et al. (2009).** Using imaging spectroscopy to study soil properties. *Remote Sensing of Environment* 113, S38–S55. [doi:10.1016/j.rse.2008.09.019](https://doi.org/10.1016/j.rse.2008.09.019). Key `BenDor2009imaging`. Basis: AB.
    Review of airborne and lab soil spectroscopy: what each wavelength region responds to, and the effects of moisture, crust and vegetation. Background for A-07.

## 5. Spatial validation and limits of prediction (A-09; shared with all programmes)

22. **Roberts et al. (2017)** (P15). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. *Ecography* 40, 913–929. [doi:10.1111/ecog.02881](https://doi.org/10.1111/ecog.02881). Key `Roberts2017cross`. Basis: AB.
23. **Ploton et al. (2020).** Spatial validation reveals poor predictive performance of large-scale ecological mapping models. *Nature Communications* 11, 4540. [doi:10.1038/s41467-020-18321-y](https://doi.org/10.1038/s41467-020-18321-y). Key `Ploton2020spatial`. Basis: AB.
    Biomass maps for Central Africa looked good under random cross-validation and close to useless under spatial cross-validation. The clearest published example of the leakage problem.
24. **Wadoux et al. (2021).** Spatial cross-validation is not the right way to evaluate map accuracy. *Ecological Modelling* 457, 109692. [doi:10.1016/j.ecolmodel.2021.109692](https://doi.org/10.1016/j.ecolmodel.2021.109692). Key `Wadoux2021spatial`. Basis: AB.
    The counter-argument to item 23. With a probability sample, design-based validation gives an unbiased map accuracy, and spatial cross-validation can be too pessimistic. Read 22–24 together. The thesis should say which question its validation answers: accuracy of this map, or transfer to new places.
25. **Meyer & Pebesma (2021).** Predicting into unknown space? Estimating the area of applicability of spatial prediction models. *Methods in Ecology and Evolution* 12, 1620–1633. [doi:10.1111/2041-210X.13650](https://doi.org/10.1111/2041-210X.13650). Key `Meyer2021predicting`. Basis: AB.
    Defines the "area of applicability": where the covariates are too unlike the training data, predictions are flagged. The `applicability` route in `pipeline/run_soil_link.py` is the same idea; cite this paper for it. Open-source R package `CAST` implements it.

## Gaps found in this pass

- No open, georeferenced Portuguese soil-lab dataset with N, P, K or pH was found in this pass. LUCAS (item 5) is the candidate. Its Portuguese point count and access terms are still to be checked.
- No Alentejo-specific study of moisture or crust effects on Sentinel-2 soil reflectance was found.
