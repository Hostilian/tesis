# T49: Can free satellite imagery plus open soil chemistry predict metals underground?

20 Dec 2026. Quick feasibility check, done at uE's request. The orchard paper was not touched.

## Verdict

1. **This doesn't help the orchard and water paper. It would be a separate project.** It shares no data, study area or question with the paper. Adding it would split the one paper into two stories.
2. **The pilot found that the satellite sees mine waste, not what lies beneath it.** At the one Iberian Pyrite Belt site with open soil chemistry, Sentinel-2 separates mine waste from natural soil well (AUC 0.91 under spatial CV). It also predicts As, Pb and Cu moderately well, but only because waste is metal-rich. Within natural soil, which is the "what is underneath" case, skill is zero or negative for every metal and every model. That holds even for perfect lab spectra resampled to Sentinel-2 bands.
3. **The idea itself isn't new.** Remote-sensing alteration mapping and data-driven mineral prospectivity are established fields, and so is predicting soil heavy metals from Sentinel-2 or hyperspectral data with ML. The Trimpancho site was already studied with multi-scale spectroscopy (Silva et al. 2026). A regional version would need data hosts this environment blocks (see below).

Recommendation: drop it from the paper. If uE wants it as a later, separate study, the honest framing is a validation paper: "how much of the published satellite heavy-metal skill survives spatial CV and a background-only test". The pilot points to "very little".

## 1. Open soil and sediment chemistry with coordinates

| Source | What | Density near the Pyrite Belt | Access from here |
|---|---|---|---|
| LNEG geochemical atlas / SPZ stream-sediment surveys | Stream sediments, many elements | Regional, low density | geoportal.lneg.pt blocked |
| FOREGS Geochemical Atlas of Europe | Soil, stream sediment, roughly 1 site per 5,000 km² | A handful of sites in the whole belt | weppi.gtk.fi blocked |
| GEMAS | Agricultural soils, 1 site / 2,500 km² (Zenodo 5770107 has only the paper PDF) | A handful | gemas.geolba.ac.at blocked |
| LUCAS topsoil (Cu, Pb, Zn in 2009/2015 rounds) | ~2 km grid points, EU | Some points, needs ESDAC registration | esdac.jrc.ec.europa.eu blocked |
| USGS NGDB / NURE | US only | none | mrdata.usgs.gov blocked |
| **Trimpancho dataset, Zenodo 23120884 (CC-BY 4.0)** | 163 soil and waste samples, pXRF Fe, As, Cu, Pb, Zn, Mn, plus ASD lab spectra, Huelva, Spain | One 3 km × 0.9 km mine site | **Used** |
| Zenodo 18400658 | Lab spectra plus Zn, Pb, Cd | Not Iberian | Not used |

**Rota Única R&D repository** (Hostilian/rota-unica-rd, commit 25770b2): the lab data covers almond orchards. It has 2 leaf analyses (Alvito 1 and 3, Aug 2025, 12 nutrients) and a register of 343 orchard soil reports. Those reports are tied to 57 sampling pins at Aljustrel, Alvito, Baronia and Fortes. The soil values are kept out of Git, so they aren't in the repo. These are fertility analyses of fertilised orchard soil at 57 locations. They can't show metals coming up from depth. The Aljustrel pins do sit near a large Pyrite Belt mine, so one thing could be done later: check whether micronutrient Cu, Fe and Zn there differ from the other farms. That would be a curiosity, not a study.

**From uE's 40 GB of laptop files**, only one kind would help: tables of soil, stream-sediment or rock samples with coordinates and total metal values (Cu, Fe, Pb, Zn, As). Examples are exploration soil grids or LNEG survey tables. Orchard fertility reports, leaf analyses, photos and PDFs won't help.

## 2. Free mineral-sensitive imagery

- **Sentinel-2** (10–20 m, 2015–): iron-oxide and clay band ratios, used here. Too coarse in the SWIR to tell minerals apart.
- **ASTER** (15–90 m, 6 SWIR bands, standard for alteration mapping): 53 L1T scenes over the belt on Planetary Computer. The SWIR detector failed in April 2008, so only pre-2008 SWIR is usable.
- **EMIT** (60 m hyperspectral, 2022–): NASA Earthdata login. It isn't on Planetary Computer.
- **EnMAP** (30 m hyperspectral): free with DLR registration.
- **PRISMA** (30 m hyperspectral): free with ASI registration. It has been used for acid-mine-drainage minerals in SE Spain (Cartagena–La Unión; Pereira et al. 2025, doi:10.3390/rs17152582).

