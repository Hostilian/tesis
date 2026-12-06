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

## B2. Wang et al. (2022), Remote Sensing of Environment 279 (P01)

*Evaluating the role of solar-induced fluorescence (SIF) and plant physiological traits for leaf nitrogen assessment in almond using airborne hyperspectral imagery.* [doi:10.1016/j.rse.2022.113141](https://doi.org/10.1016/j.rse.2022.113141). Key `Wang2022evaluating`. Basis: **FT** (publisher PDF via CZU access, read 6 Dec 2026; private copy, not in Git).

**Design**
- Same orchard as P02/P03: about 1,240 ha near Robinvale, north-west Victoria, Australia; sandy loam; planted 2006–2007; Nonpareil 50 %, Carmel 33 %, Price 17 % (p. 3).
- Pre-harvest, 2019/20 and 2020/21 seasons. **15 plots**, the same plots in both years; four trees per plot (two Nonpareil, two Carmel) (p. 3).
- Leaf lab N by Dumas combustion on 20 leaves per plot; also Dualex, FluorPen and PolyPen on the same leaves (p. 3).
- Fertigation: 326 kg N/ha (2019/20) and 330 kg N/ha (2020/21); irrigation 11,465 and 12,795 m³/ha (p. 3).
- Airborne only: hyperspectral 400–1000 nm, 371 bands, 40 cm pixels; thermal camera, 60 cm (p. 5). **No Sentinel-2 in this paper.**

**Method**
- Crown segmentation from the 40 cm image (Niblack and Phansalkar thresholds, NDVI > 0.72), then mean crown spectra per plot (p. 5).
- SIF by the three-band Fraunhofer line depth method at 762 nm vs 750 and 778 nm (p. 6). Thermal CWSI from crown temperature (p. 6).
- FluSAIL look-up table of **50,000** simulations, inverted with a neural network (p. 7). P02 and P03 report 500,000 for the same method.
- Leaf N models: random forest and Gaussian process regression; leave-one-out cross-validation (15-fold per year, 30-fold for both years); VIF > 5 removes collinear inputs (pp. 7–8).

**Reported results**

| Item | Value | Page |
|---|---|---|
| Mean lab leaf N | 2.07 % (2020), 2.36 % (2021) | 8 |
| Cab alone, both years | r² 0.49, RMSE 0.16 % | 1, 11 |
| Cab + SIF, both years (Gaussian process) | r² 0.95, RMSE 0.05 % | 1, 11 |
| "Final model … across years" | r² 0.96 | 11 |
| SIF vs leaf N | r² 0.60 (2020), 0.55 (2021), 0.74 combined | 9 |
| TCARI/OSAVI vs leaf N | r² 0.57 (2020), 0 (2021) | 9 |
| Retrieved LAI vs leaf N | not significant | 10 |
| Thermal CWSI vs leaf N | not consistent, not significant | 11, 13 |

- p. 11 gives both r² 0.96 and r² 0.95 for what reads as the same two-year model; the abstract and conclusion use 0.95. Cite 0.95.
- Authors' limits: field leaves came from lower crown layers while the image sees the top (p. 15); results are for one well-fertilised orchard with high N.

## B3. Wang et al. (2024; volume 2025), Precision Agriculture 26, 13 (P03)

*Assessing plant traits derived from Sentinel-2 to characterize leaf nitrogen variability in almond orchards: modeling and validation with airborne hyperspectral imagery.* [doi:10.1007/s11119-024-10198-x](https://doi.org/10.1007/s11119-024-10198-x). Key `Wang2024assessing`. Basis: **FT** (publisher PDF, read 6 Dec 2026; private copy). Springer labels the article type "Review", but it is a primary study.

**Design**
- Same 1,200 ha orchard (Robinvale). Field: **12 plots in 2020, 24 in 2021** (the same 12 plus 12 new) (p. 4). P01 and P02 say 15 plots in both years for the same campaigns.
- Sentinel-2B 13 Feb 2020 and Sentinel-2A 23 Jan 2021; L1C to L2A with Sen2Cor 2.8.0; 20 m and 60 m bands resampled to 10 m (p. 9).
- Only Sentinel-2 pixels with NDVI > 0.7 and away from block edges were used (p. 9).

**Method**
- FluSAIL look-up table, 500,000 simulations, resampled to the Sentinel-2 bands; neural network retrieves Cab, Cw, Cdm, LAI (pp. 8–9).
- 16 Sentinel-2 vegetation indices compared with the traits (Supp. Table 3).
- Sentinel-2 model trained on pixels drawn from the **airborne N map** (60 % train, 40 % test), then checked against field N (p. 10). The field plots are therefore not the only reference.

**Reported results**

| Item | Value | Page |
|---|---|---|
| Sentinel-2 Cab + Cw + Cdm, 2020 | r² 0.79, RMSE 0.12, nRMSE 24 % | 16 |
| Same, 2021 | r² 0.72, RMSE 0.08, nRMSE 18 % | 16 |
| Same, both years | r² 0.82, RMSE 0.09, nRMSE 13 % | 1, 17 |
| Airborne Cab + SIF | r² 0.91 (2020), 0.86 (2021) | 16 |
| Airborne vs Sentinel-2 N maps, 2021 | r² 0.82, n = 54,661 pixels | 17 |
| Blocks within 10 % nRMSE of airborne | 56 of 73 | 17 |
| Sentinel-2 Cab vs leaf N | r² 0.68 (2020), 0.64 (2021) | 14 |
| CI red-edge vs leaf N | r² 0.18 n.s. (2020), 0.56 (2021) | Results 3.2 |

- This settles the P02 RMSE question for the Sentinel-2 model: 0.12 in 2020 and 0.08 in 2021.
- Sentinel-2 fit slope 1.6, intercept −1.36: the model compresses extreme N values (p. 17).
- Authors' limits: 1-D canopy model (4SAIL) works here because the canopy is dense and uniform; 3-D models are needed where structure varies; soil effects not studied (Discussion).

## B4. W-A-03: the three Wang papers side by side

| | P01 (RSE 2022) | P02 (Acta Hort. 2024) | P03 (Prec. Agric. 2025) |
|---|---|---|---|
| Data | Airborne hyperspectral + thermal | Airborne + Sentinel-2 | Airborne + Sentinel-2 |
| Plots | 15 + 15 | 15 + 15 | 12 + 24 |
| Look-up table | 50,000 | 500,000 | 500,000 |
| Best airborne model | Cab + SIF, r² 0.95 (both years) | Cab + SIF, r² 0.91 / 0.86 | Same as P02 |
| Sentinel-2 model | — | Cab + Cw + Cdm, r² 0.79 / 0.72 / 0.82 | Same r²; RMSE 0.12 / 0.08 |
| Validation | Leave-one-out on plots | Leave-one-out on plots | Train on airborne map pixels, test on field N |

Facts for B-01 and B-09 (no conclusions):
- All three use one Australian orchard, one cultivar mix, two seasons, pre-harvest only. None tests another orchard, region or date in the season.
- Plot counts and look-up-table size differ between papers that describe the same campaigns. When citing a number, name the paper.
- Sentinel-2 needed SWIR-based traits (Cw, Cdm) to reach r² ≈ 0.8. Single indices changed sign or significance between years in all three papers.

## B5. Oswald et al. (2024; volume 2025), Precision Agriculture 26, 12 (P17)

*3D radiative transfer modeling of almond canopy for nitrogen estimation by hyperspectral imaging.* [doi:10.1007/s11119-024-10207-z](https://doi.org/10.1007/s11119-024-10207-z). Key `Oswald20243d`. Basis: **FT** (open access, CC BY 4.0).

- One 55 ha orchard, Woodland, California; Nonpareil and Monterey, planted 2012; July 2022 only; **107 trees**, one leaf sample each (Kjeldahl) (p. 4).
- Drone hyperspectral (Pika L, 400–1000 nm, used to 900 nm), 100 m above ground (p. 4).
- 3-D ray tracing (LESS) with one tree model in a 5 × 5 scene; 16,500-run look-up table (p. 7).
- 50 × repeated 20-fold cross-validation (p. 10). Measured leaf N 1.96–3.17 % (p. 10).
- Best results are low: elastic net R² 0.250, lasso 0.249; LESS look-up table 0.116, or 0.235 with interpolation; only two of ten single indices beat the mean (TCARI 0.068, R434 0.198) (pp. 11–12, 15–16).
- Authors' point: commercial orchards have a narrow, high N range, which lowers R² compared with fertiliser trials (Discussion).

## B6. Chakraborty et al. (2025), Computers and Electronics in Agriculture 234, 110195 (P18)

*Integrating hyperspectral radiative transfer modeling and Machine learning for enhanced nitrogen sensing in almond leaves.* [doi:10.1016/j.compag.2025.110195](https://doi.org/10.1016/j.compag.2025.110195). Key `Chakraborty2025integrating`. Basis: **FT** (publisher HTML and PDF via CZU access, read 6 Dec 2026).

- **Leaf level only** (lab spectroradiometer, 350–2500 nm), not image data. Two Central Valley orchards, July 2022 and June–July 2023; 190 samples (Table 1).
- PROSPECT-PRO protein retrieval in 2100–2139 and 2160–2179 nm; N = protein / 4.43 (Section 2.3.2).
- Raw PROSPECT-PRO N vs measured: R² −2.88; after per-year bias factors R² 0.19 (Section 3.1.3).
- Hybrid (synthetic spectra + multitask Gaussian process): R² 0.54, RMSE 0.03 mg/cm²; PLSR R² 0.75; best index NDNI (uses SWIR) R² 0.49 (Section 3.2).
- Relevance to the thesis: protein and N signals sit in SWIR at 2100–2200 nm. Sentinel-2 band 12 (about 2190 nm, 20 m) only touches this range. This is a fact about band placement, not a tested result.

## B7. Doll, Serrano & Freire de Andrade (2021), Acta Horticulturae 1327, 253–260

*Almond production in Portugal: planting trends and production challenges within a developing industry.* [doi:10.17660/ActaHortic.2021.1327.33](https://doi.org/10.17660/ActaHortic.2021.1327.33). Key `Doll2021almond`. Basis: **AB only**. The full text needs an ISHS member login; CZU access does not cover it (checked 6 Dec 2026).

- From the abstract: northern rain-fed almond about 20,000 ha at about 650 kg kernel/ha; southern traditional almond about 7,400 ha mixed with olive at about 150 kg/ha.
- Irrigated plantings near the Tejo and Guadiana: about 6,000 ha bearing plus 6,000 ha young; 1,500–2,500 kg kernel/ha in well-kept orchards; production expected to pass 50,000 t kernel by 2030.
- No phenology calendar in the abstract, so it does not close B-07.

## B8. What the papers say about sampling dates (B-07, partial)

| Source | Sampling time | Region |
|---|---|---|
| P01, P03 | Pre-harvest, mid-February (southern summer) | Victoria, Australia |
| P17, P18 | July, following the Almond Board of California protocol | California |

- No paper read so far gives an Alentejo almond calendar. Southern-hemisphere February maps roughly to northern-hemisphere August, but that is an inference, not a source.
- Still needed: an Alentejo or Iberian almond phenology source (INIAV, COTHN or grower records) to pick Sentinel-2 dates.

## B9. Oliveira (2024), Scientia Horticulturae 331, 113151: Portuguese almond flowering (B-07)

Read 6 Dec 2026 in full text (HTML) through CZU access. Basis: FT. [doi:10.1016/j.scienta.2024.113151](https://doi.org/10.1016/j.scienta.2024.113151). Review article.

- Alentejo holds the modern, irrigated, intensive almond plantings. Algarve and Trás-os-Montes are the traditional regions. The paper cites Doll et al. (2021) for this.
- National figures: 58,404 ha and 41,452 t in 2021, with a mean yield of 710 kg/ha against a world mean of 1915 kg/ha. Source cited: FAOStat 2023.
- Growers seek late-blooming cultivars to avoid frost at full flowering. The paper cites Queirós (2020) and Doll et al. (2021).
- The only dated flowering figures are for Trás-os-Montes. There, Portuguese cultivars bloom on average in the second week of February and foreign cultivars about three weeks later (Cordeiro & Monteiro 2002). 'Pegarinhos' and 'Molar' can flower in mid-January.
- A table of traditional Portuguese cultivars rates each one's flowering season qualitatively (very early to late), with no dates.
- **For B-07:** the paper gives **no Alentejo-specific flowering calendar and no BBCH dates.** The nearest published dates are for Trás-os-Montes cultivars, which are not the foreign late-flowering cultivars planted in Alentejo. Leads still open:
  - Queirós (2020), cited here.
  - Queirós et al. (2026), *Acta Hort.* 1457, on Soleta and Lauranne at super high density.
  - Arroyo et al. (2022), *Span. J. Agric. Res.* 20, e0901, which has a BBCH phenology record for Lauranne and four other cultivars in the Guadalquivir valley (open access; only the abstract has been read so far).
  - Grower records.

## B10. Arroyo, Herencia & Capote (2022), Span. J. Agric. Res. 20, e0901: almond flowering in the Guadalquivir valley (B-07)

Read 6 Dec 2026 in full text (open-access PDF). Basis: FT. [doi:10.5424/sjar/2022203-18828](https://doi.org/10.5424/sjar/2022203-18828).

- **Site and design:** irrigated almond in the Guadalquivir valley, Andalusia. Five cultivars ('Carreró', 'Marta', 'Lauranne', 'Marcona', 'Guara') under organic and conventional management, observed 2018–2021.
- **Method:** flowering recorded on the BBCH scale as first open flowers, full flowering (more than 50 % open) and all petals fallen, on two trees per cultivar, replicate and management (Hack et al. 1992; Sakar et al. 2019).
- **Findings stated in the text:**
  - The onset of flowering moved earlier by 12 days (conventional) and 13 days (organic) between 2018 and 2021.
  - Mean temperature from 15 Jan to 15 Mar rose by 2.98 °C over the same years, and chilling hours fell each year.
  - Flowering lasted on average 19 days under conventional management and 15 days under organic.
  - 'Carreró' and 'Marcona' flowered earliest.
- **Figure 2 values (to check against the PDF):** the parsed chart values for 2018 run from about 42 to 69. For 'Lauranne' they read 59.5 → 69. They are probably day of year, which would put Lauranne's 2018 flowering in late February to about 10 March. The axis was not readable in the text extraction, so **check the figure before using any date.**
- **For B-07:** this is the nearest published BBCH flowering record for cultivars that are also planted in Alentejo. It is southern Spain, not Alentejo, and the dates move by up to two weeks between years. Any Sentinel-2 date choice built on it should allow a window of several weeks.
- The paper's reference list adds **Sakar et al. (2019)**, a BBCH codification of almond phenology: *Scientia Horticulturae* 247, 224–234, [doi:10.1016/j.scienta.2018.12.024](https://doi.org/10.1016/j.scienta.2018.12.024). It defines the growth stages that a sampling calendar would use.
