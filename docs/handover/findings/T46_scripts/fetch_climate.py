"""T46: fetch daily weather for the two study boxes from NASA POWER zarr stores on AWS
(public, anonymous). Writes one CSV per box with raw daily values.

Sources (s3://nasa-power, us-west-2, read over HTTPS):
  merra2/temporal/power_merra2_daily_temporal_lst.zarr : T2M_MAX, T2M_MIN, T2MDEW, WS2M, PRECTOTCORR
  syn1deg/temporal/power_syn1deg_daily_temporal_lst.zarr : ALLSKY_SFC_SW_DWN (MJ m-2 d-1 or kWh; checked below)
  imerg/temporal/power_imerg_daily_temporal_utc.zarr  : IMERG_PRECTOT
Usage: python fetch_climate.py OUTDIR
"""
import sys, json, datetime as dt
import numpy as np, pandas as pd, xarray as xr

BASE = "https://nasa-power.s3.us-west-2.amazonaws.com/"
STORES = {
    "merra2": ("merra2/temporal/power_merra2_daily_temporal_lst.zarr",
               ["T2M_MAX", "T2M_MIN", "T2MDEW", "WS2M", "PRECTOTCORR"]),
    "syn1deg": ("syn1deg/temporal/power_syn1deg_daily_temporal_lst.zarr", ["ALLSKY_SFC_SW_DWN"]),
    "imerg": ("imerg/temporal/power_imerg_daily_temporal_utc.zarr", ["IMERG_PRECTOT"]),
}
BOXES = {  # bbox W,S,E,N from pipeline/case_studies/*.json (T10 for box 2)
    "alqueva_olive": [-8.042, 37.907, -7.928, 37.997],
    "alentejo_box2": [-8.384, 37.907, -8.270, 37.997],
}
T0, T1 = "2015-01-01", "2025-12-31"

def main(out):
    meta = {"retrieved_at": dt.datetime.now(dt.UTC).isoformat(), "base": BASE, "stores": {}, "boxes": {}}
    for box, (w, s, e, n) in BOXES.items():
        lat, lon = (s + n) / 2, (w + e) / 2
        cols = {}
        meta["boxes"][box] = {"centroid": [lon, lat], "cells": {}}
        for key, (path, vars_) in STORES.items():
            ds = xr.open_zarr(BASE + path, consolidated=True)
            p = ds.sel(lat=lat, lon=lon, method="nearest").sel(time=slice(T0, T1))
            meta["boxes"][box]["cells"][key] = [float(p.lon), float(p.lat)]
            for v in vars_:
                da = p[v].load()
                meta["stores"].setdefault(key, {})[v] = {"units": da.attrs.get("units"), "long_name": da.attrs.get("long_name")}
                s_ = da.to_series()
                s_.index = pd.to_datetime(s_.index).normalize()
                cols[v] = s_
        df = pd.DataFrame(cols)
        df.index.name = "date"
        df.to_csv(f"{out}/T46_daily_{box}.csv", float_format="%.4f")
        print(box, df.shape, df.index.min(), df.index.max())
    json.dump(meta, open(f"{out}/T46_climate_fetch.json", "w"), indent=1)

if __name__ == "__main__":
    main(sys.argv[1])
