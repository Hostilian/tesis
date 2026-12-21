# T48: open problems where this project could make a real leap

Date: 20 Dec 2026. Scope: a literature scan (Science, Nature family, ESSD, RSE, recent preprints) on satellite mapping of agricultural expansion, irrigation and water use, compared with what this project has already built (T01 to T45). This file contains no thesis prose.

Citation status: every DOI marked [CR] was checked against api.crossref.org on 20 Dec 2026, and title, journal, year and first authors match. Items marked [PRE] are preprints that were read on the publisher page, not peer reviewed. Novelty claims of the form "we found no paper that does X" come from web and Crossref searches only. Before anything goes into a paper they still need a Scopus or Web of Science search (CZU login, still pending from 19 Dec).

---

## 0. The honest starting point

What the project has (from memory and the T-files):
- An open, reproducible Sentinel-2 change pipeline. It is pinned and runs in a container, and both cases reproduce byte for byte (T22, T24).
- Two Alentejo boxes of about 10 km by 10 km each, plus Neves-Corvo and Aljustrel.
- Labels from COS 2018/2025, OSM/Overture orchards, Quintela points and DGT 25 cm orthophotos (T34, T35, T38).
- An annual August series that dates when each orchard patch crosses the threshold (T20, T25).
- Sentinel-1 RTC as an independent check (T42).
- An honest-statistics toolkit: an Olofsson stratified sample design with an estimator verified against the 2014 worked example (T16), block bootstrap with a block-size curve (T15), and a toroidal-shift null.

What the numbers actually say today:
- Pixel F1 against COS is 0.57 (Alqueva) and 0.68 (box 2). A tuned single threshold raises held-out F1 to about 0.73 (T36), but then 53% of vineyards get flagged.
- Young orchards are mostly missed. S1 does not recover them (T42).
- The threshold depends on the scene dates. Plausible August/September dates move the increase area between 1,722 and 2,753 ha at a fixed threshold, and between 5 and 3,055 ha when the control pair also changes (T41).
- BSI does not detect mining expansion. This is a negative transfer result (T44).
- The T16 accuracy sample of 350 points is still unlabelled, so no design-based accuracy exists yet.

Two consequences come before anything else:
1. **"About 0.92 accuracy" is not supported by any result so far.** Overall accuracy on a stratified sample could well land near 0.9, because most of the area is no-change and easy. But that would be a different metric from the F1 values above, and it would have to be reported next to user's and producer's accuracy for the change classes. Choosing whichever metric happens to reach 0.92 is exactly what reviewers at top journals check for.
2. **A p-value of 0.0001 is not a quality target.** With a million pixels, almost any comparison gives p below 0.0001, so a tiny p says nothing about whether the map is right. Spatial nulls (T07, toroidal shift) give honest p-values, and those are what to report, whatever value comes out. The project's stated stance (no pixel p-values) remains correct.

---

## 1. Ranked open problems

### P1. Irrigated tree-crop expansion is a blind spot in global 10 m irrigation maps (best fit to the project)

**The gap, with evidence**
- ESA WorldCereal produces a global 10 m *active irrigation* product, but it covers **temporary crops only, not perennial crops**. The authors had too little reference data to validate it quantitatively, and its global irrigated area is about 35% below the statistical datasets. Van Tricht et al. 2023, ESSD 15:5491, doi:10.5194/essd-15-5491-2023 [CR].
- The headline Nature Water result that half of 21st-century irrigation expansion happened in water-stressed regions is built from **statistics downscaled to 5 arcmin**, not from satellite detection. It measures *equipped* area rather than area actually irrigated. Its agreement with remote-sensing products was about 0.56 to 0.58 for China and India, and the authors call for data on actual irrigation. Mehta et al. 2024, Nature Water 2:254-261, doi:10.1038/s44221-024-00206-9 [CR].
- A 2026 global tree-crop map built on satellite embeddings reports European tree crops as the hardest case, with producer's accuracy of about 45 to 66%. It covers a single year (2020) and says nothing about irrigation. Paluba et al., GEM-Forest, ESSD preprint essd-2026-495 [PRE].
- Copernicus HRL Croplands maps olives, fruit and nuts yearly at 10 m, but only for 2017 to 2023 and only in Europe, with no irrigation layer. At level 1 the accuracy for permanent crops against LUCAS is 63 to 67%, below the 80% target (HRL Croplands Product User Manual v2, land.copernicus.eu).
- Tree-crop mapping is now done at continental scale with deep learning on S1+S2 by large teams. One example is a 10 m map of South America, linked to deforestation, which does not address irrigation or dry regions. Jiang et al. 2026, arXiv:2602.17372 [PRE]. Fagan et al. 2022 (Nature Sustainability, doi:10.1038/s41893-022-00904-w [CR]) mapped tropical plantations only.
- Irrigation is "the largest direct human intervention in the terrestrial water cycle", but satellite estimates of irrigation water use still sit at 0.25 degrees and depend on static irrigated-area maps (GMIA about 2005, LGRIP30 2015). Laluet et al. 2026, ESSD 18:4833, doi:10.5194/essd-18-4833-2026 [CR]. See also McDermid et al. 2023, Nat Rev Earth Environ 4:435, doi:10.1038/s43017-023-00438-5 [CR].

