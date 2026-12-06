# TOP-LEAF-N: leaf N papers, ranked by reported metric and caveat

Facts only. Values are as each paper wrote them, with page numbers from the PDF text. Review values are cited results, not the review's own. Haiku extraction plus a verbatim spot-check; see SPOTCHECK.md.

Target for the goal: r ≥ 0.8 for almond leaf N with Sentinel-2. Almost all values below are r², not r. Converting r² to r is not done here.

## Ranked rows

| # | Paper (file) | Crop | Sensor / resolution | Target | n | Validation | Metric and value (page) | Caveat |
|---|---|---|---|---|---|---|---|---|
| 1 | Wang 2024, almond orchard leaf N (B_Wang2024monitoring) | almond | Sentinel-2 bands resampled to 10 m; airborne hyperspectral at 0.4 m | leaf N concentration (%) | 15 plots (4 trees, 100 leaves each; one orchard) (p3) | LOOCV (p4) | Sentinel-2 model 2020: r² 0.79, RMSE 0.08% (p5); 2021: r² 0.72, RMSE 0.12% (p5); two-year combined: r² 0.82, RMSE 0.09% (p5); airborne: r² 0.91, RMSE 0.05% (p5) | Small n (15 plots in one orchard). LOOCV only. Sentinel-2 values are the closest match to the goal |
| 2 | Li 2025, canopy N content, apple (B_Li2025nitrogen) | apple (Red Fuji) | simulated Landsat-8, Sentinel-2 and GF-6 bands from ASD spectra | canopy leaf N content (mg/g) | 100 | random hold-out per phenological period (60/40) | average r² 0.81, RMSE 0.15 for training sets (p1); average r² 0.61, RMSE 0.23 for validation sets (p1) | The 0.81 is a training value. Validation is 0.61. Simulated satellite bands, not real imagery |
| 3 | Almond canopy N, hyperspectral drone (s11119-024-10207-z) | almond | Pika L hyperspectral camera, drone at 100 m AGL; Planet used only for NDVI stratification | canopy leaf N (%, Kjeldahl) | 107 trees | repeated 20-fold CV (50 repeats) | elastic-net r² 0.250, lasso r² 0.249 (p15) | Best model r² is 0.25. This is the most direct almond evidence and it is weak. Drone, not satellite |
| 4 | Camino 2018, wheat N from airborne SIF (B_Camino2018improved) | wheat | airborne VNIR-SWIR hyperspectral, 0.2 m | leaf N (Kjeldahl) | see extraction | LOOCV | r² 0.77 with SIF (p8); r² LOOCV 0.92 cited in spot-check (see SPOTCHECK.md) | Airborne, not satellite. Not almond |
| 5 | Feret 2021, PROSPECT-PRO leaf protein (B_Feret2021prospect) | none (leaf spectra) | laboratory spectrometry, LOPEX | leaf protein (N-containing) | 115 | independent LOPEX subset | validation r² 0.75 and 0.62 (p2); NRMSE 17.3% and 24% (p2) | Lab leaf-level, protein not N %. Method source, not a field result |
| 6 | Barnes 2000, cotton N and water stress (B_new_Barnes2000coincident) | cotton | ground multispectral radiometer, plot scale | total N (plot means) | plot-level | none | r² 0.95 (p12) | Plot averages, one season, no independent validation |
| 7 | Yu 2025, UAV hyperspectral N review (B_Yu2025uav) | multiple (review) | UAV hyperspectral | leaf N and related | review of 105 papers | none stated | r² 0.95 and 0.89 (p6) are cited from other studies | Review values, not a result of this review |
| 8 | Berger 2020, crop N review (B_Berger2020crop) | multiple (review) | imaging spectroscopy | leaf N (N%) | review of 125 studies | not applicable | r² 0.69 (p11) for the 1510 nm index | Cited value from another study. Page number estimated (guess_fields) |

## Not in the table

- Benjamini 1995 is locked: the Wiley download is blocked for Eren. Recorded here per the coordinator note.
- Quintela, Campagnolo and Figueira 2025 (doi 10.3390/rs17243979) and Chakhar et al. are not among the 108 extracted texts. Their figures could not be checked from the laptop PDFs. Status: can't find.

## Summary for the goal

- Closest to r ≥ 0.8 for almond: Wang 2024 (Sentinel-2, r² 0.79 and 0.82, n = 15 plots in one orchard, LOOCV only). DOI 10.17660/ActaHortic.2024.1395.20, checked on PDF p1.
- Strongest almond evidence in the set: r² 0.25, drone, n = 107 (s11119-024-10207-z). This is well below 0.8.
- No paper in the set reports an independent-year or spatial validation for almond Sentinel-2 leaf N.
