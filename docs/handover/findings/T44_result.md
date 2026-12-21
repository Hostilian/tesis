# T44 result: why the Neves-Corvo BSI method flags only 7.4 % of COS mining at Aljustrel

**Status:** done, 20 Dec 2026. Diagnostic only. Nothing was re-tuned, and the T32 box, dates and threshold stay as
pre-registered. Public data only: Sentinel-2 L2A (Earth Search COGs, same items as T32), COS 2018v4 / 2025v1 and DGT
orthophotos 2018 / 2025 (ogcapi.dgterritorio.gov.pt, CC BY 4.0).

Labels: **[obs]** Sentinel-2 derived, **[cos]** from COS, **[visual]** my reading of the orthophotos (unverified).

## Short answer

Aljustrel does not fail because the method broke there. It fails because the Neves-Corvo "mining increase" was never
an increase in bare soil to begin with. Five things stack up:

1. **Neither mine gained BSI.** Inside COS mining 2025 the raw median BSI change is −0.003 at Neves and −0.019 at
   Aljustrel [obs]. The "increase" exists only after median centring: the mine kept its BSI while the dry pasture
   around it lost BSI (−0.056 / −0.049). So the flag measures "the mine did not lose BSI like the rest of the scene".
   At Aljustrel the mine lost a bit more BSI itself, so after centring it sits at +0.028 instead of +0.051.
2. **About half of the Neves mining flags sit on tailings surfaces that SCL calls water.** 157 ha (40 %) of Neves COS
   mining is SCL class 6 on both dates, and those pixels give 51 % of the flagged mining pixels (62 % of them exceed
   0.05). At Aljustrel only 64 ha (15.5 %) is SCL water on both dates [obs][cos]. BSI change on water or wet
   tailings is a change in water colour or level, not bare soil.
3. **The threshold is higher at Aljustrel** (0.075 against 0.05) because its control pair is noisier (p99 0.0702 against
   0.0492). At 0.05 Aljustrel would flag 17.4 % of mining area in ≥ 1 ha patches instead of 6.7 %. That closes about
   11 of the 38-point gap. Neves at 0.075 drops to 23.8 %.
4. **The ≥ 1 ha patch filter hits Aljustrel harder.** At 0.075, 14.2 % of Aljustrel mining *pixels* exceed the
   threshold, but only 6.7 % survive in ≥ 1 ha patches (Neves at 0.05: 48.8 % → 44.5 %). The Aljustrel signal is
   scattered.
5. **The main real change at Aljustrel goes the other way.** The large tailings pond in the western mining polygon
   (213 ha, 172 ha in the box) was pale with exposed beaches in 2018 and full of dark water in 2025 [visual]. That
   lowers BSI (raw decrease share 21.6 %) or drops pixels as invalid (19.3 % invalid). An increase-only reading of
   BSI cannot see it.

**For the paper, the strongest and most honest statement is item 1 together with item 2:** the summer BSI method does not
detect mining expansion. At Neves it picked out a mine because mine surfaces (and tailings water) hold a steady BSI
while dry pasture loses it. Aljustrel is the out-of-sample check that shows this. It belongs in the limitations, or as
a negative transfer result, not as evidence that BSI maps mining change.

## 1. How much mining land actually changed [cos][obs]

| | Neves-Corvo | Aljustrel |
|---|---|---|
| COS mining (1.6.1.1 only, both sites) 2018 / 2025, on grid | 363.8 / 389.1 ha | 377.0 / 410.5 ha |
| Mining in both years | 363.8 ha | 374.3 ha |
| New mining by 2025 (from) | 25.3 ha (13.6 ha 5.1.2.2 forest, 7.2 ha 6.1 shrub, …) | 36.2 ha (26.2 ha 3.1.1.1 pasture, …) |
| Mining in 2018 only | 0 | 2.7 ha |
| Index-free change (4-band change vector, centred, > control-pair p99), stable mining | **46.4 %** | **27.8 %** |
| Same, new mining | 58.4 % | 78.8 % |
| Same, land outside COS mining | 12.9 % | 22.6 % |
| Contrast (stable mining ÷ outside) | 3.6× | 1.2× |

By COS, both mines grew by a similar amount (+7 % / +9 %). By an index-free spectral test, the stable Aljustrel mine
changed less than Neves, and the land around it changed more (the town and its fields), so it stands out much less.

New mining does not show as a BSI increase at either site. At Aljustrel, 26 ha of pasture became mining: NDVI fell
(0.16 → 0.02 median), but BSI fell too (0.24 → 0.18). In August, dry Alentejo pasture already has a higher BSI
than mine surfaces (outside-mining median 0.26–0.28 against 0.12 Neves / 0.20 Aljustrel inside mining, 2018).

## 2. BSI distributions [obs]

Median (5th–95th percentile) inside COS mining 2025, joint-valid pixels:

| | Neves-Corvo | Aljustrel |
|---|---|---|
| BSI 2018 | 0.116 (−0.112 to 0.265) | 0.198 (−0.030 to 0.304) |
| BSI 2025 | 0.114 (−0.073 to 0.216) | 0.168 (−0.025 to 0.268) |
| Raw delta | −0.003 (−0.157 to 0.125) | −0.019 (−0.155 to 0.077) |
| Centred delta | +0.051 (−0.103 to 0.179) | +0.028 (−0.108 to 0.124) |
| Outside mining, raw delta | −0.056 | −0.049 |

Figure: `T44_data/T44_fig_delta_distributions.png` (centred delta for mining on SCL water, mining on land, and outside).
At Neves the water/tailings curve has a long right tail past 0.1. At Aljustrel the land curve is centred near +0.03,
under both thresholds.

