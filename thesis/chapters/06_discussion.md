# Chapter 6: Discussion

## What the simple method can and cannot do

The threshold method found about 2,260 ha of increase in vegetation at Alqueva between 2018 and 2025. When it flags an increase, COS usually agrees that the land became permanent crop (precision 0.81). But it misses more than half of the new permanent crop that COS maps (recall 0.44). So the method is cautious: what it shows is mostly real, and it leaves a lot out.

Three results explain most of what it leaves out.

1. **Young orchards are not green yet.** A new almond or olive planting covers little of the ground in its first years. In August its NDVI can be lower than the summer crop that grew there before. In box 2, 82 % of the OpenStreetMap orchards that the method flagged as decrease fit exactly this pattern. Radar did not fix this either.
2. **Existing orchards also got greener.** A quarter of the stable permanent crop was flagged as increase. Two dates cannot tell "new orchard" from "old orchard that grew".
3. **Summer crops look like change.** The decrease patches at Alqueva were mostly annual cropland in 2018, not orchards that were removed. Irrigated summer crops make the 2018 image greener in places, and the seasonal increase pixels agree with COS much less often than the stable ones.

All three come from the same root. Two images, one in each year, show that the surface signal changed. They do not show what the land is.

## The threshold is a choice

I set the threshold with a rule fixed before looking at the change map: the 99th percentile of the difference in a 20-day control pair. This makes the choice repeatable and stops me from tuning it to get a nicer map. But it does not make it correct.

The sensitivity curve has no flat part. Moving the threshold from 0.30 to 0.25 adds about five percentage points of flagged pixels. Moving the image dates moves the control-derived threshold between 0.25 and 0.40, and the increase area between 1,722 and 2,753 ha. Box 2 shows the same thing from the other side: its higher F1 came from its lower threshold, not from the landscape.

So the honest way to report the Alqueva result is as a range with its rule attached, not as one number. The block-bootstrap interval of 1,817 to 2,708 ha and the date range of 1,722 to 2,753 ha are close to each other, and both are wide.

## COS is another map

Every agreement figure in this thesis compares two maps. COS is drawn by people from orthophotos and has a minimum mapping unit, so small parcels and recent changes can be missing or late. A pixel where my method and COS disagree may be my error, COS's error, or both.

This matters for how the numbers are read. An F1 of 0.57 does not mean the method is right 57 % of the time. It means that the two maps overlap to that degree for this class. No accuracy-adjusted area exists yet. That needs a sample of pixels labelled blind by a person, following the good-practice design for land-change area estimation [R263]. The sample is designed, but it is not labelled.

The trained model M1 has the same limit in a stronger form. It learned from COS, so its high COS score partly measures how well it learned COS. That is why I also scored it against OpenStreetMap orchard outlines, which it never saw. There it still beat every rule, with F1 0.87 at Alqueva.

## The mine case

Neves-Corvo is a warning about methods that look fine on one case. The bare-soil increase there exists only after I centred the difference on the median. Without centring, two independent sensors agree that the whole scene changed and the mine did not stand out.

The agreement with the COS mining class (F1 0.49) also needs care. It shows that the flagged increase lies mostly on land that is mining in 2025. It does not show that the method finds new mining: of the small area of new mining, more was flagged as decrease than as increase. And the same method, moved to the Aljustrel mine, flagged only 7.4 % of the mining class. One case with a correction that was added after seeing the data is not a validated mining method.

## Simple rule or trained model

M1 beat the threshold rule by a wide margin in every Alentejo test, and its result barely moved with the image dates. That is a real gain, and it comes from using the whole yearly series instead of two dates.

But it is not free. M1 needs a land-use map to learn from, and its score fell to about 0.55 in California and the Ribatejo. The neural networks I tried did not beat it on every held-out set. For a reader who wants a map of one irrigated area in the Alentejo, M1 is the better tool. For a reader who wants a method that anyone can check by hand in another region, the threshold rule is easier to explain and its weaknesses are easier to see.

## Water

The water figures are where the thesis comes closest to economic evidence, and where the uncertainty is largest. EDIA's allocations put the water demand of the net-new orchard at Alqueva at about 9.7 hm³ per year. Satellite evapotranspiration puts the extra water actually used at 2.3 to 3.0 hm³ per year. That is three to four times lower.

The two are not measuring the same thing. The allocation figure assumes trees at full size and full allocation. Many of the new orchards were young in 2025, and young trees use less water. The satellite figure measures what happened, but at the coarse resolution of MODIS, which mixes orchards with their surroundings. I cannot tell from the data which explanation dominates. What I can say is that the satellite check does not confirm the allocation figure for 2025.

## Comparison with earlier work

Quintela, Campagnolo and Figueira mapped permanent crops in the Alqueva area for 2018 with Sentinel-1 and Sentinel-2 and a random forest, with high overall accuracy [R266]. Their work classifies one year, and their paper lists multi-year validation as future work. This thesis looks at change from 2018 to 2025. Morgado and colleagues described the expansion of irrigated olive groves up to 2017, mostly onto rain-fed annual crops [R264]. This thesis continues that record to 2025, but it does not test what the new orchards replaced.

Most Iberian studies I read use trained classifiers and do not tie the threshold to a no-change control. Few test on a spatially separate area. The control-pair rule, the block bootstrap and the held-out boxes in this thesis try to close that gap. They also show how much the result moves once the test is made stricter.

## Reproducibility as a result

Every number in Chapter 5 can be traced to a run record with the exact images, the code commit and a hash of each output. A second program with no shared code reproduced the key numbers exactly, and so did a second image provider. This is a result in its own right. It answers RQ2 with yes, and it shows the cost: most of the effort went into the records, the checks and the failure handling, not into the method.

## Limitations

- **One window per case and one pair of years.** The second box and the 84 date pairs reduce this, but they do not remove it.
- **No independent truth.** COS and OpenStreetMap are both maps. The blind sample is designed but not labelled.
- **The threshold is a choice.** The rule is fixed, but other rules give other areas.
- **The mine method rests on a correction added after seeing the data.** It did not transfer to Aljustrel.
- **Water figures depend on assumptions.** The two estimates disagree.
- **Cause is not shown.** A flag says where the signal changed, never why.
- **The literature search used Crossref, the web and the Portuguese thesis repository.** Scopus and Web of Science were not searched, so the gaps above are "not found", not "confirmed absent".
