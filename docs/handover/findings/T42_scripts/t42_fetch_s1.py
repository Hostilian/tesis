"""T42 step 1: Sentinel-1 RTC (Planetary Computer) orbit-45 ascending, 1 Jul - 15 Sep 2018 and 2025,
temporal median of linear gamma0 per year on the published Alqueva grid, plus the single T04 pair.

Usage: python -I t42_fetch_s1.py <repo> <sentinel-handover dir> <outdir>
Writes <outdir>/T42_s1_stack.npz and <outdir>/T42_s1_fetch.json.
"""
import json
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np
import rasterio
from rasterio.crs import CRS
from rasterio.enums import Resampling
from rasterio.transform import Affine
from rasterio.vrt import WarpedVRT

REPO = Path(sys.argv[1]).resolve()
HO = Path(sys.argv[2]).resolve()
OUT = Path(sys.argv[3]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(REPO))
from pipeline.src.provider_pc import open_pc_catalog, fetch_sas_token, sign_href  # noqa: E402

T0 = time.time()
BBOX = [-8.042, 37.907, -7.928, 37.997]
m = np.load(HO / "ndvi_mask.npz")
CRS_ = CRS.from_string(str(m["crs"]))
TR = Affine(*m["transform"])
H, W = m["joint"].shape
WINDOWS = {2018: "2018-07-01/2018-09-15", 2025: "2025-07-01/2025-09-15"}
T04_PAIR = {2018: "S1B_IW_GRDH_1SDV_20180818T183416_20180818T183441_012321_016B4A_rtc",
            2025: "S1A_IW_GRDH_1SDV_20250823T183513_20250823T183538_060667_078C5F_rtc"}
cat = open_pc_catalog()
token = fetch_sas_token("sentinel-1-rtc")
env = rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif,.tiff",
                   GDAL_HTTP_MAX_RETRY="5", GDAL_HTTP_RETRY_DELAY="3")


def read(item, pol):
    with env, rasterio.open(sign_href(item.assets[pol.lower()].href, token)) as ds:
        with WarpedVRT(ds, crs=CRS_, transform=TR, width=W, height=H, resampling=Resampling.bilinear,
                       src_nodata=ds.nodata) as v:
            a = v.read(1).astype("float32")
    a[~np.isfinite(a) | (a <= 0)] = np.nan
    return a


info = {"bbox": BBOX, "windows": WINDOWS, "geometry": "relative orbit 45, ascending", "years": {}}
stack = {}
for y, win in WINDOWS.items():
    items = list(cat.search(collections=["sentinel-1-rtc"], bbox=BBOX, datetime=win).items())
    allrows = [dict(id=i.id, dt=i.properties["datetime"], orbit=i.properties.get("sat:relative_orbit"),
                    state=i.properties.get("sat:orbit_state"), platform=i.properties.get("platform"),
                    pols=i.properties.get("sar:polarizations")) for i in items]
    use = sorted([i for i in items if i.properties.get("sat:relative_orbit") == 45
                  and i.properties.get("sat:orbit_state") == "ascending"
                  and "VH" in (i.properties.get("sar:polarizations") or [])], key=lambda i: i.properties["datetime"])
    # Several STAC items can be the same acquisition (overlapping slices); keep one per date per pol stack
    per = {"VV": [], "VH": []}
    used = []
    for it in use:
        vv, vh = read(it, "VV"), read(it, "VH")
        cover = float(np.isfinite(vh).mean())
        used.append(dict(id=it.id, dt=it.properties["datetime"], platform=it.properties.get("platform"),
                         valid_share_on_grid=round(cover, 4)))
        if cover == 0:
            continue
        per["VV"].append(vv)
        per["VH"].append(vh)
        print(y, it.id, round(cover, 4), round(time.time() - T0, 1), flush=True)
    # merge slices of the same day (fill NaN) before the temporal median
    days = {}
    for k, u in enumerate([u for u in used if u["valid_share_on_grid"] > 0]):
        days.setdefault(u["dt"][:10], []).append(k)
    for pol in ("VV", "VH"):
        dstack = []
        for d, ks in sorted(days.items()):
            a = per[pol][ks[0]].copy()
            for k in ks[1:]:
                a = np.where(np.isfinite(a), a, per[pol][k])
            dstack.append(a)
        arr = np.stack(dstack)
        n = np.isfinite(arr).sum(0)
        with np.errstate(all="ignore"):
            med = np.nanmedian(arr, 0).astype("float32")
        med[n < 3] = np.nan
        stack[f"med{y}_{pol}"] = med
        stack[f"n{y}_{pol}"] = n.astype("uint8")
    t04 = [i for i in items if i.id == T04_PAIR[y]]
    for pol in ("VV", "VH"):
        stack[f"t04_{y}_{pol}"] = read(t04[0], pol)
    info["years"][y] = {"all_items_in_window": allrows, "orbit45_asc_used": used, "distinct_dates": sorted(days),
                        "n_dates": len(days),
                        "median_valid_share": float(np.isfinite(stack[f"med{y}_VH"]).mean()),
                        "min_scenes_per_px_on_valid": int(stack[f"n{y}_VH"][np.isfinite(stack[f"med{y}_VH"])].min())}
info["t04_pair"] = T04_PAIR
info["runtime_s"] = round(time.time() - T0, 1)
info["rasterio"] = rasterio.__version__
info["gdal"] = rasterio.__gdal_version__
info["queried_utc"] = datetime.utcnow().isoformat(timespec="seconds")
np.savez_compressed(OUT / "T42_s1_stack.npz", **stack)
(OUT / "T42_s1_fetch.json").write_text(json.dumps(info, indent=1, default=str))
print("done", info["runtime_s"], {y: info["years"][y]["n_dates"] for y in info["years"]})