The gap in one sentence: no open, validated, multi-year 10 m method yet says where and when new **irrigated tree crops** appear in dry regions. That kind of expansion is what drives new water demand in Alqueva, Andalusia, Murcia, the Central Valley, central Chile and Morocco.

**The leap that would count.** A dry-season-greenness detector, defined in advance and transferred without local labels, that flags *new, sustained, irrigated woody cover*. It would combine a summer NDVI rise held for two or more years (the T39 P2 rule already does this and held up in box 2), an S1 structure check (T42), and the existing water and annual-crop exclusions. It would be frozen in Alentejo and then run unchanged in at least four other dry regions on at least two continents. Each region gets a design-based estimate of accuracy and area.

**What would have to be shown**
- The rule is fixed before the other regions are seen (pre-registration, which the project already practises, as in T36, T39 and T42).
- Every region has an Olofsson sample with user's and producer's accuracy for the class "new irrigated tree crop". Aim for UA of at least 0.85 and an honestly reported PA.
- Area estimates with CIs that agree with independent statistics: EDIA in Portugal, ESYRCE in Spain, USDA in California.
- The known failure modes are dealt with: vineyards (T36), young orchards (T36, T42), and annual-crop rotation showing up as decrease (T37, T38).
- A plain statement of where the method fails, for example rainfed olives and humid regions.

**Data and compute**
- S2 L2A COGs are public on AWS (already used). S1 RTC is on Planetary Computer (host already allowed).
- Reference labels: COS and OSM (Portugal); SIGPAC and EuroCrops for Spain (Schneider et al. 2023, Sci Data, doi:10.1038/s41597-023-02517-0 [CR]); the USDA Cropland Data Layer for California, which maps almonds, pistachios and so on annually. Whether CDL can be read through the Planetary Computer data API still needs checking.
- About 300 to 600 labelled sample points per region from orthophotos or high-resolution imagery, so 1,500 to 3,000 points in total. **That labelling effort is the real bottleneck, not compute.**
- Compute: one 10 km box takes about 15 s per run. Five regions of about 50 km by 50 km each come to a few hundred core-hours, which is feasible on Planetary Computer or AWS. A continental map is a different project.

**Honest chance**
- Nature Water or Nature Sustainability: below 5%. Those journals want a global or continental *finding*, such as "X Mha of new irrigated orchards, mostly in stressed basins", produced by a well-resourced team.
- RSE, ESSD, or Environmental Research Letters, with five validated regions and an open tool: about 30 to 40%, if the labelling gets done.
- For the current bachelor thesis: the Alentejo part plus one transfer region (box 2 already exists) is realistic. Everything beyond that is follow-up work.

---

### P2. From "new orchard" to "new water": field-scale water demand by planting year

**The gap, with evidence**
- Field-scale ET has been used to price water savings in California (Boser et al. 2024, Nat Commun 15:2366, doi:10.1038/s41467-024-46031-2 [CR]). OpenET, the model ensemble used there, has known biases over orchards and vineyards.
- An evaluation of six global ET products over irrigated land found that most of them miss irrigation, with ERA5-Land and GLEAM the weakest, and that none of them models irrigation explicitly. Laluet et al. 2025, egusphere-2025-5716 [PRE].
- Groundwater is declining fast in many aquifers worldwide, especially in dry farmed regions. Jasechko et al. 2024, Nature 625:715, doi:10.1038/s41586-023-06879-8 [CR].
- We found no paper that ties *planting year*, detected from an annual satellite series, to *added consumptive use by orchard age* in a Mediterranean surface-water scheme. A Scopus check is still needed.

**The project's asset.** T20 already gives the first year above threshold for each patch (67% of increase area had crossed by 2021). Landsat thermal on Planetary Computer is reachable (landsateuwest allowed). EDIA publishes yearly water deliveries and permanent-crop area (T27; context use only so far).

