# Chapter 3: Methodology

This chapter describes how I turned two satellite images into a change map, how I set the threshold, and how I checked the result. The software that runs these steps is described in Chapter 4.

## Study areas

Both study areas are small windows of one Sentinel-2 tile each.

- **Alqueva irrigation area**, tile 29SNC. The window covers about 1.03 million valid 10 m pixels, or roughly 10,000 ha. It sits inside the Alqueva irrigation perimeter, where orchards and olive groves expanded after 2018 [R264, R266].
- **Neves-Corvo mine area**, tile 29SNB. The window covers about 470,000 pixels (about 4,700 ha) around the mine and its waste areas.

## Data

| Input | Source | Access |
|---|---|---|
| Sentinel-2 Level-2A images | Earth Search (Element 84), collection sentinel-2-l2a, cloud-optimised GeoTIFFs on AWS | Free, read over HTTPS, each image pinned by its STAC item ID |
| Land-use map COS 2018 (v4) and COS 2025 (v1) | Direção-Geral do Território, OGC API Features | Free, CC-BY |
| Second sources for context | Landsat, Sentinel-1 radar, ESA WorldCover, a terrain model | Free public catalogues |
| Second Sentinel-2 provider | Microsoft Planetary Computer, the same acquisitions | Free |

The Level-2A product is already corrected for the atmosphere. It also includes a scene classification layer (SCL) that marks clouds, shadows, water and vegetation for each pixel [R262].

## Choosing the images

I picked the images by a fixed rule before looking at any change map:

- **Season:** peak summer (August). In August most annual crops are harvested or dry, so a pixel that is green is most likely a tree, a vine or an irrigated crop.
- **Same orbit:** relative orbit R037, so the viewing angle is the same on both dates.
- **Clouds:** under 1 % cloud cover over the scene.
- **Same processing:** processing baseline 05.xx on every date, so the reflectance offset is handled the same way.
- **Before date:** the candidate closest to 15 August 2018. The 13 August 2018 scene exists only at an older baseline, so the rule picks 18 August.
- **After date:** the 2025 scene that ends a **control pair**, two images from the same satellite 20 days apart with both dates in August, and is closest to 15 August. The scene of 13 August 2025 is closer to mid-August, but its 20-day partner falls in July, so the rule picks 21 August.

This gave the main pair 18 August 2018 (Sentinel-2A) and 21 August 2025 (Sentinel-2C), and the control pair 1 August and 21 August 2025, in both areas. The two control images are only 20 days apart, so almost nothing on the ground should have changed between them. I used the control pair only to set the threshold.

## Indices and masking

For Alqueva I used NDVI, the standard vegetation index that compares red and near-infrared light [R215, R219]. For Neves-Corvo I used a bare-soil index (BSI), which combines short-wave infrared, red, near-infrared and blue so that bare soil and rock score high and vegetation scores low.

Three steps came before the difference:

1. **Scale and offset applied once.** Earth Search publishes an offset of -0.1 in the image metadata even for images where the offset is already in the pixel values. In a first test run I applied it twice, and NDVI saturated at 1. I discarded that run. The pipeline now applies the offset exactly once.
2. **Valid pixels only.** I kept pixels that the SCL layer marks as vegetation, bare ground or water on both dates. Clouds, shadows and missing data were dropped.
3. **Difference.** For each pixel valid on both dates I took the index in 2025 minus the index in 2018.

## Setting the threshold from the control pair

A change map needs a threshold: how big must the difference be before I call it change? Many studies pick the threshold by hand or train a classifier. I wanted a rule that anyone can repeat and that is fixed before the change map is seen.

The rule is: take the absolute difference of the control pair, find its 99th percentile, and use the smallest value on a fixed grid of candidate thresholds that is at or above it. The idea is that 99 % of the "change" between two dates three weeks apart is noise, so real change over seven years should be bigger than that.

- **Alqueva:** the control 99th percentile was 0.2776, so the threshold is **0.30**. Control pixels marked as water on either control date were excluded (11,480 pixels), because a reservoir's edge moves and would inflate the noise.
- **Neves-Corvo:** the control 99th percentile was 0.0492, so the threshold is **0.05**.

A pixel above the threshold is an **increase**. A pixel below minus the threshold is a **decrease**. At Alqueva, water pixels are excluded from both classes.

## Neves-Corvo: centring on the median

At Neves-Corvo the bare-soil index fell across the whole scene between 2018 and 2025. The median difference of the main pair was -0.054. This shift is about as large as the threshold, and a control pair three weeks apart cannot capture a shift between two years. I therefore subtracted the study-area median from the difference before applying the threshold.

