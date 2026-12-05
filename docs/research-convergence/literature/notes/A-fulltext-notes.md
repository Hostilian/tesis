# Programme A: full-text reading notes

Literature-review support only. Method of reading as in [E-fulltext-notes.md](E-fulltext-notes.md); spot-check numbers against the PDF before citing. Earlier full-text notes for P07, P09 and P19 are in [SOIL-EVIDENCE-FOLLOWUP.md](../../SOIL-EVIDENCE-FOLLOWUP.md).

---

## A1. Broeg et al. (2024), SOC change from space, Bavaria (P10)

*Spatiotemporal monitoring of cropland soil organic carbon changes from space.* Global Change Biology 30, e17608. [doi:10.1111/gcb.17608](https://doi.org/10.1111/gcb.17608). Key `Broeg2024spatiotemporal`. Read from [PMC11626691](https://pmc.ncbi.nlm.nih.gov/articles/PMC11626691/).

**Design**
- Region: Bavaria, Germany. Period 1986–2022 (§2.1–2.2).
- 1,723 samples at 796 sites from three surveys: long-term monitoring (100 sites, 696 samples, resampled seven times), Humus Database (331 sites, 662 samples), German Soil Inventory (365 sites, 365 samples) (Table 1). Depth 0–15 cm.
- Imagery: Landsat 5/7/8/9 and Sentinel-2, FORCE Level-2, March–October, < 70 % cloud, 30 m, six bands; Landsat adjusted to Sentinel-2 (§2.4.1).
- Bare soil: NDVI < 0.4 and NBR2 < 0.16; observations averaged over ±4 years around each sampling date (§2.4.1).
- Covariates: SRTM elevation, soil-landscape map (§2.4.2).
- Model: one spatiotemporal SVM (radial kernel); forward feature selection kept red, two chromatic coordinates, NBR2, elevation and soil-landscape unit (§2.5).
- Validation: **spatial 10-fold cross-validation**, keeping all samples from one site together (§2.6).

**Reported results**

| Subset | n | R² | RMSE (g/kg) | RPD |
|---|---|---|---|---|
| All | 1,723 | 0.61 | 5.58 | 1.57 |
| Long-term monitoring | 696 | 0.57 | 5.56 | 1.44 |
| Humus Database | 662 | 0.55 | 4.15 | 1.49 |
| Soil Inventory | 365 | 0.69 | 7.54 | 1.73 |

(Table 2)

- Change over time: predicted vs measured SOC trends at the monitoring sites, R² 0.16 (abstract; §3.4 says 0.17). Sites were sorted into decreasing / stable / increasing with about 5 % confusion between the two opposite classes (§3.4, Fig. 8).
- 10-year changes in the Humus Database: **no significant correlation** with predictions (§3.4).
- Signal-to-noise: the change signal only exceeded prediction noise after about 25–30 years of record (§2.6.1, §4.3).
- Weak subsets: silt soils R² 0.09 (n = 13); loam and sand 0.12–0.16 (§3.5).
- Authors' limits: linear trends only; ±4-year windows; short-term change not detected; underprediction above about 40 g/kg; one region (§4).

**Availability:** article CC BY 4.0. Data and code on Zenodo, [doi:10.5281/zenodo.14191435](https://doi.org/10.5281/zenodo.14191435); the Zenodo record's own licence was recorded earlier as CC BY-NC-ND 4.0 ([SOIL-EVIDENCE-FOLLOWUP.md](../../SOIL-EVIDENCE-FOLLOWUP.md), D18). Check which applies to which file before reuse.

**Relevance:** the strongest published evidence on whether satellite soil-carbon maps can track change. The answer it gives: levels yes (R² about 0.6), decade-scale change no, multi-decade direction roughly. For A-09 and E-07: a 2018 → 2025 record is seven years, against the 25–30 years this paper needed before change exceeded prediction noise.
