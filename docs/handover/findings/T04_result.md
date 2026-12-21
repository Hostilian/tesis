# T04 result: Sentinel-1 backscatter baseline fusion

**Status:** done
**Commit:** `8280ef033b0c95391578a110bb89f0f680596de6` (Hostilian/tesis)
**Command:** `python3 scripts/t04.py <repo> <outdir>` (needs `ndvi_mask.npz` written by `scripts/t03.py` in the same outdir; uses the repo's `pipeline/src/provider_pc.py` for the STAC client and SAS token)
**Environment:** Python 3.13.18, rasterio 1.5.2, GDAL 3.12.2, pystac-client 0.9.1, scipy 1.18.1
**Run time:** 8.4 s
**Data source:** Microsoft Planetary Computer STAC, collection `sentinel-1-rtc` (gamma0, linear power), queried 2026-12-19. Full run log with all candidates within ±30 days: `T04_run.json`

## Scenes used (public observation)

| Role | Scene ID | Acquired (UTC) | Gap to S2 date | Rel. orbit / pass | Polarisations |
|---|---|---|---|---|---|
| Before | `S1B_IW_GRDH_1SDV_20180818T183416_20180818T183441_012321_016B4A_rtc` | 2018-08-18T18:34:29 | +0.29 days (S2 2018-08-18) | 45 / ascending | VV, VH |
| After | `S1A_IW_GRDH_1SDV_20250823T183513_20250823T183538_060667_078C5F_rtc` | 2025-08-23T18:35:25 | +2.29 days (S2 2025-08-21) | 45 / ascending | VV, VH |

Both dates have a scene within 7 days, so no fallback was needed. Selection rule: among scenes within ±30 days, take the pair with the same relative orbit and pass direction (needed so the viewing geometry matches) that minimises the larger of the two gaps. The chosen pair is also the nearest scene of any geometry on each date. Different satellites (S1B in 2018, S1A in 2025; S1B stopped in Dec 2021).

**before (S2 2018-08-18)**, nearest five:

| Scene | Gap (days) | Rel. orbit | Pass |
|---|---|---|---|
| `S1B_IW_GRDH_1SDV_20180818T183416_20180818T183441_012321_016B4A_rtc` | +0.29 | 45 | ascending |
| `S1B_IW_GRDH_1SDV_20180819T063427_20180819T063452_012328_016B87_rtc` | +0.79 | 52 | descending |
| `S1B_IW_GRDH_1SDV_20180819T063425_20180819T063450_012328_016B87_rtc` | +0.79 | 52 | descending |
| `S1A_IW_GRDH_1SDV_20180819T182654_20180819T182719_023319_028942_rtc` | +1.29 | 147 | ascending |
| `S1B_IW_GRDH_1SDV_20180813T182606_20180813T182631_012248_016916_rtc` | -4.71 | 147 | ascending |

**after (S2 2025-08-21)**, nearest five:

| Scene | Gap (days) | Rel. orbit | Pass |
|---|---|---|---|
| `S1A_IW_GRDH_1SDV_20250823T183513_20250823T183538_060667_078C5F_rtc` | +2.29 | 45 | ascending |
| `S1A_IW_GRDH_1SDV_20250818T182711_20250818T182736_060594_078980_rtc` | -2.71 | 147 | ascending |
| `S1A_IW_GRDH_1SDV_20250824T063538_20250824T063603_060674_078CA4_rtc` | +2.79 | 52 | descending |
| `S1A_IW_GRDH_1SDV_20250824T063513_20250824T063538_060674_078CA4_rtc` | +2.79 | 52 | descending |
| `S1C_IW_GRDH_1SDV_20250818T063415_20250818T063440_003723_0076FC_rtc` | -3.21 | 52 | descending |

## Method

* Both scenes were warped onto the exact NDVI grid of the published run (EPSG:32629, 10 m, 1014 × 1012 px) with bilinear resampling. Non-positive or nodata values were set to NaN.
* Log-ratio change = 10 · log10(after / before) in dB, per polarisation. "VV+VH magnitude" = sqrt(LR_VV² + LR_VH²).
* The radar flag marks the pixels with the largest |log-ratio| so that its share equals the NDVI flag share (0.256943 = final NDVI increase + decrease mask, after water exclusion and the 1 ha patch filter, over joint valid pixels). Both directions count as change.
* IoU and kappa use pixels that are valid in both the radar pair and the NDVI pair only (1,024,579 px).
* "IoU if independent" is the IoU expected if the two flags were unrelated at these shares: p² / (2p − p²) = 0.1474.
* Main result = no speckle filter, as the task asks. A 5 × 5 boxcar mean on the linear backscatter is shown as an extra check, because single-date speckle dilutes pixel overlap.

## Results (observation-derived result)

| Variant | Joint valid px | \|log-ratio\| cutoff (dB) | S1 flagged share | NDVI flagged share | Intersection px | Union px | IoU | IoU if independent | κ | Share of NDVI flags also flagged by S1 |
|---|---|---|---|---|---|---|---|---|---|---|
| VV (no speckle filter) | 1,024,579 | 3.907 | 0.2569 | 0.2569 | 91,944 | 434,572 | **0.2116** | 0.1474 | 0.1242 | 0.3493 |
| VH (no speckle filter) | 1,024,579 | 4.68 | 0.2569 | 0.2569 | 119,079 | 407,437 | **0.2923** | 0.1474 | 0.2629 | 0.4523 |
| VV+VH magnitude (no speckle filter) | 1,024,579 | 6.146 | 0.2569 | 0.2569 | 117,508 | 409,008 | **0.2873** | 0.1474 | 0.2549 | 0.4464 |
| VV (5x5 boxcar) | 1,024,579 | 2.893 | 0.2569 | 0.2569 | 111,697 | 414,819 | **0.2693** | 0.1474 | 0.2252 | 0.4243 |
| VH (5x5 boxcar) | 1,024,579 | 3.83 | 0.2569 | 0.2569 | 143,741 | 382,775 | **0.3755** | 0.1474 | 0.389 | 0.546 |
| VV+VH magnitude (5x5 boxcar) | 1,024,579 | 4.773 | 0.2569 | 0.2569 | 139,596 | 386,920 | **0.3608** | 0.1474 | 0.3678 | 0.5303 |

## Reading

* Overlap is above chance but low. The best unfiltered variant (VH) has IoU 0.29 against 0.15 for unrelated flags; with a 5 × 5 filter VH reaches IoU 0.38 and covers 55 % of NDVI-flagged pixels.
* VH agrees better than VV. That fits volume scattering from canopy: new orchards add VH backscatter, while VV also reacts to soil moisture and row direction.
* The median VH log-ratio is +1.5 dB over the whole box, so backscatter rose overall between the two dates.
* Radar measures structure and moisture, not greenness. Low IoU does not show the NDVI flag is wrong, and high IoU would not confirm it. This is context, as the repo's own `s1_check.py` docstring says.

## Differences from the repo's published S1 check

`docs/case-study/data/alqueva_olive/extra_checks.json` used a different pair (2018-08-30 S1B and 2025-08-29 S1C, orbit 45 ascending, gaps +12 and +8 days, VV only, fixed ±3 dB threshold). This task used the closest pair (gaps +0.3 and +2.3 days), both polarisations and a share-matched threshold, so the numbers are not directly comparable. The published file was not changed.

## Failures and caveats

* No run failed.
* The first network attempt to Planetary Computer was refused by this container's proxy. The hosts were allowed and the run then went through. No numbers come from that failed attempt.
* Speckle is not filtered in the main result; RTC tiles were resampled bilinearly onto the S2 grid, which smooths slightly.
