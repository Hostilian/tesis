# Chapter 5: Results & Analysis

All numbers in this chapter are observation-derived results unless I say otherwise: they are computed from public satellite data or public maps with code in the repository. Each one can be traced to a result file under `docs/case-study/data/` or to a task file under `docs/handover/findings/`. COS agreement is agreement with another map, not accuracy against the ground.

## Alqueva: change in vegetation 2018 to 2025

Of 1,024,579 pixels valid on both dates, 22.9 % rose by more than the 0.30 NDVI threshold and 3.9 % fell by more than it, with water excluded. After the 1 ha patch filter, 22.1 % and 3.6 % remain:

| | Increase | Decrease |
|---|---|---|
| Area in patches of at least 1 ha | **2,260.19 ha** | **372.39 ha** |
| Share of flagged pixels kept by the filter | 96.3 % | 93.9 % |
| Patches kept (of all patches) | 182 of 1,239 | 26 of 335 |
| Patch size, median / 90th percentile / largest | 5.2 / 26.1 / 208.5 ha | 2.8 / 39.9 / 76.9 ha |
| 95 % interval, 1 km block bootstrap | 1,817 to 2,708 ha | 191 to 590 ha |

The mean NDVI of the window rose from 0.271 in August 2018 to 0.387 in August 2025, and the median from 0.201 to 0.389. The increase is not scattered noise. Almost all of it sits in 182 patches of 1 ha or more, and the patch filter removes only about 4 % of the flagged pixels.

A pixel bootstrap would give bounds about 50 times narrower than the block bootstrap above. That narrower interval is wrong, because neighbouring pixels are not independent.

## Alqueva: agreement with the land-use map

COS shows 2,393.7 ha of new permanent crop in the window: land that was not permanent crop in 2018 and is in 2025.

| COS category | Area (ha) | Share flagged as increase | Share flagged as decrease |
|---|---|---|---|
| New permanent crop | 2,393.7 | 44.1 % | 2.4 % |
| Stable permanent crop | 3,668.9 | 25.6 % | 0.3 % |
| Lost permanent crop | 79.1 | 17.1 % | 0.4 % |
| Stable other land (not water) | 3,879.6 | 6.5 % | 7.6 % |
| Water in 2025 | 222.0 | 0.5 % | 3.0 % |

For new permanent crop at pixel level, precision is **0.807**, recall **0.441** and F1 **0.570**. In plain words: when the method flags an increase on land that was not permanent crop in 2018, COS agrees that it became permanent crop four times in five. But the method finds fewer than half of the new permanent crop that COS maps.

| Block size | F1 95 % interval |
|---|---|
| 250 m | 0.537 to 0.601 |
| 500 m | 0.511 to 0.622 |
| 1 km | 0.476 to 0.655 |
| 2 km | 0.441 to 0.691 |

The interval keeps widening as the blocks grow, so even the 2 km interval may be too narrow. At polygon level (147 COS 2025 polygons with at least 50 pixels), precision is 0.857 and recall 0.250, F1 0.387 (interval 0.154 to 0.595).

A quarter of the **stable** permanent crop was also flagged as increase. These are orchards and olive groves that already existed in 2018 and grew denser or greener by 2025. The method cannot tell them apart from new plantings, because it only sees that NDVI went up.

I split the increase pixels by whether they were also green in late May 2025. Of the pixels that were stable within the year, 99.3 % lie in COS 2025 permanent crop. Of the strongly seasonal ones, only 58.6 % do. This split is an unverified interpretation, not a land-use label, but it suggests that most false increases are seasonal crops.

## Threshold and date sensitivity

The share of pixels flagged depends strongly on the threshold. The table counts increase and decrease together, before the patch filter. The main-pair column still includes water pixels, so its 27.6 % at 0.30 is higher than the 26.8 % (22.9 % plus 3.9 %) left once water is excluded. The control column leaves out water, as in the threshold rule.

