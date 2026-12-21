"""T51 step 0 (runs in GitHub Actions): fetch USDA CDL for the San Joaquin Valley, score candidate cells, clip CDL.

Implements T51_rule.md "Box selection" steps 1-3 and the permutation of step 4 (seed 51). The Sentinel-2 part of
step 4 runs elsewhere. Writes into <outdir>: cells.csv (every candidate cell with its CDL statistics and eligibility),
order.json (eligible cells in permuted order), cdl_<cell>_<year>.tif (30 m CDL clips of the first 16 cells in that
order, 1 km margin), fetch.json (sources, sha256, timings).

Usage: python t51_cdl.py <outdir>
"""
import hashlib, json, re, sys, time, zipfile
from pathlib import Path

import numpy as np
import rasterio
import requests
from pyproj import Transformer
from rasterio.windows import from_bounds

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
YEARS = [2017, 2018, 2024, 2025]
LON0, LON1, LAT0, LAT1, DLON, DLAT = -121.30, -118.70, 35.00, 37.80, 0.114, 0.090
P = [66, 67, 68, 69, 71, 72, 74, 75, 76, 77, 204, 210, 211, 212, 215, 217, 218, 220, 223]
WT = [83, 111]
AG = list(range(1, 62)) + list(range(66, 78)) + list(range(204, 255))
T0 = time.time()
to5070 = Transformer.from_crs(4326, 5070, always_xy=True).transform
log = {"years": {}, "rule": "T51_rule.md sha256 9ef79e60ad8c663b7862dc2b7bc463e7e0871eea875295baf4fa01ea74ca0257"}


def bounds5070(lon0, lat0, lon1, lat1, pad=0.0):
    xs, ys = [], []
    for t in np.linspace(0, 1, 21):
        for lo, la in ((lon0 + t * (lon1 - lon0), lat0), (lon0 + t * (lon1 - lon0), lat1),
                       (lon0, lat0 + t * (lat1 - lat0)), (lon1, lat0 + t * (lat1 - lat0))):
            x, y = to5070(lo, la); xs.append(x); ys.append(y)
    return min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def fetch_region(year):
    """Region clip of CDL `year` as a local GeoTIFF. CropScape service first, national zip as fallback."""
    dst = Path(f"/tmp/cdl_region_{year}.tif")
    b = bounds5070(LON0, LAT0, LON1, LAT1, pad=3000)
    rec = {"bounds_5070": b}
    try:
        url = "https://nassgeodata.gmu.edu/axis2/services/CDLService/GetCDLFile"
        r = requests.get(url, params={"year": year, "bbox": ",".join(f"{v:.0f}" for v in b)}, timeout=600)
        r.raise_for_status()
        m = re.search(r"<returnURL>(.*?)</returnURL>", r.text)
        if not m:
            raise RuntimeError(r.text[:300])
        with requests.get(m.group(1), stream=True, timeout=1200) as g:
            g.raise_for_status()
            with open(dst, "wb") as f:
                for ch in g.iter_content(1 << 20):
                    f.write(ch)
        rec.update(source="CropScape GetCDLFile", url=m.group(1))
    except Exception as e:  # noqa: BLE001
        rec["cropscape_error"] = str(e)[:300]
        zurl = f"https://www.nass.usda.gov/Research_and_Science/Cropland/Release/datasets/{year}_30m_cdls.zip"
        zp = Path(f"/tmp/{year}_30m_cdls.zip")
        with requests.get(zurl, stream=True, timeout=3600) as g:
            g.raise_for_status()
            with open(zp, "wb") as f:
                for ch in g.iter_content(1 << 22):
                    f.write(ch)
        rec.update(source="NASS national zip", url=zurl, zip_sha256=sha(zp))
        with zipfile.ZipFile(zp) as z:
            name = next(n for n in z.namelist() if n.lower().endswith(".tif"))
            z.extract(name, "/tmp/cdlzip")
            src = Path("/tmp/cdlzip") / name
            for n in z.namelist():
                if n.lower().endswith((".tif.ovr", ".aux.xml")):
                    pass
        zp.unlink()
        with rasterio.open(src) as ds:
            w = from_bounds(*b, transform=ds.transform).round_offsets().round_lengths()
            a = ds.read(1, window=w)
            prof = ds.profile.copy()
            prof.update(width=a.shape[1], height=a.shape[0], transform=ds.window_transform(w),
                        compress="deflate", tiled=True, blockxsize=512, blockysize=512, driver="GTiff")
            prof.pop("photometric", None)
        with rasterio.open(dst, "w", **prof) as o:
            o.write(a, 1)
        src.unlink()
    rec["region_sha256"] = sha(dst)
    return dst, rec