**What would have to be shown.** ET over each orchard age class, from a thermal-based model or the SSEBop approach, with the ET of comparable rainfed land subtracted. It would then need to be checked against EDIA's delivered volumes per perimeter, or against flux-tower data if any exist in Alentejo.

**Data and compute.** Landsat 8/9 thermal 2018 to 2025 (about 16-day revisit, 100 m thermal, so only patches of several hectares are usable), ERA5 meteorology, and EDIA reports. Compute is small. The hard part is **validation data**: per-block delivery records would probably have to come from EDIA directly.

**Honest chance.** Agricultural Water Management or HESS: about 20 to 30%. Nature Water: well below 5% unless it scales to several basins. The value is that it turns a land-cover map into a water number, which is what the stated framing ("orchard expansion and water use in dry regions") needs.

---

### P3. A transparent accuracy-and-uncertainty recipe for small-team change maps

**The gap, with evidence**
- The design-based standard exists and is mature: Olofsson et al. 2014, RSE 148:42, doi:10.1016/j.rse.2014.02.015 [CR]; Stehman and Foody 2019, RSE, doi:10.1016/j.rse.2019.05.018 [CR]; and an updated CEOS LPV land cover protocol (Nov 2025, v1.1).
- The spatial validation debate is still open. Meyer and Pebesma 2022 (Nat Commun, doi:10.1038/s41467-022-29838-9 [CR]) argue for spatial CV and area-of-applicability checks. Wadoux et al. 2021 (Ecol Model, doi:10.1016/j.ecolmodel.2021.109692 [CR]) argue that spatial CV is the wrong tool and that probability sampling is the right one.
- Prediction-powered inference was published in *Science* (Angelopoulos et al. 2023, doi:10.1126/science.adi6000 [CR]), with a deforestation example. A follow-up applies it to regression from remote-sensing maps and treats area estimation only in appendices (Lu et al., arXiv:2407.13659 [PRE]).
- Conformal prediction for land-cover uncertainty also exists already (e.g. par.nsf.gov/biblio/10504965).

**Candid verdict on novelty.** The pieces are not new. PPI for a mean is close to the difference and model-assisted estimators that survey statisticians have used for decades. The possible contribution is an **end-to-end, open, tested recipe**: threshold chosen from a no-change control, block-size curve, spatial null, Olofsson sample, and a PPI-style estimator that uses the ML map to narrow the CIs. It would be shown on one real change map, with the effective-sample-size gain reported. That is useful and citable. It is **not** "a standard everyone will use because we invented it". CEOS, FAO and the Olofsson group already set that standard.

**What would have to be shown.** The T16 sample labelled. Then a comparison of the CI width from Olofsson alone with the CI width from a model-assisted or PPI estimator on the same points, plus a demonstration that the spatial null and the block bootstrap change conclusions compared with naive pixel statistics. The project already has most of the code.

**Honest chance.** A methods note in RSE or IJAEOG: about 25%. As a thesis chapter it is very strong, because it is the most defensible thing in the project. Becoming a new standard: very low.

---

### P4. Reliable change thresholds without labels (the control-pair idea)

**The gap.** Most change maps still choose thresholds by hand or with Otsu-type rules. A threshold calibrated on a same-season no-change pair, with a stated false-alarm rate, is appealing because it needs no labels.

**Candid verdict.** The project's own tests argue against claiming this as a breakthrough:
- In the block bootstrap, the p99 threshold ranges from 0.18 to 0.46 (T15).
- One 1 km block holds 48% of the control flags (T05).
- Shifting the dates moves the result by thousands of hectares (T41).

The idea would first have to be made stable, for example by pooling several control pairs or using a fine threshold grid (T31), and then shown to work across regions. As it stands it is a **documented limitation** with an interesting diagnosis, which is publishable as part of P1 or P3 but not on its own at a high level.

**Honest chance as a standalone high-impact paper: below 5%.**

---

## 2. What is out of reach, and why

- **A "label-free global detector that becomes standard everywhere".** The field has moved to foundation-model embeddings and continent-scale deep learning built by large teams with big compute and global reference sets: AlphaEarth Foundations (arXiv:2507.22291 [PRE]), GEM-Forest (built on AlphaEarth), Google's South America tree-crop map, and GACED30 (global 30 m cropland 2000 to 2024, essd-2025-838 [PRE]). A single-student NDVI-differencing pipeline validated in two 10 km boxes cannot compete head-on in the next months. Even the embedding approach is not a cure-all: an independent audit found that annual-embedding change tracks mapped impacts but does not consistently beat a task-specific Sentinel-2 index baseline (Kamran et al., NeurIPS 2026, neurips.cc/virtual/2026/157096). That result supports the project's choice of transparent indices and is worth citing.
- **Science-level claims from the current results.** Science and Nature publish a finding of global consequence, such as Mehta 2024 or Jasechko 2024, or a method with demonstrated reach across many domains, such as PPI. The current evidence is two Alentejo boxes, F1 of about 0.57 to 0.73, and an unlabelled accuracy sample. Promising "revolutionary" before the sample is labelled would hurt credibility with any reviewer.
- **Mining expansion with BSI.** T44 shows the index does not detect it. Report this as a negative result, and do not pursue it as a headline.

