# Programme D: full-text reading notes

Literature-review support only. Method of reading as in [E-fulltext-notes.md](E-fulltext-notes.md): automated read of open publisher HTML on 5 December 2026; spot-check numbers against the PDF before citing.

---

## D1. Chakhar et al. (2024), irrigated vs rain-fed orchards, Albacete

*Irrigation detection using Sentinel-1 and Sentinel-2 time series on fruit tree orchards.* Remote Sensing 16, 458. [doi:10.3390/rs16030458](https://doi.org/10.3390/rs16030458). Key `Chakhar2024irrigation`.

- Site: Fuente Álamo, Albacete, Spain, about 133 km², semi-arid (§2.1).
- Period: June–September 2020; the paper writes the end date as "31 September" (§2.3).
- Data: Sentinel-1 VV and VH and Sentinel-2 NDVI, parcel means, about weekly; obtained through the Sentinel Hub API (§2.3).
- Labels: 7,297 orchards from SIGPAC irrigation codes. The authors note SIGPAC reflects connection to the network and was not all field-checked (§2.2, §4).
- Model: linear SVM, 70/30 split. **The split type (random or spatial) is not stated** (§2.5).
- Reported: overall accuracy 88.4 % (§3.3). VH most important, then VV, NDVI least (§3.2).
- **Check:** the four confusion-matrix counts in the text (1,854; 31; 249; 98) give 87.5 %, not 88.4 %. Of 347 irrigated test parcels, 249 were called rain-fed. Irrigated recall is therefore about 28 % by these counts. Confirm against Table 2.
- Sentinel-1 change rule: ΔVV between dates ≥ +0.5 dB → high irrigation probability (§2.6). Used to argue that 14 parcels declared rain-fed were irrigated.
- Authors' limits: low water rights (about 1,000 m³/ha) give weak signals; drip irrigation is hard to see in radar; slopes of 17–52 % on flagged plots were not terrain-corrected (§4–5).
- Data: "contained within the article"; no code.

**Relevance:** the closest Iberian study to D-04/D-07. The low irrigated recall is a caution: drip-irrigated orchards are hard to separate from rain-fed ones with these features.

---

## D2. Gutiérrez-Cabrera, Tarquis & Borondo (2025), irrigated olive, Córdoba

*A machine learning approach to generate high-resolution maps of irrigated olive groves.* Land 14, 1001. [doi:10.3390/land14051001](https://doi.org/10.3390/land14051001). Key `GutierrezCabrera2025machine`.

- Sites: Santaella and Villanueva de Córdoba, Andalusia (§2.1).
- Sentinel-2 SR harmonized in Google Earth Engine, scenes < 30 % cloud, weekly maximum NDVI, 2017–2024 (seven seasons) (§2.2.2).
- Labels: 1,155 irrigated and 1,284 rain-fed parcels from the Spanish cadastre, **assumed constant over 2017–2024** (§2.2.1, Table 1).
- Models: k-NN with dynamic time warping (with and without a Sakoe–Chiba band) and XGBoost on NDVI plus derivatives; 70/30 split; split type not stated; hyperparameters not reported (§2.3).
- Reported (seven seasons, Table 2): accuracy 0.72 (k-NN-DTW), 0.76 (with band), 0.80 (XGBoost). Single seasons: XGBoost 0.69–0.75 (§3.2.3).
- XGBoost reached its plateau after about three seasons (Fig. 6). March and August were the most informative months (§3.3).
- Data: "included in the article"; no code.

**Relevance:** sets an expectation for D-07: one season of Sentinel-2 NDVI gives about 70–75 % irrigated/rain-fed accuracy for olive; several seasons help. Labels that are fixed over eight years are a weakness the thesis can avoid by stating label dates.

---

## Summary table for programme D

| Paper | Crop | Region | Sensors | Labels | Split stated? | Headline | Code/data |
|---|---|---|---|---|---|---|---|
| Chakhar 2024 | fruit trees | Albacete, ES | S1 + S2 | SIGPAC codes, 7,297 parcels | no | OA 88.4 % (87.5 % from counts) | none |
| Gutiérrez-Cabrera 2025 | olive | Córdoba, ES | S2 | Cadastre, 2,439 parcels | no | acc. 0.80 (7 seasons) | none |
| Quintela 2025 (see E1) | permanent crops | Alqueva, PT | S1 + S2 | IFAP SIP, photo-interpreted | no | OA 0.91 | data CC BY 4.0 |

None of the three reports a spatially separated test set.