arr, prof = {}, None
for y in YEARS:
    try:
        p, rec = fetch_region(y)
        with rasterio.open(p) as ds:
            if str(ds.crs).upper().find("5070") < 0 and ds.crs.to_epsg() != 5070:
                rec["crs_note"] = str(ds.crs)
            if prof is None:
                prof = ds.profile.copy(); tr0 = ds.transform; shape0 = (ds.height, ds.width); crs0 = ds.crs
                arr[y] = ds.read(1)
            else:
                # align to the first year's grid (CDL years share the national 30 m grid)
                w = from_bounds(*rasterio.transform.array_bounds(*shape0, tr0), transform=ds.transform)
                arr[y] = ds.read(1, window=w.round_offsets().round_lengths(), boundless=True, fill_value=0,
                                 out_shape=shape0)
            rec.update(shape=[ds.height, ds.width], transform=list(ds.transform)[:6], crs=str(ds.crs))
    except Exception as e:  # noqa: BLE001
        rec = {"error": str(e)[:500]}
    log["years"][str(y)] = rec
    print(y, json.dumps(rec)[:300], round(time.time() - T0), flush=True)

target_year = 2025 if 2025 in arr else 2024
log["target_year"] = target_year
H, W = shape0
to4326 = Transformer.from_crs(crs0, 4326, always_xy=True).transform
ni = int(np.floor((LON1 - LON0) / DLON + 1e-9)); nj = int(np.floor((LAT1 - LAT0) / DLAT + 1e-9))
K = ni * nj
n, nag, nd, nnew, nP18 = (np.zeros(K) for _ in range(5))
xc = tr0.c + (np.arange(W) + 0.5) * tr0.a
for r0 in range(0, H, 500):
    rr = np.arange(r0, min(H, r0 + 500))
    yc = tr0.f + (rr + 0.5) * tr0.e
    X, Y = np.meshgrid(xc, yc)
    lon, lat = to4326(X, Y)
    ci = np.floor((lon - LON0) / DLON).astype(int); cj = np.floor((lat - LAT0) / DLAT).astype(int)
    ok = (ci >= 0) & (ci < ni) & (cj >= 0) & (cj < nj)
    cid = (cj * ni + ci)[ok]
    a18 = arr[2018][rr][ok]; aT = arr[target_year][rr][ok]
    isP18 = np.isin(a18, P); D30 = ~isP18 & ~np.isin(a18, WT)
    n += np.bincount(cid, minlength=K); nag += np.bincount(cid, np.isin(a18, AG), minlength=K)
    nd += np.bincount(cid, D30, minlength=K); nnew += np.bincount(cid, D30 & np.isin(aT, P), minlength=K)
    nP18 += np.bincount(cid, isP18, minlength=K)
cells = []
for j in range(nj):
    for i in range(ni):
        k = j * ni + i
        lo, la = LON0 + DLON * i, LAT0 + DLAT * j
        ag = nag[k] / n[k] if n[k] else 0.0
        new = nnew[k] / nd[k] if nd[k] else 0.0
        cells.append({"cell": f"i{i:02d}j{j:02d}", "i": i, "j": j, "bbox": [round(lo, 3), round(la, 3), round(lo + DLON, 3), round(la + DLAT, 3)],
                      "n30": int(n[k]), "ag_share_2018": round(float(ag), 4), "perm_share_2018": round(float(nP18[k] / n[k]) if n[k] else 0.0, 4),
                      "new_perm_share_D30": round(float(new), 4), "eligible": bool(n[k] > 0 and ag >= 0.60 and new >= 0.05)})
elig = [c for c in cells if c["eligible"]]
perm = np.random.default_rng(51).permutation(len(elig))
order = [elig[p]["cell"] for p in perm]
with open(OUT / "cells.csv", "w") as f:
    keys = ["cell", "i", "j", "bbox", "n30", "ag_share_2018", "perm_share_2018", "new_perm_share_D30", "eligible"]
    f.write(",".join(keys) + "\n")
    for c in cells:
        f.write(",".join('"' + " ".join(map(str, c[k])) + '"' if k == "bbox" else str(c[k]) for k in keys) + "\n")
(OUT / "order.json").write_text(json.dumps({"n_cells": len(cells), "n_eligible": len(elig), "target_year": target_year,
                                            "order": order, "cells": {c["cell"]: c for c in elig}}, indent=1))
# clips of the first 16 cells in order, 1 km margin
for name in order[:16]:
    c = next(x for x in elig if x["cell"] == name)
    b = bounds5070(*c["bbox"], pad=1000)
    w = from_bounds(*b, transform=tr0).round_offsets().round_lengths()
    r0, c0 = int(w.row_off), int(w.col_off)
    for y, a in arr.items():
        sub = a[r0:r0 + int(w.height), c0:c0 + int(w.width)]
        pr = prof.copy(); pr.update(width=sub.shape[1], height=sub.shape[0], transform=rasterio.windows.transform(w, tr0),
                                     compress="deflate", tiled=False, driver="GTiff", count=1, dtype="uint8")
        for k in ("blockxsize", "blockysize", "photometric"):
            pr.pop(k, None)
        with rasterio.open(OUT / f"cdl_{name}_{y}.tif", "w", **pr) as o:
            o.write(sub, 1)
log["n_eligible"] = len(elig); log["runtime_s"] = round(time.time() - T0)
log["versions"] = {"numpy": np.__version__, "rasterio": rasterio.__version__}
(OUT / "fetch.json").write_text(json.dumps(log, indent=1))
print("eligible", len(elig), "of", len(cells), "first", order[:8])