---

## 3. Recommended path (Claude's choice, since uE asked Claude to choose)

1. **Now (thesis and first paper):** label the T16 sample (350 points, about one or two days of orthophoto work) and the T35 sheet. That single step turns every number into a defensible, design-based estimate, and it decides whether "about 0.9 accuracy" is honest. Add the P3 recipe as the methods core.
2. **First journal paper (realistic target RSE, IJAEOG or ERL):** the P1 detector frozen in Alentejo and transferred unchanged to box 2 and one region outside Portugal, preferably California with CDL labels or Andalusia with SIGPAC. Report design-based accuracy, area CIs and the failure modes.
3. **Stretch (Nature Water level, only if steps 1 and 2 hold):** scale P1 to five or more dry regions and add P2's water numbers. That is a multi-person, roughly one-year effort and would need a co-author group with labelling capacity.

Chance summary (honest, rough):

| Problem | Top-tier (Science / Nature family) | Strong field journal | Needs most |
|---|---:|---:|---|
| P1 irrigated tree-crop detector | <5% | 30-40% | labelled samples in 4+ regions |
| P2 water by planting year | <5% | 20-30% | EDIA delivery data / validation |
| P3 uncertainty recipe | ~0% | ~25% | T16 labels |
| P4 label-free threshold | <5% | as part of P1/P3 | stability fix |

## Sources (all accessed 20 Dec 2026)
- Mehta et al. 2024, Nature Water: https://doi.org/10.1038/s44221-024-00206-9
- Van Tricht et al. 2023, WorldCereal, ESSD: https://doi.org/10.5194/essd-15-5491-2023
- Laluet et al. 2026, ESSD: https://doi.org/10.5194/essd-18-4833-2026
- Laluet et al. 2025, EGUsphere preprint: https://egusphere.copernicus.org/preprints/2025/egusphere-2025-5716/
- McDermid et al. 2023, Nat Rev Earth Environ: https://doi.org/10.1038/s43017-023-00438-5
- Jasechko et al. 2024, Nature: https://doi.org/10.1038/s41586-023-06879-8
- Boser et al. 2024, Nat Commun: https://doi.org/10.1038/s41467-024-46031-2
- Fagan et al. 2022, Nature Sustainability: https://doi.org/10.1038/s41893-022-00904-w
- Potapov et al. 2021, Nature Food (cropland expansion, sample-based areas): https://doi.org/10.1038/s43016-021-00429-z
- Du et al. 2022, Sci Data (plantation planting years): https://doi.org/10.1038/s41597-022-01260-2
- Paluba et al. 2026, GEM-Forest preprint: https://essd.copernicus.org/preprints/essd-2026-495/
- Liao et al. 2026, GACED30 preprint: https://essd.copernicus.org/preprints/essd-2025-838/
- Jiang et al. 2026, tree crops South America: https://arxiv.org/abs/2602.17372
- AlphaEarth Foundations: https://arxiv.org/abs/2507.22291
- Kamran et al. 2026, embedding audit: https://neurips.cc/virtual/2026/157096
- HRL Croplands PUM v2: https://library.land.copernicus.eu/products/High_Resolution_Layer_Croplands_2017-present_PUM_v2.html
- Schneider et al. 2023, EuroCrops: https://doi.org/10.1038/s41597-023-02517-0
- Martínez-Ruedas et al. 2025, olive planting systems with S2: https://doi.org/10.1016/j.compag.2025.110311
- Olofsson et al. 2014, RSE: https://doi.org/10.1016/j.rse.2014.02.015
- Stehman & Foody 2019, RSE: https://doi.org/10.1016/j.rse.2019.05.018
- Meyer & Pebesma 2022, Nat Commun: https://doi.org/10.1038/s41467-022-29838-9
- Wadoux et al. 2021, Ecol Model: https://doi.org/10.1016/j.ecolmodel.2021.109692
- Angelopoulos et al. 2023, Science: https://doi.org/10.1126/science.adi6000
- Lu et al., PPI for remote-sensing maps: https://arxiv.org/abs/2407.13659