| Threshold | Alqueva main pair | Alqueva control pair |
|---|---|---|
| 0.05 | 69.7 % | 13.9 % |
| 0.10 | 51.7 % | 4.6 % |
| 0.15 | 42.8 % | 2.5 % |
| 0.20 | 37.4 % | 1.7 % |
| 0.25 | 32.7 % | 1.3 % |
| **0.30** | **27.6 %** | **0.8 %** |
| 0.40 | 15.9 % | 0.5 % |

There is no flat part of the curve where the answer stops changing. The control pair tells me where the noise ends, but it does not tell me where real change begins.

The date of the images matters too. I repeated the method on 84 pairs of 2018 and 2025 images at the fixed 0.30 threshold. The increase area ran from **1,722 to 2,753 ha**, and COS pixel F1 from **0.49 to 0.66**. When the threshold is re-derived from each pair's own control pair, it moves between 0.25 and 0.40, and that step causes most of the spread.

## Null control

On the control pair, the same method with the same threshold and patch filter flags 0.72 % of valid pixels, against 25.69 % on the main pair. This null is not fully independent, because the threshold is set from the control pair itself.

A second null shuffles the main-pair differences within each 1 km block, which keeps each block's values but removes their arrangement. Over 200 shuffles, the flagged share after the patch filter was 15.66 % on average and never above 15.92 %. The observed 25.69 % is above all 200. So about 10 percentage points of the flagged area exist only because the changed pixels sit together in fields. The rest would pass the filter even if the pixels were scattered within each block.

## Neves-Corvo: change in bare soil 2018 to 2025

After centring on the median and the 1 ha patch filter:

| | Increase | Decrease |
|---|---|---|
| Area in patches of at least 1 ha | **326.99 ha** | **284.22 ha** |
| Share of flagged pixels kept by the filter | 63.1 % | 57.1 % |
| Patches kept (of all patches) | 46 of 4,713 | 54 of 4,637 |
| Patch size, median / 90th percentile / largest | 2.2 / 7.7 / 178.3 ha | 2.7 / 11.5 / 43.1 ha |

Here the patch filter removes about 40 % of the flagged pixels. The change is much more scattered than at Alqueva.

**This increase depends on the median centring.** Without it, Sentinel-2 and Landsat both show a drop across the whole scene and almost no change at the mine.

Of the land that COS 2025 maps as mining, 46.1 % is flagged as increase and 6.7 % as decrease. Against the COS 2025 mining class, precision is 0.529, recall 0.461 and F1 0.493. The F1 interval widens from 0.433–0.546 with 250 m blocks to 0.287–0.586 with 2 km blocks, and it does not level off.

But this F1 measures how much of the increase falls on land that is mining in 2025. It does **not** measure whether the method finds new mining. COS maps 23.0 ha of new mining (mining in 2025 but not in 2018). Only 4.6 % of it is flagged as increase, and 41.2 % is flagged as **decrease**.

## Second sources

| Check | Alqueva | Neves-Corvo |
|---|---|---|
| Same images, second provider (Planetary Computer) | Mean NDVI difference between providers -0.00056 over 1,022,815 pixels valid in both | not run |
| Landsat, same dates, Sentinel-2 threshold | Mean change +0.084, same direction as Sentinel-2 | Mean change -0.050, close to the drop that Sentinel-2 shows before centring (-0.052) |
| ESA WorldCover under increase pixels | 60.7 % tree cover | 29.7 % grassland |

The provider check shows that the choice of catalogue does not change the result. The Landsat check agrees with Sentinel-2 in direction at Alqueva. At Neves-Corvo it shows the same scene-wide drop as Sentinel-2 before centring, so it does not support the increase that appears only after centring.

## Checks of the main result

