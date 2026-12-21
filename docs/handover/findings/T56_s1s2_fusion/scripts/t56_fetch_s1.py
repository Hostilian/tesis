"""T56 step 1: Sentinel-1 RTC, same method as T42_scripts/t42_fetch_s1.py (orbit 45 ascending, 1 Jul-15 Sep,
per-pixel temporal median of linear gamma0, >=3 scenes), on any published grid.

Usage: python3 t56_fetch_s1.py <repo> <grid.json> <bbox as a,b,c,d> <outdir> <case_id>
grid.json = the 'grid' block from <case>_fetch.json (crs, transform, width, height).
"""
import json, sys, time
from pathlib import Path
import numpy as np, rasterio
from rasterio.crs import CRS
from rasterio.enums import Resampling
from rasterio.transform import Affine
from rasterio.vrt import WarpedVRT

REPO = Path(sys.argv[1]).resolve(); GRID = json.loads(Path(sys.argv[2]).read_text())
BBOX = [float(v) for v in sys.argv[3].split(",")]; OUT = Path(sys.argv[4]).resolve(); CASE = sys.argv[5]
OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(REPO))
from pipeline.src.provider_pc import open_pc_catalog, fetch_sas_token, sign_href  # noqa: E402

T0 = time.time()
CRS_ = CRS.from_string(GRID["crs"]); TR = Affine(*GRID["transform"]); W, H = GRID["width"], GRID["height"]
WINDOWS = {2018: "2018-07-01/2018-09-15", 2025: "2025-07-01/2025-09-15"}
cat = open_pc_catalog(); token = fetch_sas_token("sentinel-1-rtc")
env = rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif,.tiff",
                   GDAL_HTTP_MAX_RETRY="5", GDAL_HTTP_RETRY_DELAY="3")

def read(item, pol):
    with env, rasterio.open(sign_href(item.assets[pol.lower()].href, token)) as ds:
        with WarpedVRT(ds, crs=CRS_, transform=TR, width=W, height=H, resampling=Resampling.bilinear,
                       src_nodata=ds.nodata) as v:
            a = v.read(1).astype("float32")
    a[~np.isfinite(a) | (a <= 0)] = np.nan
    return a

info = {"case_id": CASE, "bbox": BBOX, "grid": GRID, "windows": WINDOWS, "years": {}}
stack = {}
for y, win in WINDOWS.items():
    items = list(cat.search(collections=["sentinel-1-rtc"], bbox=BBOX, datetime=win).items())
    use = sorted([i for i in items if i.properties.get("sat:relative_orbit") == 45
                  and i.properties.get("sat:orbit_state") == "ascending"
                  and "VH" in (i.properties.get("sar:polarizations") or [])], key=lambda i: i.properties["datetime"])
    per = {"VV": [], "VH": []}; used = []
    for it in use:
        vh = read(it, "VH"); cover = float(np.isfinite(vh).mean())
        used.append(dict(id=it.id, dt=it.properties["datetime"], valid_share_on_grid=round(cover, 4)))
        if cover == 0:
            continue
        per["VV"].append(read(it, "VV")); per["VH"].append(vh)
        print(y, it.id, round(cover, 4), round(time.time() - T0, 1), flush=True)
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
        arr = np.stack(dstack); n = np.isfinite(arr).sum(0)
        with np.errstate(all="ignore"):
            med = np.nanmedian(arr, 0).astype("float32")
        med[n < 3] = np.nan
        stack[f"med{y}_{pol}"] = med; stack[f"n{y}_{pol}"] = n.astype("uint8")
    info["years"][y] = {"orbit45_asc_used": used, "distinct_dates": sorted(days), "n_dates": len(days),
                        "median_valid_share": float(np.isfinite(stack[f"med{y}_VH"]).mean())}
info["runtime_s"] = round(time.time() - T0, 1)
np.savez_compressed(OUT / f"{CASE}_s1_stack.npz", **stack)
(OUT / f"{CASE}_s1_fetch.json").write_text(json.dumps(info, indent=1, default=str))
print("done", info["runtime_s"], {y: info["years"][y]["n_dates"] for y in info["years"]})
