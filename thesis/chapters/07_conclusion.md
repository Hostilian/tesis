# Chapter 7: Conclusion

This thesis tested whether free satellite data and open APIs can map surface change in a way that anyone can trace and repeat. I used two Sentinel-2 images per case, a threshold set by a fixed rule, and the Portuguese land-use map as a second opinion.

## Answers to the research questions

**RQ1. How much change can a simple, transparent method find, and how sensitive is it to the threshold?**

At Alqueva the method found about 2,260 ha of vegetation increase between 2018 and 2025 (block-bootstrap interval 1,817 to 2,708 ha). Where it flags an increase, COS mostly agrees that the land became permanent crop (precision 0.81), but it finds fewer than half of the new permanent crop in COS (recall 0.44). The result is very sensitive to the threshold and to the image dates: across 84 date pairs the increase ran from 1,722 to 2,753 ha. At Neves-Corvo the method found 327 ha of bare-soil increase, but only after a median correction. It did not find new mining reliably and did not transfer to a second mine.

**RQ2. Can each result be traced from the catalogue entry to the map, and what does adding a second source take?**

Yes. Each number traces to a run record with the image IDs, the code commit and output hashes, and an independent re-implementation and a second image provider gave the same numbers. Adding a second source took little code, because the window, grid and record format were fixed. The real cost was interpreting disagreements, such as Landsat at Neves-Corvo.

**RQ3. At 10 m, what can and cannot be said about orchard-scale change?**

At 10 m, two summer images can show where large blocks of orchard became greener. They cannot reliably show young plantings, they cannot tell a new orchard from an old one that grew, and they confuse summer crops with orchards. A model that uses the whole yearly series does much better in the same region, with F1 0.93 against COS and 0.87 against OpenStreetMap. But it needs a map to learn from, and it did worse outside the Alentejo.

## What this means

Free data are enough to see where the land changed and to put an honest range on how much. They are not enough, on their own, to say what the land became or why. The most useful thing a free pipeline can give is not one number but a number with its rule, its interval and its record.

## Next steps

1. Label the blind accuracy sample and report an accuracy-adjusted area.
2. Check the flags against the 2018 and 2025 national orthophotos.
3. Test the mining method on more mines before using it.
4. Reconcile the two water estimates with orchard age and higher-resolution evapotranspiration.
5. Search Scopus and Web of Science to confirm the gaps in the literature.
