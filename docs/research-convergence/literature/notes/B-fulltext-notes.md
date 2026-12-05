# Programme B: full-text reading notes

Literature-review support only. Method of reading as in [E-fulltext-notes.md](E-fulltext-notes.md); spot-check numbers against the PDF before citing.

---

## B1. Wang et al. (2024), Acta Horticulturae 1395 (P02)

*Monitoring leaf nitrogen in almond orchards using airborne hyperspectral and Sentinel-2 imagery.* Acta Hort. 1395, 149–156. [doi:10.17660/ActaHortic.2024.1395.20](https://doi.org/10.17660/ActaHortic.2024.1395.20). Key `Wang2024monitoring`. Read from the [author-group PDF](https://quantalab.ias.csic.es/pdf/ISHS_Anne.pdf).

**Design**
- Site: one commercial almond orchard of about 1,200 ha in the **Mallee region, Victoria, Australia** (p. 150). This settles the B-09 question: the Wang series is Australian.
- Years: 2020 and 2021, pre-harvest.
- 15 monitoring plots; in each, 100 leaves from four trees sent for lab leaf N (p. 151). Lab method not stated.
- Airborne: hyperspectral, 371 bands, 400–1000 nm, 5.8 nm FWHM, 40 cm pixels from 550 m; flights 17 Feb 2020 and 31 Jan 2021 (Table 1).
- Sentinel-2: two cloud-free L1C scenes (13 Feb 2020, 23 Jan 2021), Sen2Cor to L2A, resampled to 10 m, NDVI > 0.75 mask (pp. 150–152).

**Method**
- Radiative transfer: FluSAIL (Fluspect-Cx + 4SAIL), look-up table of 500,000 simulations per sensor; a neural network inverts it (pp. 151–152).
- Traits retrieved: airborne Cab, Ccar, Anth, Cx, Cdm, LAI; Sentinel-2 Cab, Cw, Cdm, LAI.
- SIF from the O₂-A band at 760 nm (airborne only).
- Leaf N model: random forest; variance inflation factor and out-of-bag importance to pick predictors; **leave-one-out cross-validation over the 15 plots** (p. 153).

**Reported results**

| Model | r² | RMSE (% leaf N) | Page |
|---|---|---|---|
| Airborne Cab + SIF, 2020 | 0.91 | 0.05 | 153–154 |
| Airborne Cab + SIF, 2021 | 0.86 | 0.05 | 153–154 |
| Airborne Cab only | 0.74 | 0.11 | 153 |
| Sentinel-2 Cab + Cw + Cdm, 2020 | 0.79 | 0.08 **or** 0.12 | 153 vs 154 |
| Sentinel-2 Cab + Cw + Cdm, 2021 | 0.72 | 0.12 **or** 0.08 | 153 vs 154 |
| Sentinel-2, both years | 0.82 | 0.09 | 154 |
| Airborne vs Sentinel-2 maps, > 50,000 pixels | 0.82 | 0.07 | 154 |

- **RMSE inconsistency confirmed.** p. 153: "RMSE of 0.08% in 2020 … RMSE of 0.12% in 2021". p. 154: "RMSE=0.12% … in 2020, and … RMSE=0.08% … in 2021". The years are swapped. There is no table to settle it. Cite the r² values only, or ask the authors.
- **The "0.91 airborne" figure** that circulated in earlier notes comes from this paper (airborne Cab + SIF, 2020), not from the 2022 RSE paper.
- Single Sentinel-2 indices were unstable between years: red-edge chlorophyll index r² 0.18 (2020, not significant) vs 0.56 (2021) (p. 153).
- Authors' limits: one green band limits pigment retrieval; Sentinel-2 maps diverge at very high N (soil and shadow in 10 m pixels); LAI explains little in a dense orchard.

**What this means for B-01 and B-09 (facts, not conclusions)**
- n = 15 plots per year, one orchard, leave-one-out validation. There is no held-out orchard or year in this paper.
- Transfer to Portugal would change cultivar, rootstock, irrigation, soil and sun angle at the same time. No paper found so far tests any of these.

## B2. Other B papers

The 2022 RSE paper (P01), the 2024/2025 Precision Agriculture paper (P03) and the California papers (P17, P18) are behind paywalls. They stay at basis `AB` until read through the CZU library.