## 3. Centring and threshold [obs]

Share of COS mining 2025 area flagged as increase (pixel level / in ≥ 1 ha patches, 8-connected):

| Threshold | Neves centred | Neves raw | Aljustrel centred | Aljustrel raw |
|---|---|---|---|---|
| 0.03 | 61.1 / 59.2 % | 28.0 / 19.6 % | 43.2 / 38.0 % | 13.5 / 5.9 % |
| **0.05** | **48.8 / 44.5 %** | 20.2 / 15.1 % | 27.4 / 17.4 % | 8.3 / 2.8 % |
| **0.075** | 33.1 / 23.8 % | 12.6 / 8.7 % | **14.2 / 6.7 %** | 4.7 / 1.6 % |
| 0.10 | 21.5 / 16.1 % | 8.0 / 3.6 % | 7.7 / 2.6 % | 2.9 / 1.0 % |

Bold = each site's own run threshold. Without centring, both mines show more decrease than increase (raw decrease share at
0.05: Neves 23.5 %, Aljustrel 25.5 %). To reach Neves's 46 % pixel share, Aljustrel would need a centred threshold of 0.032.

Rough split of the 38-point patch-share gap (44.5 % against 6.7 %), not additive and order-dependent:
threshold about 11 points (Aljustrel at 0.05 = 17.4 %); the rest is the smaller centred shift on mining land and the
smaller tailings-water share; patch fragmentation adds to both.

Where the run's increase patches land (≥ 1 ha), COS 2025 level 2: Neves 173 of 327 ha in 1.6 mining; Aljustrel 27 of 130
ha in mining, 45 ha in 2.1 annual crops, about 19 ha in other artificial classes (1.1–1.7, the town edge) [cos].

## 4. COS class mix [cos]

Box area by COS 2025 level 2 (ha): Neves 3.1 pasture 1,825; 2.1 annual crops 1,172; 6.1 shrub 595; 5.1 forest 421;
1.6 mining 389; 4.2 agroforestry 139; 9.1 water 75. Aljustrel 3.1 1,656; 2.1 1,018; 5.1 719; 1.6 411; 4.2 240;
2.2 permanent crops 232; 6.1 123; 1.1 urban fabric 109; other artificial (1.2–1.8) 152; 9.1 28.

Both mines are only 1.6.1.1 (no subclass difference). The boxes differ in their surroundings: Aljustrel has a town,
more forest and permanent crops, and much less shrub. That is consistent with its noisier control pair and the
higher background change (22.6 % against 12.9 % over control noise).

Per COS mining polygon (blobs ≥ 10 ha) at the run threshold:

| Blob | Area | Invalid | SCL water 2018 / 2025 | Centred inc / dec | Raw inc / dec |
|---|---|---|---|---|---|
| Neves SE (tailings + plant) | 284 ha | 4.3 % | 56 / 57 % | 49 / 13 % | 24 / 27 % |
| Neves NW (shafts, plant) | 103 ha | 2.1 % | 0 / 0 % | 47 / 3 % | 9 / 14 % |
| Aljustrel W (tailings pond) | 213 ha | 19.3 % | 34 / 24 % | 15 / 11 % | 6 / 22 % |
| Aljustrel E (open area, waste) | 155 ha | 0.8 % | 11 / 10 % | 15 / 3 % | 4 / 10 % |
| Aljustrel N (2 small polygons) | 16 / 15 ha | 0 % | 0 % | 2–6 % / 0–8 % | 0–1 % / 3–22 % |

Figure: `T44_data/T44_fig_mines_ortho_delta.png` (orthophoto 2018, orthophoto 2025, centred delta; COS mining outlined).

## Checks and limits

- Pixels match the published run: my centred delta for Aljustrel equals `T32_data/delta_bsi.tif` exactly (max diff 0.0,
  same valid mask). Control p99 recomputed: 0.0492 / 0.0702, same as published.
- My patch share for Neves at 0.05 is 44.5 %, against 46.1 % from the pipeline's evaluate-cos. The difference is the
  rasterisation of COS (my grid footprint fetch) and the patch counting. Same ranking, same story.
- SCL "water" on tailings is the L2A scene classifier's call. I did not check it against water masks. On the orthophotos
  the Neves SE surfaces are pale grey tailings with some ponded water [visual].
- Orthophoto flight dates are not verified (snig host blocked), and their season may differ from August.
- One pair of dates per site, two mines. No bootstrap was run here. These are descriptive shares, not tests, and no p-values
  are given (project stance: no pixel p-values).

## Files

- `T44_scripts/t44_fetch.py`: reads the published S2 items and COS onto the run grid with the repo's own reader (commit 8280ef0).
  `python -I t44_fetch.py <repo> <manifest.json> <case_id> <out.npz>`. Manifests: repo `docs/case-study/data/neves_corvo_mine/manifest.json`,
  `T32_data/manifest.json`. About 1 min per case. The .npz rasters (18 MB each) are not stored; re-run to get them.
- `T44_scripts/t44_analyse.py`: tables 1–4 → `T44_data/T44_analysis.json`.
- `T44_scripts/t44_extra.py`: per-blob shares and patch COS mix → `T44_data/T44_extra.json`.
- `T44_scripts/t44_figures.py`: both figures; orthophoto request URLs in `T44_data/T44_fig_ortho_urls.json`.
- `T44_data/<case>.json`: grid, items and COS codes from the fetch; `T44_data/<case>_cos2018/2025.geojson`: COS features as fetched (CC BY, DGT).