All of these see only the top millimetres of the surface. Under vegetation or farmland they see the plants or the crop, not the rock.

## 3. Literature (DOIs checked on Crossref)

- Review of heavy metals in soil and vegetation by remote sensing: doi:10.3390/rs16173221 (2024).
- Typical Sentinel-2 + ML soil-metal studies: Yu et al. 2023, Pb and Cd, doi:10.3390/rs15092299; Fu et al. 2024, RF, Yellow River Delta, doi:10.1038/s41598-024-62087-y. Most of these papers report random-split CV.
- Mineral prospectivity mapping, uncertainty and validation: Zuo 2021, doi:10.1007/s11053-021-09871-z; Zhang et al. 2024, doi:10.1007/s11053-024-10322-8; Senanayake et al. 2023, doi:10.3390/rs15164074.
- The same site as our pilot: Silva et al. 2026, doi:10.3390/su18126038.

The physics is well known: optical sensors respond to iron oxides, clays, sulfates, organic matter and vegetation. Metal values follow those only where they share a source, as in mine waste and gossans.

## 4. Pilot: Trimpancho, Iberian Pyrite Belt

The rule below was set before any score was seen. It is written at the top of each script.

- Samples: 163 (69 background metavolcanic soil, 76 iron-oxide waste, 9 sulfate, 7 sulfide, 2 unclassed). Targets are log10 pXRF values. Zn has one missing value, so n = 162.
- Imagery: Sentinel-2 L2A, 16 dates from Jul–Aug 2025 with cloud below 1%. Per-pixel median with an SCL mask, 3×3 window. Features are 10 bands plus 6 indices.
- Upper bound: the same samples' lab spectra resampled to the S2 bands. This is what a perfect, clean S2 pixel could give.
- Models: mean-only baseline, ridge, random forest and LightGBM. The ML models had no tuning to the scores.
- CV: random 5-fold, shown only for contrast; 250 m spatial blocks with GroupKFold 5 over 5 grid offsets (main result); and leave-one-strip-out, 5 west–east strips of about 630 m each. The strips are the closest this single site allows to "hold out a deposit".

R² under 250 m block CV, all samples (S2 pixels; lab spectra in brackets):

| Metal | Ridge | RF | LightGBM |
|---|---|---|---|
| As | 0.40 (0.47) | 0.36 (0.46) | 0.31 (0.43) |
| Pb | 0.34 (0.25) | 0.30 (0.29) | 0.25 (0.23) |
| Cu | 0.25 (0.32) | 0.20 (0.28) | 0.08 (0.21) |
| Fe | 0.21 (0.62) | 0.23 (0.51) | 0.09 (0.51) |
| Zn | 0.02 (−0.36) | −0.01 (−0.22) | −0.12 (−0.53) |

With background soil only (n = 69), every metal and model scores R² from −0.49 to +0.03 with S2, and from −0.54 to −0.02 with lab spectra. The best is ridge Zn at 0.03, which is noise.

Mine waste vs background (AUC): S2 logistic 0.906 under block CV and 0.908 under strip CV. RF scores 0.86–0.88.

Permutation test (S2, all samples, block CV, one grid offset): ridge p = 0.001 (999 permutations, the smallest p that count allows) for As, Pb, Cu and Fe; Zn p = 0.78. RF p = 0.01 (99 permutations, the smallest possible). These p-values ignore spatial autocorrelation, so they overstate the evidence. Either way they only confirm the waste-vs-background signal.

Other things to know:

- Machine learning did not beat ridge regression here, and LightGBM was worst. With 160 samples, simpler is better.
- Random CV is only slightly above block CV at this site. The site is small and sampled densely, though, so this says little about regional leakage.
- Limits: one site, pXRF rather than lab ICP, and 20 m pixels over piles a few tens of metres wide. Imagery is from 2025, and samples were taken around 2025 (dates not in the file).

## Files

- `T49_scripts/t49_extract.py`: Sentinel-2 values at the samples. Note that earth-search keeps offset −0.1 in its metadata although the pixels are already corrected (`earthsearch:boa_offset_applied`), so offset 0 is used, the same as in the thesis repo.
- `T49_scripts/t49_models.py`: models, CV, classification and permutations. Seed 20261220.
- `T49_data/raw/`: the Zenodo files with SHA256SUMS.txt. `T49_data/s2_features.csv` and `s2_scenes.json` hold the S2 inputs. `T49_scores.csv`, `T49_classification.csv` and `T49_run.json` hold the results.
- Rerun: `python3 T49_scripts/t49_extract.py` (needs earth-search, about 3 min), then `python3 T49_scripts/t49_models.py` (about 8 min).
