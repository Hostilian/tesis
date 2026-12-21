# T34 orthophoto visual check: sampling rule (written before any chip was viewed)

- Image: DGT OrtoSat 2023, 30 cm true colour (`ortos-rgb`, OGC API Maps on ogcapi.dgterritorio.gov.pt).
  The 2018 and 2025 orthophoto collections (`ortos2018-rgb`, `ortos2025-rgb`) returned HTTP 500 on 19-20 Dec 2026, so only 2023 is used.
- Seed 34 (numpy default_rng). Strata and sizes, drawn without replacement:
  - A: 30 increase patches, from the 182 in `patches.geojson`.
  - B: 15 decrease patches, from the 26.
  - C: 20 OSM orchard/vineyard fields of at least 1 ha that are not permanent crop in COS 2018 and have under 10% of their area flagged increase ("missed new fields"), from `T34_osm_fields.csv`.
  - D: 20 random grid pixels that are not flagged and not COS 2018 water, each shown as a 100 m square.
- One label per chip, for the area inside the yellow outline, on the 2023 image only:
  - `rows` = regular tree or vine rows (orchard, olive, almond, vineyard), young or mature, cover most of the outline
  - `partial` = rows cover part (roughly 10-50%) of the outline
  - `none` = no tree or vine rows (bare soil, annual crop, pasture, water, built-up, scattered montado trees)
  - `unclear` = cannot tell at this scale
- Labels are a visual interpretation by the AI analyst, not a field survey. Chips are shown with their stratum hidden behind a shuffled chip number; the key is saved separately.
