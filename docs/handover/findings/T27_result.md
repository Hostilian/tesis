# T27_result: EDIA yearly crop statistics vs the T20 crossing curve (Alqueva)

- **Status:** done
- **Label for everything below:** EDIA figures are an **official statistic, context only, not validation**. They cover the whole irrigated perimeter of the Alqueva scheme (EFMA, about 120,000 ha before 2022 and about 130,000 ha from the 2022 edition on, per the yearbooks) and come from farmers' crop declarations. Our box is about 10,246 ha of valid pixels, picked where change happened. The two cannot be compared as rates or areas, only as shapes over time.
- **Files:** `T27_edia_vs_t20.csv` (one row per year 2017-2025), `T27_scripts/t27.py` (builds the CSV from the EDIA values typed in below and `T20_patch_trajectories.csv`).
- **Command:** `python3 -I T27_scripts/t27.py T20_patch_trajectories.csv T27_edia_vs_t20.csv`

## 1. EDIA figures and where they come from [official statistic, context]

Source series: Gráfico 1, "Evolução das áreas de culturas anuais e permanentes (s/ captações diretas)", the yearly chart in each *Anuário Agrícola de Alqueva*. Index page: https://www.edia.pt/pt/o-que-fazemos/apoio-ao-agricultor/anuario-agricola/

| Year | Permanent crops (ha) | Annual crops (ha) | Permanent share | First edition giving this year in the current series |
|---|---|---|---|---|
| 2017 | 42,837 | 19,504 | 68.7 % | 2022 |
| 2018 | 59,172 | 19,504 | 75.2 % | 2022 |
| 2019 | 69,692 | 18,890 | 78.7 % | 2022 |
| 2020 | 79,321 | 18,592 | 81.0 % | 2022 |
| 2021 | 84,305 | 17,958 | 82.4 % | 2022 |
| 2022 | 90,007 | 19,374 | 82.3 % | 2022 (p. 20) |
| 2023 | 94,603 | 20,614 | 82.1 % | 2023 (pp. 20-21) |
| 2024 | 97,053 | 19,508 | 83.3 % | 2024 (p. 21) |
| 2025 | 98,162 | 15,191 | 86.6 % | 2025 (p. 24) |

Edition PDFs:
- 2025: https://www.edia.pt/wp-content/uploads/2026/03/Anuario-Agricola-de-Alqueva-2025-2.pdf (p. 24, all of 2017-2025)
- 2024: https://www.edia.pt/wp-content/uploads/2025/03/AnuarioAgricolaAlqueva2024.pdf (p. 21)
- 2023: https://www.edia.pt/wp-content/uploads/2024/03/Anuario_Agricola_Alqueva_2023_i.pdf (pp. 20-21)
- 2022: https://www.edia.pt/wp-content/uploads/2023/03/Anuario_Agricola_Alqueva_2022-1.pdf (p. 20)
- 2021 (older series, see 1b): https://www.edia.pt/wp-content/uploads/2022/03/AnuarioAgricolaAlqueva2021.pdf (p. 21)

**Checks done.** The 2022, 2023, 2024 and 2025 editions give identical values for every year they share. The yearbook text agrees with the chart differences: 2023 edition "4 596 ha" more permanent and "1 240 ha" more annual (94,603 − 90,007; 20,614 − 19,374); 2024 edition "cerca de 2.450 ha" more permanent and annual "reduziram cerca de 1.106 ha" (97,053 − 94,603; 20,614 − 19,508). Shares 69 % (2017) and 83 % (2024) match the editions' Gráfico 2, and 87 % (2025) matches the report.

### 1b. Caveats on the EDIA numbers
- **Machine-read, not yet read by hand.** The values were extracted from the PDF text layer (edia.pt cannot be downloaded from this environment, so there is no PDF SHA-256 yet). Before any of this is quoted, read Gráfico 1 off the 2025 PDF yourself and record the file hash.
- **Annual crops 2017 = 2018 = 19,504 ha** in all four editions. It is consistent across editions, so it is probably in the PDF, but a repeated value is worth checking on the chart.
- **The series was revised in the 2022 edition.** The 2021 edition's Gráfico 1 (labelled 2011-2021) gives a different permanent-crop series: 55,113 · 64,378 · 75,111 · 84,648 · 95,680 for its last five years, which by its labels are 2017-2021. The later editions say "s/ captações diretas" (excluding direct abstractions), which may explain the change, but I did not confirm the reason or whether the 2021 edition's year labels are aligned. The 2021-edition values are in the CSV as `edia_2021_edition_permanent_ha_superseded` for reference only; everything below uses the 2022-2025 series.
- EDIA's year is the declaration campaign. Our year is one August Sentinel-2 scene.