**Second Alentejo box.** In a second box chosen by a rule fixed in advance, the control rule set a threshold of 0.15. The increase was 1,696.80 ha and the decrease 928.17 ha, with COS pixel F1 0.684 and polygon F1 0.727. This looks better than Alqueva. But at the same 0.15 threshold, Alqueva's F1 is 0.735. The higher score in box 2 comes from the lower threshold, not from an easier landscape.

**Aljustrel mine.** The Neves-Corvo method, moved unchanged to the Aljustrel mine with its own control threshold of 0.075, flagged 130.00 ha of increase and 220.17 ha of decrease. Only 7.4 % of the COS 2025 mining class was flagged as increase, against 46.1 % at Neves-Corvo. The method does not transfer to this mine.

**What the decrease patches are.** At Alqueva, about 90 % of the decrease area (335.9 ha) was annual cropland in 2018. Only 80 ha of it became orchard by 2025. The decrease patches are mostly fields that were green with a summer crop in 2018, not orchards that were removed.

**Missed orchards.** At Alqueva, about 40 % of the new orchards mapped in OpenStreetMap (71 of 176) were missed or only partly flagged at the 0.30 threshold. In box 2, 250.9 ha of OpenStreetMap orchards were even flagged as decrease. Of these, 206.2 ha (22 fields, 82 %) fit one pattern: a green summer crop in 2018, then young trees with less green cover in 2025.

**Radar.** Sentinel-1 radar separates new orchards from annual crops (area under the curve 0.80 on held-out data) and, with a different radar measure, from vineyards (0.77). But it does not recover the young orchards that NDVI misses, and adding it to NDVI gave no gain that held across the test sets.

## A trained model compared with the threshold rule

The trained model M1 used the full yearly series instead of two dates. In the Alqueva spatial cross-validation (every pixel predicted by a model that never saw its 2 km block), it reached:

| Option | COS F1 (95 % interval) | OpenStreetMap F1 (95 % interval) |
|---|---|---|
| Threshold 0.30 (the main method) | 0.571 (0.481–0.659) | 0.587 (0.491–0.681) |
| Two-year persistence rule | 0.751 (0.684–0.813) | 0.727 (0.658–0.795) |
| **M1 (LightGBM)** | **0.932 (0.901–0.954)** | **0.871 (0.830–0.905)** |

M1 was ahead in all five folds. Frozen and moved to box 2, it scored COS F1 0.888 (0.843–0.924) against 0.706 for the best rule. Across 84 date pairs at Alqueva and 70 in box 2, its mapped area moved by about 1 % and 3 %, against much larger swings for the threshold rule.

Outside the Alentejo, M1 did worse. On four boxes in California's San Joaquin Valley it scored F1 0.559 (0.514–0.630), still above the two rules (0.437 and 0.423). On one box in the Ribatejo it scored 0.546 (0.446–0.631). One box is not enough to say it transfers within Portugal.

**Neural networks did not beat M1.** A temporal CNN, a small transformer, an ensemble of the two, radar-plus-optical fusion, self-supervised pre-training, training on more regions, and two targeted fixes for M1's errors were each tested against the frozen M1. None beat it on every held-out set. In box 2 the ensemble scored 0.872 against M1's 0.870, with an interval that includes zero.

## Water use of the new orchards

These figures rest on assumptions and are labelled that way.

Take the new orchard on the M1 map that was dry in August 2018. Using EDIA's irrigation allocations, and assuming the trees are at full size, it would need **9.7 hm³ of water per year at Alqueva (7.3 to 12.4)** and **6.1 hm³ in box 2 (4.3 to 8.2)**.

The satellite evapotranspiration check gives a lower number. On M1's new-orchard land, evapotranspiration rose about 115 to 120 mm per year more than on unchanged land at Alqueva, and 75 to 80 mm more in box 2. Over the net-new area this is **2.3 to 3.0 hm³ per year at Alqueva** and 0.9 to 1.3 hm³ in box 2. That is three to four times lower than the allocation figure at Alqueva, and about five to seven times lower in box 2. The two numbers are not reconciled. Chapter 6 discusses why.