This choice matters a lot. Without centring, both Sentinel-2 and Landsat show a scene-wide drop, and the mine area shows almost no change. The increase reported for Neves-Corvo in Chapter 5 exists only after centring. At Alqueva I did not centre the difference. Its median shift (+0.069) is reported for reference.

## Patch filter

Single pixels or small clusters above the threshold are often noise: a field edge that moved by one pixel, or a shadow. I grouped flagged pixels into patches (8-connected) and kept only patches of at least 1 ha, which is 100 pixels at 10 m.

## Comparison with the land-use map

I compared the flags with COS 2018 and COS 2025. For Alqueva the comparison asks one question: of the land that was **not** permanent crop in 2018 and **is** permanent crop in 2025 according to COS, how much did my increase flags find?

- **Domain:** pixels that were not permanent crop in COS 2018, with a valid NDVI difference and covered by both COS layers.
- **Precision:** the share of increase pixels that COS calls new permanent crop.
- **Recall:** the share of COS new permanent crop that is flagged as increase.
- **F1:** the harmonic mean of the two.

I computed these at pixel level and at polygon level (COS 2025 polygons with at least 50 valid pixels).

For Neves-Corvo the domain is the COS 2025 mining class. I also split out "new mining" (mining in 2025, not mining in 2018) to see whether the method catches newly opened ground.

COS is not ground truth. It is a photo-interpreted map with its own errors and its own minimum mapping unit [R268]. Agreement with COS is agreement between two maps.

## Uncertainty: block bootstrap

Neighbouring pixels are alike. If I treat every pixel as an independent sample, the confidence intervals become far too narrow. I used a block bootstrap instead. The study area is cut into square blocks, and whole blocks are resampled with replacement (1,000 repetitions, seed 20261126, blocks of 250 m, 500 m, 1 km and 2 km). The point estimate is the same for every block size. Only the interval changes. For the change areas I used 1 km blocks and 2,000 repetitions. This follows the general advice that accuracy and area estimates must respect how the data were sampled [R263, R270].

## Checks of the main result

I ran the following checks after the main result. Most of them had their rule written down before the data were read.

| Check | What it tests |
|---|---|
| Null control | Whether the method flags change where there should be almost none (the control pair) and when the pixels are shuffled within 1 km blocks |
| Date sensitivity | The same method on 84 different pairs of 2018 and 2025 images |
| Threshold sensitivity | The share of pixels flagged at every threshold from 0.05 to 0.50 |
| Second Alentejo box | The method in a second area, chosen by a rule fixed in advance: a COS 2018 permanent-crop share of 10 to 30 % |
| Aljustrel mine | The Neves-Corvo method moved unchanged to a second mine |
| Independent re-implementation | A second program that shares no code with the pipeline reads the same images and recomputes the key numbers |
| Second provider | The same images from Microsoft Planetary Computer instead of Earth Search |
| Second sensors | Landsat, Sentinel-1 radar and ESA WorldCover over the same areas |
| What the decrease patches are | The 2018 land use under each decrease patch |
| Missed orchards | OpenStreetMap orchard outlines that the method did not flag |

## A trained model for comparison

The threshold rule is simple on purpose. To see how much a trained model gains, I fitted a gradient-boosted tree model (LightGBM), called M1 below. It predicts, for each pixel that was not permanent crop in COS 2018, whether COS 2025 maps it as permanent crop. Its inputs are 44 values per pixel. They are NDVI, a moisture index and the bare-soil index for every August from 2018 to 2025, plus the yearly gains, the May-to-August 2025 swing and summaries of the yearly series.

- **Training:** 200,000 random pixels from the Alqueva window, seed 45, default settings with no tuning.
- **Testing:** five-fold spatial cross-validation with 2 km blocks, with a 300 m gap between training and test pixels. Then the model was frozen and applied unchanged to the second Alentejo box, to one box in the Ribatejo and to four boxes in California's San Joaquin Valley.
- **Scoring:** against COS and, separately, against OpenStreetMap orchard outlines, which the model never saw.

I also tried several neural networks (a temporal CNN, a small transformer, radar-plus-optical fusion, self-supervised pre-training, and training on more regions). Each was judged against the frozen M1 by a rule written before it ran.

## Water estimate

The thesis title asks about economic evidence. The most direct economic link of new orchards in the Alentejo is water. I estimated the irrigation water of newly mapped orchards in two ways:

1. **From allocations:** the mapped new-orchard area times the irrigation allocation per hectare published by the irrigation company EDIA, assuming the trees are at full size. This is an assumption-based figure.
2. **From satellite evapotranspiration:** the MODIS evapotranspiration product (MOD16/MYD16), comparing the rise on new-orchard land with the rise on unchanged land.

The two methods answer slightly different questions, and Chapter 5 reports both.