## 2. Comparison [official statistic, context] vs [observation-derived result]

Scaling: both curves as a share of their own 2018→2025 change. EDIA: permanent crops minus the 2018 value, divided by 38,990 ha (98,162 − 59,172). T20: cumulative area of increase patches that have first crossed delta ≥ 0.30 by that year, divided by the 2,260 ha of all 182 increase patches (17.6 ha never cross, so the T20 curve ends at 99.2 %). The last CSV column multiplies the T20 share by 38,990 ha only to put it on EDIA's axis; it is **not** an estimate of anything at EFMA scale.

| Year | EDIA increment (ha) | EDIA cum. share of 2018-25 change | T20 first-crossing (ha) | T20 cum. share, all patches | T20, COS "new permanent crop" | T20, COS "already permanent crop 2018" |
|---|---|---|---|---|---|---|
| 2018 | +16,335 (vs 2017) | 0 % | (baseline) | 0 % | 0 % | 0 % |
| 2019 | +10,520 | 27.0 % | 220.7 | 9.8 % | 1.2 % | 0 % |
| 2020 | +9,629 | 51.7 % | 482.9 | 31.1 % | 11.9 % | 39.8 % |
| 2021 | +4,984 | 64.5 % | 804.1 | 66.7 % | 45.7 % | 90.1 % |
| 2022 | +5,702 | 79.1 % | 256.7 | 78.1 % | 63.9 % | 93.4 % |
| 2023 | +4,596 | 90.9 % | 105.8 | 82.7 % | 73.2 % | 94.7 % |
| 2024 | +2,450 | 97.2 % | 234.5 | 93.1 % | 86.3 % | 100 % |
| 2025 | +1,109 | 100 % | 138.0 | 99.2 % | 98.4 % | 100 % |

(COS groups as in T20: "new" = COS 2025 permanent crop not permanent crop in 2018, 1,007 ha; "already" = permanent crop in both, 922 ha. The 331 ha "not permanent crop in 2025" group is in "all" only.)

What the numbers show:
- **Same direction, front-loaded in both.** Most of the 2018-2025 change happens early in both curves. EDIA passes half its change in 2020; the box passes half in 2021.
- **The box lags EDIA by about a year until 2021, then tracks it.** 2020: 51.7 % vs 31.1 %. From 2021 to 2025 the two cumulative shares stay within about 8 points of each other.
- **Year-on-year shapes differ.** EDIA's yearly gain falls almost every year (10.5k, 9.6k, 5.0k, 5.7k, 4.6k, 2.5k, 1.1k ha). The box peaks in 2021 (804 ha) and has a second bump in 2024 (235 ha, 40 patches). One single 208.5 ha patch (increase-92, COS 2.1.1.1 in both years) makes up almost all of 2019.
- **The COS "new permanent crop" patches lag the most:** under half by 2021, 64 % by 2022. The "already permanent crop in 2018" patches cross in 2020-2021.
- **EDIA's largest gain (+16,335 ha, 2017→2018) is before our baseline.** T20 cannot see it directly.

No correlation coefficient or test is reported: there are 7 yearly increments, the units are different, and the box is not a sample of EFMA.

Unverified interpretation (not tested here): a declared plantation probably shows up in EDIA in the year it is planted, while its NDVI rises by 0.30 over bare soil only once the canopy has grown, which would make a lag of one to a few years plausible. The early crossing of the "already permanent crop" patches would fit EDIA's large 2018 jump: orchards planted around 2017-2018, still small in August 2018. Neither idea was tested.

## 3. Suggested wording limit
At most one line, labelled as official statistics and context: the direction and rough timing of the box's change match the EFMA-wide rise in declared permanent crops in the EDIA yearbooks. Do not call it validation, do not compare areas or rates, and do not use the scaled column as a number.

## Failures and caveats
- edia.pt is not on the network allowlist; the PDFs were read through a text-extraction fetch, so no file hashes. The 2018, 2019 and 2020 editions' Gráfico 1 values were not readable in their text layer; those years come from the 2022-2025 editions.
- The T20 curve uses the rule's main series (13 Aug end scenes). With the published end scenes (T20 sensitivity) the 2018 baseline changes, so every crossing year can shift; T20 reports patch counts 4 / 35 / 40 / 23 / 20 / 38 / 22 for 2019-2025 (vs 2 / 30 / 43 / 19 / 15 / 40 / 22), the same early-peak shape. Areas for that run are in `T20_data/T20_patch_trajectories_published_ends.csv` and were not tabulated here.
- Olive, almond and vineyard yearly series exist in the yearbooks (2025 edition Gráficos 16, 18, 19) but their values were not in the extracted text; not collected.
