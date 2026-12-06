# Status of the 138 research-plan tasks (literature view)

Prepared 5 December 2026. Covers every task in [ledger.json](../ledger.json): 45 programme tasks (A–E) and 93 workstream tasks (W-A to W-G). The status says what the **literature** work has delivered. It does not mark any experiment, result or private task as done. `ledger.json` itself still says "queued" for all 138; it was not edited, because the site embeds its own copy.

## Counts

| Status | Tasks |
|---|---|
| Literature part done | 45 |
| Partly done | 21 |
| Literature still to do | 0 |
| Blocked on data or experiments | 12 |
| Eren's own task (private, learning or outward action) | 22 |
| Not a literature task | 38 |
| **Total** | **138** |

Under the CZU rule (Directive 7/2026, Art. 6), only the first three rows are work an AI may do here. The rest need data, Eren, or an AI use the supervisor's assignment allows.

## All tasks

| ID | Task | Status | Evidence or next step |
|---|---|---|---|
| A-01 | Soil organic carbon and organic matter | Partly done | Literature: A list §3, notes A1, P07–P11, P19. Empirical fit needs permitted lab data. |
| A-02 | Clay, sand and silt fractions | Partly done | Literature: A list §3 (texture), P07 and P09 results. Empirical: needs labels. |
| A-03 | Soil pH and electrical conductivity | Partly done | Literature: A list §4 (spectral basis is indirect). Empirical: needs labels. |
| A-04 | Nitrogen, phosphorus and potassium | Partly done | Literature: A list §4. LUCAS has N, P, K (W-D-02 note). Empirical: needs access. |
| A-05 | Moisture, bulk density and carbonates | Partly done | Literature: Lobell2002moisture, A list §2. Empirical open. |
| A-06 | Bare-soil detection and multitemporal composites | Literature part done | A list §2 (Diek, Rogge, Demattê, Dvorakova); Broeg thresholds in notes A1. |
| A-07 | Soil spectroscopy and laboratory measurement methods | Literature part done | A list §4 (Viscarra Rossel, Ben-Dor, Gholizadeh). |
| A-08 | Terrain, climate and land-management covariates | Literature part done | A list §1 (McBratney scorpan); Broeg covariates in notes A1. |
| A-09 | Spatial validation, uncertainty and prediction limits | Literature part done | A list §5; notes A1 (25–30-year detection limit); W-D-03 note on SoilGrids validation. |
| B-01 | Reproduce Wang's published experimental methodology | Partly done | P01, P02, P03 read in full (notes B1–B4). Replication needs data. |
| B-02 | Leaf chlorophyll and nitrogen relationships | Literature part done | B list §2 (PROSPECT-D/PRO, Gitelson, Clevers, Berger); Verrelst2026retrieval. |
| B-03 | Solar-induced fluorescence and photosynthesis | Literature part done | B list §3 (Mohammed, Camino); VishwanathHarish2026impact. Sentinel-2 cannot measure SIF. |
| B-04 | Leaf-level versus canopy-level nitrogen | Partly done | Literature: P05, P17 (notes B5), P18 (notes B6), Yu2025uav. P05 full text still to read. |
| B-05 | Rootstock comparison with permitted data | Literature part done | Bellvert2021remote: 10 rootstocks compared with airborne thermal/multispectral (W note). |
| B-06 | Irrigation, water stress and seasonal confounders | Literature part done | B list §5 (Gonzalez-Dugo 2012, 2019); SanchezVirosta2025remote. |
| B-07 | Almond phenology and sampling dates | Partly done | Notes B7–B8: sampling dates in the Wang and California papers; Doll 2021 (abstract) on Portuguese planting. 6 Dec: INIAV almond manual read (notes NEW-2026-12-06: stage sequence, early- vs late-flowering groups, Alentejo second-largest region), but it has no dated calendar. Still no Alentejo calendar. Next: COTHN reports or Doll 2021 full text (locked, ISHS). |
| B-08 | Independent aerial-image comparisons | Partly done | Literature: P02 airborne vs Sentinel-2 comparison (notes B1); Wang 2024 Acta Hort. full text (notes NEW-2026-12-06: almond leaf N, 40 cm airborne vs 10 m, r² 0.72–0.79 and 0.50–0.71). Portuguese aerial data: none. |
| B-09 | Australian-to-Portuguese model transferability | Literature part done | Notes B1: Wang orchard is in Victoria, Australia; no transfer study exists (GAP-ANALYSIS G7). |
| C-01 | Review Sentinel-5P research direction | Literature part done | C list §1 (Veefkind): Sentinel-5P is atmospheric; no agricultural SR use found. |
| C-02 | Compare Sentinel-5P and Sentinel-2 instruments | Literature part done | C list §1 (Drusch vs Veefkind). |
| C-03 | Implement conventional interpolation baselines | Blocked on data or experiments | Literature: Brodu2017super as classical baseline. Implementation is outside this literature task. |
| C-04 | Investigate DSen2 and SEN2SR | Partly done | DSen2 and SEN2SR annotated; SEN2SR full text not yet found. |
| C-05 | Evaluate SEN2NAIP and related datasets | Partly done | SEN2NAIP annotated (US only); OpenSR-test datasets noted (notes C2). 6 Dec: SEN2VENµS read (29 sites, 132,955 patches, 5 m targets; notes NEW-2026-12-06); licence still to check. |
| C-06 | Investigate CNNs, GANs, transformers and diffusion models | Literature part done | C list §3 (SRCNN, EDSR, SRGAN, ESRGAN, SwinIR, SR3); notes C1 compares transformer vs diffusion. |
| C-07 | Measure spectral fidelity and artificial-detail risks | Literature part done | C list §4, notes C2 (OpenSR-test hallucination metrics), Blau2018perception. |
| C-08 | Validate against independent high-resolution imagery | Blocked on data or experiments | Needs same-day Portuguese orthophoto pairs; licence check on DGT orthophotos. |
| C-09 | Test whether enhanced imagery improves downstream predictions | Partly done | Literature: notes C1 (only downstream test found, +1–3 F1). Own test needs data. |
| D-01 | Satellite, aerial and ground-sensor fusion | Literature part done | D list §1–2 (Schmitt, Ghamisi, Veloso, Inglada); notes D1–D2. |
| D-02 | Authorized weather and soil measurements | Blocked on data or experiments | Needs authorized farm weather/soil data. Public: ERA5, ISMN (D list §4). |
| D-03 | Authorized laboratory observations | Blocked on data or experiments | Needs authorized lab observations. |
| D-04 | Authorized historical irrigation records | Blocked on data or experiments | Needs authorized irrigation records. Literature: notes D1–D2 on irrigation detection. |
| D-05 | Temporal synchronization and spatial alignment | Literature part done | D list §3 (STARFM, ESTARFM, HLS). |
| D-06 | Missing-data handling and sensor reliability | Literature part done | Decorte2024missing: 12 imputation methods on 1,500 IoT sensors (W note). |
| D-07 | Water stress and crop-condition monitoring | Literature part done | D list §4, notes D1–D2, B list §5. |
| D-08 | Interoperable APIs and data schemas | Literature part done | D list §5 (FAIR, Earth Engine, Dynamic World). |
| D-09 | Operational value and cost-benefit analysis | Partly done | Comincioli2025towards: sensor-based irrigation CBA in Spain (ratio 2.71). No satellite-monitoring CBA found. |
| E-01 | Reproduce existing Portuguese case studies | Not a literature task | Case-study reruns are pipeline work, not literature. |
| E-02 | Alqueva orchard expansion | Literature part done | Notes E1 (Quintela), E4 (Morgado full text, Murteira); GAP-ANALYSIS G1. |
| E-03 | Neves-Corvo mining-area changes | Literature part done | Notes E2, E3, E5: no Neves-Corvo remote-sensing study found; GAP-ANALYSIS G2. |
| E-04 | Sentinel-1 and Sentinel-2 complementary observations | Literature part done | E list §3 (Reiche RADD), D list §2. |
| E-05 | Landsat historical observations | Literature part done | E list §3 (Woodcock, Wulder), Claverie HLS. |
| E-06 | Statistical and machine-learning anomaly detection | Literature part done | E list §2 (Chandola, Liu, Benjamini). |
| E-07 | Change-point and multitemporal analysis | Literature part done | E list §2 (BFAST, LandTrendr, CCDC, PELT); Louro 2024 CCDC Portugal (notes E5). |
| E-08 | Independent reference-map validation | Literature part done | E list §4 (Olofsson, Stehman, Foody); GAP-ANALYSIS G4. |
| E-09 | False positives, uncertainty and model transferability | Literature part done | A list §5 (Roberts, Ploton, Wadoux, Meyer); GAP-ANALYSIS G3–G4. |
| W-A-01 | Verify all 16 initial reading resources | Literature part done | All P-list DOIs Crossref-checked; corrections table in README. |
| W-A-02 | Read the original 2024 paper in full | Literature part done | Notes B1: P02 (2024) read in full; RMSE swap confirmed. |
| W-A-03 | Read and compare both other Wang publications | Literature part done | P01 and P03 read in full via CZU access, 6 Dec 2026; comparison table in notes B4. |
| W-A-04 | Audit tables, equations, figures and numerical inconsistencies | Partly done | Inconsistencies logged for P02, Quintela, Chakhar, Navarro, Nogueira, Broeg (notes). P01/P03 tables still to audit. |
| W-A-05 | Investigate all backward citations | Literature part done | Notes B-citation-network: backward edges P02→P01, P03→P01 via OpenAlex. |
| W-A-06 | Investigate forward-citing publications | Literature part done | Notes B-citation-network: 42 papers citing P01, 9 citing P03. |
| W-A-07 | Verify competing papers and methodological alternatives | Literature part done | California almond series (P17, P18), Iberian orchard papers (notes D), A–E lists. |
| W-A-08 | Document researchers' methodological choices; distinguish evidence from inference | Literature part done | Notes A–E record each paper's design choices and stated limits. |
| W-A-09 | Find negative results and contradictory evidence | Literature part done | Negative results: Broeg decade-scale change; Mühlhaus diffusion worse than bicubic; Chakhar irrigated recall; Quintela 5 % training. |
| W-A-10 | Build DOI, BibTeX and publication databases | Literature part done | literature.bib (119 entries) and crossref_check.json. |
| W-A-11 | Create a claim-to-source evidence matrix | Literature part done | CLAIM-MATRIX.md: 23 claims with source, locator, basis and limit, plus CL01–CL09 in ledger.json. |
| W-A-12 | Implement interactive citation network | Not a literature task | Interactive web feature (W-E), not literature. |
| W-B-01 | Master descriptive statistics and probability | Eren's own task (private, learning or outward action) | Learning task for Eren. Reading: A list §5, E list §2 and §4. |
| W-B-02 | Understand Pearson r, squared correlation and predictive R² | Eren's own task (private, learning or outward action) | Learning task. Reading: Wadoux2021spatial, Roberts2017cross. |
| W-B-03 | Understand RMSE, MAE, nRMSE, bias and uncertainty | Eren's own task (private, learning or outward action) | Learning task. P09 note: RPD is SD/RMSE, not R². |
| W-B-04 | Implement independent R and Python examples | Not a literature task | Code examples; outside literature scope. |
| W-B-05 | Study multivariate statistics, feature selection and PCA | Eren's own task (private, learning or outward action) | Learning task. Reading: Wadoux2020machine, Verrelst2015optical. |
| W-B-06 | Study regression, machine learning and neural networks | Eren's own task (private, learning or outward action) | Learning task. Reading: C list §3, Wadoux2020machine. |
| W-B-07 | Study radiative transfer and physical simulations | Eren's own task (private, learning or outward action) | Learning task. Reading: Feret2017prospect, Feret2021prospect, notes B1 (FluSAIL). |
| W-B-08 | Study plant physiology and soil chemistry | Eren's own task (private, learning or outward action) | Learning task. Reading: Berger2020crop, ViscarraRossel2016global. |
| W-B-09 | Study spectral bands and remote-sensing physics | Eren's own task (private, learning or outward action) | Learning task. Reading: Drusch2012sentinel, Torres2012gmes. |
| W-B-10 | Study grouped, nested, spatial and temporal validation | Eren's own task (private, learning or outward action) | Learning task. Reading: Roberts, Ploton, Wadoux 2021, Meyer & Pebesma. |
| W-B-11 | Implement interactive learning modules | Not a literature task | Interactive module; outside literature scope. |
| W-B-12 | Prepare self-testing questions and verbal explanations | Eren's own task (private, learning or outward action) | Eren's own preparation. |
| W-C-01 | Review existing introduction reply | Eren's own task (private, learning or outward action) | Private correspondence. |
| W-C-02 | Review short personal invitation privately | Eren's own task (private, learning or outward action) | Private correspondence. |
| W-C-03 | Investigate introduced researcher's available publications | Partly done | P19 author publications listed in SOIL-EVIDENCE-FOLLOWUP and W note. A full publication list is still to compile. |
| W-C-04 | Prepare all 12 research discussion questions | Eren's own task (private, learning or outward action) | Discussion questions are private preparation. |
| W-C-05 | Audit Linux execution package | Not a literature task | Linux package audit; engineering task. |
| W-C-06 | Track collaboration/data-access correspondence privately | Eren's own task (private, learning or outward action) | Private correspondence. |
| W-C-07 | Prepare MED outreach draft privately | Eren's own task (private, learning or outward action) | Private draft; no-send rule. |
| W-C-08 | Prepare Rural Engineering outreach draft privately | Eren's own task (private, learning or outward action) | Private draft; no-send rule. |
| W-C-09 | Prepare LABscape outreach draft privately | Eren's own task (private, learning or outward action) | Private draft; no-send rule. Public facts on LABscape in W note. |
| W-C-10 | Investigate Soil Chair and Montado Living Lab | Literature part done | W note: Soil Chair (MED) and Montado Living Lab (LABscape) public facts. |
| W-C-11 | Identify further suitable research groups | Literature part done | W note: six Portuguese groups found through the literature. |
| W-C-12 | Prepare thesis scope discussion with supervisor | Partly done | GAP-ANALYSIS.md is input for the supervisor discussion. The discussion itself is Eren's. |
| W-D-01 | Audit all alternative datasets and access conditions | Partly done | Licences recorded: LUCAS, Quintela data (CC BY 4.0), Broeg data, OpenSR-test, WoSIS. Others still to check. |
| W-D-02 | Investigate Portugal-specific LUCAS observations | Literature part done | W note: LUCAS 2018 content, 141 Portuguese 20–30 cm points, licence forbids publishing points. |
| W-D-03 | Review WoSIS and SoilGrids independence limitations | Literature part done | W note: SoilGrids trained on WoSIS + LUCAS, so not independent; validation limits. |
| W-D-04 | Prepare soil and leaf measurement data dictionary | Not a literature task | Data dictionary; data-engineering task. |
| W-D-05 | Validate dates, sampling depths, units and locations | Blocked on data or experiments | Needs the data. |
| W-D-06 | Design experiments for all five research programmes | Not a literature task | Experiment design for the thesis method is not an AI task under the CZU rule unless the assignment allows it. Literature inputs are in GAP-ANALYSIS. |
| W-D-07 | Implement simple baseline models | Blocked on data or experiments | Needs data and code work. |
| W-D-08 | Investigate all advanced model families | Literature part done | Model families covered in A, B, C and E lists. |
| W-D-09 | Prepare physical-model simulations | Blocked on data or experiments | Simulation work. |
| W-D-10 | Implement feature-selection and ablation strategies | Blocked on data or experiments | Experiment work. |
| W-D-11 | Prepare spatial and temporal validation splits | Blocked on data or experiments | Experiment work. Literature on split design: A list §5. |
| W-D-12 | Investigate confounders and uncertainties | Literature part done | Confounders from literature: moisture, residue, texture (A); water stress (B); hallucination (C); label errors (D). |
| W-D-13 | Design independent aerial-image validation | Blocked on data or experiments | Needs Portuguese aerial imagery. |
| W-D-14 | Benchmark computation, memory and scalability | Blocked on data or experiments | Benchmark work. |
| W-D-15 | Document negative results and experimental limitations | Partly done | Negative results from the literature recorded (W-A-09). Own experiments: none yet. |
| W-E-01 | Audit and preserve existing HTML pages | Not a literature task | Interactive workspace (web code), not literature. |
| W-E-02 | Consolidate navigation and research modules | Not a literature task | Interactive workspace (web code), not literature. |
| W-E-03 | Build interactive citation and literature explorers | Not a literature task | Interactive workspace (web code), not literature. |
| W-E-04 | Build mathematical and statistical laboratory | Not a literature task | Interactive workspace (web code), not literature. |
| W-E-05 | Build model comparison interface | Not a literature task | Interactive workspace (web code), not literature. |
| W-E-06 | Build satellite and spectral-band comparisons | Not a literature task | Interactive workspace (web code), not literature. |
| W-E-07 | Build soil and plant measurement catalogue | Not a literature task | Interactive workspace (web code), not literature. |
| W-E-08 | Build super-resolution comparison tool | Not a literature task | Interactive workspace (web code), not literature. |
| W-E-09 | Extend interactive maps and temporal visualizations | Not a literature task | Interactive workspace (web code), not literature. |
| W-E-10 | Build dataset and provenance catalogue | Not a literature task | Interactive workspace (web code), not literature. |
| W-E-11 | Implement fully sourced research decision tree | Not a literature task | Interactive workspace (web code), not literature. |
| W-E-12 | Build uncertainty and validation visualizations | Not a literature task | Interactive workspace (web code), not literature. |
| W-E-13 | Test mobile usability, performance and accessibility | Not a literature task | Interactive workspace (web code), not literature. |
| W-E-14 | Prevent publication of private data and synthetic-result confusion | Not a literature task | Interactive workspace (web code), not literature. |
| W-F-01 | Audit thesis PRs 37, 38 and 39 | Not a literature task | Engineering or private operational task, not literature. |
| W-F-02 | Audit private technical PRs and reconcile overlap | Not a literature task | Engineering or private operational task, not literature. |
| W-F-03 | Discover overlooked work in every relevant branch | Not a literature task | Engineering or private operational task, not literature. |
| W-F-04 | Resolve repository inconsistencies and stale documentation | Not a literature task | Engineering or private operational task, not literature. |
| W-F-05 | Run automated tests and CI checks | Not a literature task | Engineering or private operational task, not literature. |
| W-F-06 | Verify actual website deployment | Not a literature task | Engineering or private operational task, not literature. |
| W-F-07 | Reconcile authorized equipment inventories privately | Not a literature task | Engineering or private operational task, not literature. |
| W-F-08 | Prepare API source-to-destination verification | Not a literature task | Engineering or private operational task, not literature. |
| W-F-09 | Audit authorized laboratory records privately | Not a literature task | Engineering or private operational task, not literature. |
| W-F-10 | Audit irrigation mapping and import readiness | Not a literature task | Engineering or private operational task, not literature. |
| W-F-11 | Finalize gateway diagnostic procedures | Not a literature task | Engineering or private operational task, not literature. |
| W-F-12 | Verify battery enclosure assembly and installation requirements | Not a literature task | Engineering or private operational task, not literature. |
| W-F-13 | Review mechanical prototype tolerances | Not a literature task | Engineering or private operational task, not literature. |
| W-F-14 | Audit phenology and authorized farm boundaries | Not a literature task | Engineering or private operational task, not literature. |
| W-F-15 | Investigate remaining workflow and historical software issues | Not a literature task | Engineering or private operational task, not literature. |
| W-F-16 | Review licences, security and reproducibility | Partly done | Licences of reused sources recorded in notes (Quintela code has no licence; data CC BY 4.0; LUCAS restrictions). Repository-wide audit is engineering. |
| W-G-01 | Create concise manager-facing research briefing privately | Eren's own task (private, learning or outward action) | Private manager briefing. |
| W-G-02 | Create detailed scientific literature dossier | Literature part done | This folder: README, five annotated lists, notes, GAP-ANALYSIS. |
| W-G-03 | Create five separate research programme summaries | Literature part done | A–E annotated lists and notes, one per programme. |
| W-G-04 | Prepare academic discussion materials | Partly done | GAP-ANALYSIS and W note support discussion; materials themselves are Eren's. |
| W-G-05 | Prepare reproducible Linux research package | Not a literature task | Engineering. |
| W-G-06 | Prepare research data-access requests | Eren's own task (private, learning or outward action) | Data-access requests are outward actions; need Eren's OK. Facts for LUCAS request in W note. |
| W-G-07 | Prepare thesis supervisor update | Eren's own task (private, learning or outward action) | Supervisor update is Eren's message. Inputs: README and GAP-ANALYSIS. |
| W-G-08 | Create technical project and blocker register privately | Eren's own task (private, learning or outward action) | Private register. |
| W-G-09 | Document evidence, decisions and uncertainties | Literature part done | Basis codes and verification notes on every entry; README method section. |
| W-G-10 | Prepare presentation-ready visuals | Not a literature task | Visuals; not literature. |
| W-G-11 | Rehearse explaining mathematics and conclusions independently | Eren's own task (private, learning or outward action) | Eren's own preparation. |
| W-G-12 | Verify deliverables before marking completed | Partly done | Literature deliverables checked (Crossref, CI). Others not verified here. |
