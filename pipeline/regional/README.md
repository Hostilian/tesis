# Alentejo-wide new-orchard run

`alentejo_run.py` maps new permanent crop (new orchards, olive groves and vineyards) between 2018 and 2025 for
every Sentinel-2 tile whose core touches Alentejo NUTS II. It uses two methods side by side:

- **M1**: the frozen LightGBM model from the T45 analysis. It was trained once, on the Alqueva box only, and is
  stored in `models/` with its SHA-256. The run refuses to start if the hash does not match.
- **P2**: the two-year persistence rule, where the NDVI gain over August 2018 must be above 0.08 in both 2024 and 2025.

Each pixel that either method flags gets a year of establishment: the first year its NDVI gain rose above 0.08
and stayed there. Both methods are scored against DGT COS 2025 v1, on land that was not permanent crop in
COS 2018 v4, with 2 km block-bootstrap intervals. The Alqueva box and the second test box are never scored.

## Run it

The GitHub Actions workflow `.github/workflows/alentejo-orchard-run.yml` runs the whole thing unattended. It
starts on a push to a `claude/` branch that changes this folder, or by manual dispatch once the workflow is on
`main`. Each tile is a separate job, and finished tiles are cached, so a failed tile can be re-run on its own. The
rasters (`m1_probability_x250.tif`, `new_orchard_flags.tif`, `establishment_year.tif`) are uploaded as artifacts.
`docs/regional/alentejo_summary.md` is committed back to the branch.

Locally:

```
python -I pipeline/regional/alentejo_run.py plan out
python -I -W ignore pipeline/regional/alentejo_run.py tile 29SNC out            # ~35-40 min per tile, ~8 GB RAM
python -I pipeline/regional/alentejo_run.py aggregate out
```

Smoke test (one sixty-fourth of a tile): `... tile 29SNC out --split 8 --only-sub 55`.

Data: Sentinel-2 L2A COGs (Earth Search v1), DGT COS and CAOP through the DGT OGC API (CC BY 4.0).
No parcels, cadastre or personal data are used.
