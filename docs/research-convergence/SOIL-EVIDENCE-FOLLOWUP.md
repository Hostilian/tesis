# Soil evidence follow-up — 2026-12-04
Research evidence notes, not thesis results/discussion/conclusions, independent replication or approved scope change. See [master directive](README.md), [existing soil plan](../SOIL_LINK_PLAN.md), [SOIL-5](../../research/SOIL_FIVE_TRACK_PROGRAM_2026-11-23.md). No private data or correspondence.

## Source-checked results and experiment decisions
| ID | Publisher evidence and locator | Reported results | Limits / next action |
|---|---|---|---|
| P07 | [Farzamian et al. 2025](https://doi.org/10.3390/rs17162877), section 3.3–3.4, Table 3 | maxBSI linear regression SOC R² 0.52, RMSE 0.16 percentage points, RPD 1.45, LCCC 0.70. Clay R² 0.68, sand 0.76, EC(e) 0.15 under maxBSI LR; different targets, not a universal model. | Compare median, R90 and maxBSI mosaics under identical nested spatial splits. Separate moisture, texture and salinity. Local calibration not transfer. |
| P08 | [van Wesemael et al. 2024](https://doi.org/10.1016/j.geoderma.2024.117113), abstract | Continental SOC R² 0.41 croplands and 0.28 permanently vegetated areas. | Separate bare-ground and vegetated-domain performance; examine actual validation protocol before direct comparison. |
| P09 | [Wetterlind et al. 2025](https://doi.org/10.1111/ejss.70054), sections 3.3–3.5 | Of 34 sites, 8 SOC RPD >1.5, 2 >2.0, 8 <1.1. Texture addition mean RPD gain 0.16; leave-one-out site-specific validation. | Use texture-only, satellite-only and fused features; held-out sites needed. RPD is reference SD divided by prediction RMSE, not R². |
| P10 | [Broeg et al. 2024](https://doi.org/10.1111/gcb.17608), [open full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC11626691/), abstract | SOC level R² 0.61, RMSE 5.6 g/kg; direct temporal trend validation R² 0.16. | Separate levels, slopes and carbon stocks. Need repeated reference measurements. No trend inference from two predicted maps alone. |
| P11 | [Moussaid et al. 2026](https://doi.org/10.1186/s13717-026-00769-3), spatial autocorrelation section | Review reports ~0.05–0.15 R² declines in limited paired random vs block validation comparisons. | Not a universal correction; evaluate our own splits. Distinguish interpolation, region transfer, time transfer and design-based map accuracy. |
| P19 (new) | [Idrees, Cabral & Jamal 2026](https://doi.org/10.1111/sum.70310), abstract and data availability statement, first published 28 Sep 2026 | RF on Google Satellite Embeddings: spatial CV R² 0.34, RMSE 19.2 gC/kg, MAE 13.2 gC/kg; independent 43 samples R² 0.44, RMSE 19.89 gC/kg, MAE 15.50 gC/kg. Compared S1/S2 + terrain/climate with embeddings; RFECV, RF, gradient tree boost, CART. | Full methods/data/code to request through appropriate authorized academic channels. No automatic access. Compare with simple models and same folds; do not claim new Portugal SOC mapping novelty. |
| D18 (new) | [Broeg replication data/code v1](https://zenodo.org/records/14191435), DOI 10.5281/zenodo.14191435 | SOC_data.csv, training_data.csv, LTM_data.csv, CV predictions and R Markdown listed. Field_ID and Sample_Year join keys; 0–15 cm SOC in g/kg. | Record licence CC BY-NC-ND 4.0; read/execute locally for noncommercial research as allowed, do not redistribute adapted data or code without permission. No files downloaded or executed here. |

All values above are publisher-reported and target/protocol-specific. P19 has not been added as a verified citation edge to any other paper. Verify author and bibliographic metadata through the repository's DOI checker before formal thesis inclusion. No claims of independent validation by this project.

## Reuse-first audit
- Existing [soil_link.py](../../pipeline/src/soil_link.py) already implements masks, deduplicated overpasses, feature extraction, terrain, SoilGrids comparison, spatial grouping, nested CV, location baseline, spatial surrogates, multiple-testing correction and applicability. Do not write another soil ingestion pipeline.
- [run_soil_link.py](../../pipeline/run_soil_link.py) provides demo, power, features, evaluate, availability and applicability CLI routes; [Linux guide](../../linux/README.md) already exists.
- Existing documentation reports 27 Nov synthetic controls, 10 seeds for each of five scenarios, and a small real bare-surface availability check (one usable point of three). These are historical repository claims, not a new experiment or field labels. Inspect actual output receipts before citing.
- Existing SOIL-5 and the new five programmes have different identifiers and goals: SOIL-01/02/04 overlap A/E, SOIL-03 informs A, SOIL-05 overlaps A; B/C/D extend beyond these. Preserve both, do not silently relabel.

## Executable next steps, per lane
| Lane | Next deliverable | Acceptance / blocker |
|---|---|---|
| A soil | Reuse existing CLI demo; inspect source data for D18 locally, licence-aware; protocol for maxBSI/median/R90 and texture ablation; discuss P19 paired benchmark. | No permitted Portugal lab data yet; no real target fit. Test by field, location and year. |
| B nitrogen | Original Wang paper methodology and dry matter/chlorophyll confounder matrix; compare baseline and physical trait retrieval; sampling support. | Need permitted dated lab leaf/canopy references and matching imagery. |
| C SR | Native-resolution and interpolation baseline, spectral fidelity and downstream evaluation plan; examine model code/licence before execution. | Independent paired imagery and acquisition metadata needed; no invented fine-scale values. |
| D fusion | Pre-register S1/S2 + climate/terrain versus embeddings, modality ablation and missing data strategy based on P19. | Need actual access to labels, temporal alignment and documented embedding availability. |
| E change | Reuse Alqueva/Neves-Corvo case study manifests; distinguish optical changes from SOC trends. | Independent reference for temporal changes; no causal claims. |

## Collaboration agenda (public research only)
P19 author Saad Ahmed Jamal lists University of Évora computer science and MED/CHANGE affiliations. Ask about data availability, sample depth/date/method, holdout design, feature selection within folds, reproducibility of embeddings, baseline comparison, uncertainty, geographic transfer and potential small extension. Published authorship is public evidence; no personal correspondence included. Data/code are available only upon reasonable request according to paper, not downloaded or approved. Draft communications remain private.

## Decision checkpoints
1. Compare existing pipeline against P07/P09 before adding model families.
2. Run a synthetic or public non-restricted benchmark only as software verification; report exact commands, hashes, environment and failures.
3. For D18, read licence and file inventory, reproduce original R analysis locally without changing or redistributing supplied assets; independent Python comparison only where allowed.
4. For P19, identify a valid access route, freeze predefined splits, evaluate mean/location-only, linear and RF, then compare embeddings and fusion. No performance guarantee.
5. For all lanes preserve both negative and positive results and no empirical claims without recorded independent validation.
