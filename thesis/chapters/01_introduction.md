# Chapter 1: Introduction

## Why free satellite data matters

Land in southern Portugal has changed fast in the last ten years. The Alqueva dam brought irrigation water to large parts of the Alentejo. Farms then planted olive groves, almond orchards and vineyards on land that used to grow wheat or pasture [R264, R266]. Mines in the Iberian Pyrite Belt also keep changing the surface around them. These changes matter for water use, for farm income and for the landscape. But nobody publishes a yearly map of where they happened.

Official land-use maps exist. The Portuguese land-use map (COS) is made by photo interpretation and comes out every few years [R268]. It is careful work, but it is slow, and it is a map made by people, not a measurement. Commercial imagery and drone surveys are more detailed, but they cost money every season.

Free satellite data sit between these two. Sentinel-2 photographs every place in Europe about every five days at 10 m, and the images are free to download [R262, R202]. Open catalogues based on the STAC standard let anyone find and read the exact images they need with a few lines of code [R250]. So the data are there. The question is whether a person with a laptop and no budget can turn them into a map of change that others can check.

## Change is seen, not explained

A satellite sees that the surface changed. It does not see why. A field that turns green between two summers may be a new orchard, an irrigated maize crop, or just a wet year. A mine area that gets brighter may be a new waste heap, or the vegetation around it may have dried out.

This thesis keeps that difference in view. Every change flag in it says *where* the surface changed, never *why*. Where I compare the flags with the land-use map, I treat the map as a second opinion, not as the truth.

## Aim and research questions

The aim of this thesis is to show that free satellite data and open APIs can find and map surface change in a reproducible way. Every number should be traceable to its source, and the uncertainty should be visible.

Three research questions follow from this aim:

1. **RQ1.** How much surface change can a simple, transparent method find in free Sentinel-2 data, and how sensitive is it to the threshold?
2. **RQ2.** Can each result be traced from the catalogue entry to the map, and what does adding a second source take?
3. **RQ3.** At 10 m resolution, what can and cannot be said about orchard-scale change?

## Scope and case regions

The thesis has two case studies in the Alentejo, Portugal. Both compare a summer 2018 image with a summer 2025 image.

- **Alqueva irrigation area.** I measure the change in vegetation (NDVI) between 2018 and 2025. This is the main case, because the orchard expansion there is large and well documented.
- **Neves-Corvo mine.** I measure the change in a bare-soil index around the Neves-Corvo copper and zinc mine. This case tests whether the same method works for a very different kind of change.

Both are checked against the official land-use map COS for 2018 and 2025. I also checked the main method in several ways. I used a second farming area chosen by a rule fixed in advance, a second mine (Aljustrel), other satellites, other image dates and a trained model. These are reported as checks of the main method, not as separate studies.

Everything in the thesis uses public data. Farm-level data from private sources are not used.

## Structure of the thesis

Chapter 2 reviews the literature. It covers how satellites measure the surface, how change is detected with an index and a threshold, how a change map can be checked without field data, and what earlier studies found in the Alentejo. Chapter 3 describes the method. Chapter 4 describes the software pipeline and how it keeps each result traceable. Chapter 5 gives the results. Chapter 6 discusses what they mean and where they stop. Chapter 7 answers the research questions and lists the next steps.
