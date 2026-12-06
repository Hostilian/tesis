# Programme B: citation network around the Wang almond papers (W-A-05, W-A-06)

Literature-review support only. Retrieved from the [OpenAlex](https://openalex.org/) index on 5 December 2026. An OpenAlex edge means the index lists the reference; it is **not** a check of the paper's own reference list. Edges confirmed in a publisher's reference list are marked as such in [ledger.json](../../ledger.json).

> **6 December 2026:** the full map for every programme (A–E), with complete backward and forward lists, now lives in [../citation-map/](../citation-map/README.md). This page stays as the 5 December record for programme B.

## Seed papers

| ID | OpenAlex | Cited by (OpenAlex) |
|---|---|---|
| P01 Wang et al. 2022, RSE | [W4283693967](https://openalex.org/W4283693967) | 43 (42 returned by the citing query) |
| P03 Wang et al. 2024/25, Precision Agriculture | [W4405526915](https://openalex.org/W4405526915) | 10 (9 returned) |
| P02 Wang et al. 2024, Acta Hort. | [W4399082905](https://openalex.org/W4399082905) | 0 |

## Edges between P-list papers (OpenAlex)

| From | To | Status before today | Status now |
|---|---|---|---|
| P03 | P01 | Publisher reference list verified (4 Dec) | Also in OpenAlex |
| P02 | P01 | Not recorded | **New: in OpenAlex** (P02's reference list includes W4283693967) |
| P04 | P03 | Publisher reference verified (4 Dec) | Also in OpenAlex |
| P05 | P03 | Candidate | **In OpenAlex**; publisher list still to check |
| P06 | P03 | Candidate | **In OpenAlex**; publisher list still to check |
| P17 | P01 | Not recorded | **New: in OpenAlex** |
| P18 | P01 | Not recorded | **New: in OpenAlex** |
| P02, P03 | P01 | — | P01 is the shared root of the Wang series |

## Papers citing P03 (forward, 9 returned)

Most relevant to programme B: P05 Woldenberg 2025 (almond leaf vs canopy N, CC BY-NC-ND), P04 Li 2025 (apple N, simulated Sentinel-2), P06 Blanco-Alvarez 2025 (citrus). The others are yield, land-use intensity or field-crop studies that cite P03 in passing: rice salinity (Agric. Water Manag. 2026), land-use intensity (Agriculture 2025), maize yield (Agronomy 2025), mandarin yield (Arab. J. Geosci. 2026), pecan potassium (SSRN preprint 2026), field crops in Northern Europe (Precision Agriculture 2026).

## Papers citing P01 (forward, 42 returned)

Picked for programme B and added to `literature.bib` (Crossref-checked):

- `Guimaraes2024remote`: systematic review of remote sensing in almond orchards (PRISMA, 82 studies, 2010–2023). By the authors' count, Portugal accounts for 4 % of studies, USA 51 %, Spain 26 %, Australia 11 %. Water management is the largest application (34 studies). The visible text did not mention nitrogen studies in almond. Written by a Portuguese group (UTAD). Open access.
- `SanchezVirosta2025remote`: almond water status and yield, Southeast Spain (B-06).
- `VishwanathHarish2026impact`: spectral resolution and SIF for almond yield; same research group as Wang (B-03).
- `Verrelst2026retrieval`: 2026 critical review of nitrogen retrieval from hyperspectral data (B-02).
- `Yu2025uav`: UAV hyperspectral nitrogen review (B-04, B-08).

Full list:

| Year | Title | Venue | DOI |
|---|---|---|---|
| 2022 | Leaf Nitrogen Assessment with ISS DESIS Imaging Spectrometer as Compared to High-Resolution Airborne Hyperspectral Imagery | IEEE International Geoscience and Remote Sensing Symposium (IGARSS) | [10.1109/igarss46834.2022.9884759](https://doi.org/10.1109/igarss46834.2022.9884759) |
| 2023 | Solar-induced chlorophyll fluorescence extraction based on heterogeneous light distribution for improving in-situ chlorophyll content estimation | Computers and Electronics in Agriculture | [10.1016/j.compag.2023.108405](https://doi.org/10.1016/j.compag.2023.108405) |
| 2023 | Precise land cover classification in complex scene based on ultra-hyperspectral data from AisaIBIS sensor | International Journal of Remote Sensing | [10.1080/01431161.2023.2249596](https://doi.org/10.1080/01431161.2023.2249596) |
| 2023 | Plant optics: underlying mechanisms in remotely sensed signals for phenotyping applications | AoB Plants | [10.1093/aobpla/plad039](https://doi.org/10.1093/aobpla/plad039) |
| 2023 | Evaluating the Relative Contribution of Photosystems I and II for Leaf Nitrogen Estimation Using Fractional Depth of Fraunhofer Lines and SIF Derived From Sub-Nanometer Airborne Hyperspectral Imagery | IEEE International Geoscience and Remote Sensing Symposium (IGARSS) | [10.1109/igarss52108.2023.10281680](https://doi.org/10.1109/igarss52108.2023.10281680) |
| 2023 | Evaluating the Contribution of Cx to Leaf Nitrogen Quantification using Fluspect and Airborne Imaging Spectroscopy in Almond Orchards | IEEE International Geoscience and Remote Sensing Symposium (IGARSS) | [10.1109/igarss52108.2023.10281716](https://doi.org/10.1109/igarss52108.2023.10281716) |
| 2023 | Estimating Relative Chlorophyll Content in Rice Leaves Using Unmanned Aerial Vehicle Multi-Spectral Images and Spectral–Textural Analysis | Agronomy | [10.3390/agronomy13061541](https://doi.org/10.3390/agronomy13061541) |
| 2023 | Simultaneous Quantification and Visualization of Photosynthetic Pigments in Lycopersicon esculentum Mill. under Different Levels of Nitrogen Application with Visible-Near Infrared Hyperspectral Imaging Technology | Plants | [10.3390/plants12162956](https://doi.org/10.3390/plants12162956) |
| 2023 | A Unified Physically Based Method for Monitoring Grassland Nitrogen Concentration with Landsat 7, Landsat 8, and Sentinel-2 Satellite Data | Remote Sensing | [10.3390/rs15102491](https://doi.org/10.3390/rs15102491) |
| 2023 | Investigating Foliar Macro- and Micronutrient Variation with Chlorophyll Fluorescence and Reflectance Measurements at the Leaf and Canopy Scales in Potato | Remote Sensing | [10.3390/rs15102498](https://doi.org/10.3390/rs15102498) |
| 2023 | A Systematic Review of Radiative Transfer Models for Crop Yield Prediction and Crop Traits Retrieval | Remote Sensing | [10.3390/rs16010121](https://doi.org/10.3390/rs16010121) |
| 2024 | Assessing plant traits derived from Sentinel-2 to characterize leaf nitrogen variability in almond orchards: modeling and validation with airborne hyperspectral imagery | Precision Agriculture | [10.1007/s11119-024-10198-x](https://doi.org/10.1007/s11119-024-10198-x) |
| 2024 | 3D radiative transfer modeling of almond canopy for nitrogen estimation by hyperspectral imaging | Precision Agriculture | [10.1007/s11119-024-10207-z](https://doi.org/10.1007/s11119-024-10207-z) |
| 2024 | Improving the accuracy of SIF quantified from moderate spectral resolution airborne hyperspectral imager using SCOPE: assessment with sub-nanometer imagery | International Journal of Applied Earth Observation and Geoinformation | [10.1016/j.jag.2024.104198](https://doi.org/10.1016/j.jag.2024.104198) |
| 2024 | Physiological dynamics dominate the relationship between solar-induced chlorophyll fluorescence and gross primary productivity along the nitrogen gradient in cropland | The Science of The Total Environment | [10.1016/j.scitotenv.2024.172725](https://doi.org/10.1016/j.scitotenv.2024.172725) |
| 2024 | Contribution of Solar-Induced-Fluorescence for Needle Nitrogen and Phosphorus Prediction with Airborne Hyperspectral Imagery | IEEE International Geoscience and Remote Sensing Symposium (IGARSS) | [10.1109/igarss53475.2024.10642909](https://doi.org/10.1109/igarss53475.2024.10642909) |
| 2024 | Novel methods facilitating the mechanistic interpretation of multiscale optical remote sensing measurements | Dissertationes Forestales | [10.14214/df.349](https://doi.org/10.14214/df.349) |
| 2024 | Monitoring leaf nitrogen in almond orchards using airborne hyperspectral and Sentinel-2 imagery | Acta Horticulturae | [10.17660/actahortic.2024.1395.20](https://doi.org/10.17660/actahortic.2024.1395.20) |
| 2024 | Hyperspectral plant traits and fluorescence emission dynamics under increasing water stress levels show diverging trends across species | Acta Horticulturae | [10.17660/actahortic.2024.1409.56](https://doi.org/10.17660/actahortic.2024.1409.56) |
| 2024 | Remote Sensing Applications in Almond Orchards: A Comprehensive Systematic Review of Current Insights, Research Gaps, and Future Prospects | Applied Sciences | [10.3390/app14051749](https://doi.org/10.3390/app14051749) |
| 2024 | Monitoring of Nitrogen Concentration in Soybean Leaves at Multiple Spatial Vertical Scales Based on Spectral Parameters | Plants | [10.3390/plants13010140](https://doi.org/10.3390/plants13010140) |
| 2024 | Monitoring the Nitrogen Nutrition Index Using Leaf-Based Hyperspectral Reflectance in Cut Chrysanthemums | Remote Sensing | [10.3390/rs16163062](https://doi.org/10.3390/rs16163062) |
| 2024 | Advances in hyperspectral remote sensing for precision fertilization decision-making: a comprehensive overview | TURKISH JOURNAL OF AGRICULTURE AND FORESTRY | [10.55730/1300-011x.3243](https://doi.org/10.55730/1300-011x.3243) |
| 2025 | Remote and proximal sensing assessment of water status and its correlation with yield on almond orchards in Southeast Spain | Precision Agriculture | [10.1007/s11119-025-10290-w](https://doi.org/10.1007/s11119-025-10290-w) |
| 2025 | Chlorophyll content estimation in radiata pine using hyperspectral imagery: A comparison between empirical models, scaling-up algorithms, and radiative transfer inversions | Agricultural and Forest Meteorology | [10.1016/j.agrformet.2025.110402](https://doi.org/10.1016/j.agrformet.2025.110402) |
| 2025 | UAV hyperspectral remote sensing for crop nitrogen monitoring: progress, challenges, and perspectives | Smart Agricultural Technology | [10.1016/j.atech.2025.101507](https://doi.org/10.1016/j.atech.2025.101507) |
| 2025 | A high-precision spatial and spectral imaging solution for accurate corn nitrogen content level prediction at early vegetative growth stages | Computers and Electronics in Agriculture | [10.1016/j.compag.2025.109940](https://doi.org/10.1016/j.compag.2025.109940) |
| 2025 | Accurately estimating and revealing the patterns of leaf C:N:P stoichiometry with remote sensing and neural network methods in a karst area | Computers and Electronics in Agriculture | [10.1016/j.compag.2025.110006](https://doi.org/10.1016/j.compag.2025.110006) |
| 2025 | Integrating hyperspectral radiative transfer modeling and Machine learning for enhanced nitrogen sensing in almond leaves | Computers and Electronics in Agriculture | [10.1016/j.compag.2025.110195](https://doi.org/10.1016/j.compag.2025.110195) |
| 2025 | Tobacco yield estimation via multi-source data fusion and recurrent neural networks | International Journal of Applied Earth Observation and Geoinformation | [10.1016/j.jag.2025.104925](https://doi.org/10.1016/j.jag.2025.104925) |
| 2025 | Mapping of sun-induced fluorescence (SIF) in kiwifruit canopy using a 3D radiative transfer modeling and airborne hyperspectral imaging | Remote Sensing Applications Society and Environment | [10.1016/j.rsase.2025.101840](https://doi.org/10.1016/j.rsase.2025.101840) |
| 2025 | Global retrieval of canopy chlorophyll content from Sentinel-3 OLCI TOA data using a two-step upscaling method integrating physical and machine learning models | Remote Sensing of Environment | [10.1016/j.rse.2025.114845](https://doi.org/10.1016/j.rse.2025.114845) |
| 2025 | Distinct contribution of the blue spectral region and far-red solar-induced fluorescence to needle nitrogen and phosphorus assessment in coniferous nutrient trials with hyperspectral imagery | Remote Sensing of Environment | [10.1016/j.rse.2025.114915](https://doi.org/10.1016/j.rse.2025.114915) |
| 2025 | Assessment of Growth Status in Structured Orchards Using 3D LiDAR SLAM and Optimized Point Cloud Processing | IEEE International Conference on Industrial Informatics (INDIN) | [10.1109/indin64977.2025.11279545](https://doi.org/10.1109/indin64977.2025.11279545) |
| 2025 | Improved estimation of forage nitrogen in alpine grassland by integrating Sentinel-2 and SIF data | Plant Methods | [10.1186/s13007-025-01389-2](https://doi.org/10.1186/s13007-025-01389-2) |
| 2025 | From spectrum to yield: advances in crop photosynthesis with hyperspectral imaging | Photosynthetica | [10.32615/ps.2025.012](https://doi.org/10.32615/ps.2025.012) |
| 2025 | Estimating Winter Wheat Canopy Chlorophyll Content Through the Integration of Unmanned Aerial Vehicle Spectral and Textural Insights | Remote Sensing | [10.3390/rs17030406](https://doi.org/10.3390/rs17030406) |
| 2026 | UDAMSR Net: An Unsupervised Degradation-Aware Network for Enhancing the Spatial Resolution of Spectral Images for Crop Sensing | Engineering | [10.1016/j.eng.2026.01.031](https://doi.org/10.1016/j.eng.2026.01.031) |
| 2026 | DeepRTMTransfer: A Deep Learning Framework Combining PROSAIL and SCOPE Inverted Time-Series Traits for Grain Protein Content Estimation Under Multiple Environmental Stresses | IEEE Transactions on Geoscience and Remote Sensing | [10.1109/tgrs.2026.3653981](https://doi.org/10.1109/tgrs.2026.3653981) |
| 2026 | Hyperspectral Mapping of Pasture Nitrogen Content and Metabolizable Energy in New Zealand Hill Country Grasslands | AgriEngineering | [10.3390/agriengineering8050170](https://doi.org/10.3390/agriengineering8050170) |
| 2026 | Retrieval of Vegetation Nitrogen from Hyperspectral Remote Sensing: A Critical Review of Recent Methodological Advances | Remote Sensing | [10.3390/rs18183093](https://doi.org/10.3390/rs18183093) |
| 2026 | Impact of Spectral Resolution on SIF Quantification for Explaining Almond Yield Variability | The international archives of the photogrammetry, remote sensing and spatial information sciences/International archives of the photogrammetry, remote sensing and spatial information sciences | [10.5194/isprs-archives-xlix-b3-2026-1157-2026](https://doi.org/10.5194/isprs-archives-xlix-b3-2026-1157-2026) |
