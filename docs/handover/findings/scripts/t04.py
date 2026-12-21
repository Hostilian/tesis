"""T04: Sentinel-1 RTC VV/VH log-ratio change vs NDVI flag, Alqueva box."""
import json, sys, time, platform, subprocess
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
REPO = Path(sys.argv[1]); OUT = Path(sys.argv[2])
sys.path.insert(0, str(REPO))
from pipeline.src.provider_pc import open_pc_catalog, fetch_sas_token, sign_href
import rasterio
from rasterio.enums import Resampling
from rasterio.vrt import WarpedVRT
from rasterio.crs import CRS
from affine import Affine
from scipy import ndimage

t0 = time.time()
bbox = [-8.042, 37.907, -7.928, 37.997]
S2 = {"before": datetime(2018, 8, 18, 11, 30, 43, tzinfo=timezone.utc), "after": datetime(2025, 8, 21, 11, 31, 3, tzinfo=timezone.utc)}
m = np.load(OUT/"ndvi_mask.npz")
ndvi_chg = m["inc"] | m["dec"]; ndvi_joint = m["joint"]
crs = CRS.from_string(str(m["crs"])); tr = Affine(*m["transform"]); shape = ndvi_chg.shape
cat = open_pc_catalog(); token = fetch_sas_token("sentinel-1-rtc")

def search(d):
    win = f"{(d.replace(day=1)).date()}/{d.replace(month=d.month+1, day=30).date()}"
    its = list(cat.search(collections=["sentinel-1-rtc"], bbox=bbox, datetime=f"{d.date().replace(day=1)}/{d.date().replace(month=9, day=30)}" if False else
          f"{(d - __import__('datetime').timedelta(days=30)).date()}/{(d + __import__('datetime').timedelta(days=30)).date()}").items())
    rows = []
    for it in its:
        p = it.properties; dt = datetime.fromisoformat(p["datetime"].replace("Z", "+00:00"))
        rows.append(dict(item=it, id=it.id, dt=dt, gap_days=round((dt - d).total_seconds()/86400, 2),
                         orbit=p.get("sat:relative_orbit"), state=p.get("sat:orbit_state"), platform=p.get("platform"),
                         pols=p.get("sar:polarizations")))
    return sorted(rows, key=lambda r: abs(r["gap_days"]))
cand = {k: search(d) for k, d in S2.items()}
for k, rows in cand.items():
    print(k, [(r["id"][:40], r["gap_days"], r["orbit"], r["state"]) for r in rows[:10]], flush=True)
nearest_any = {k: rows[0] for k, rows in cand.items()}
# Change detection needs the same viewing geometry: pick the same-orbit, same-pass pair
# that minimises the larger of the two date gaps; also report the nearest scene of any geometry.
best = None
for b in cand["before"]:
    for a in cand["after"]:
        if (b["orbit"], b["state"]) == (a["orbit"], a["state"]) and "VH" in (b["pols"] or []) and "VH" in (a["pols"] or []):
            score = max(abs(b["gap_days"]), abs(a["gap_days"]))
            if best is None or score < best[0]: best = (score, b, a)
_, sb, sa = best
env = rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif,.tiff", GDAL_HTTP_MAX_RETRY="4", GDAL_HTTP_RETRY_DELAY="2")
def read(row, pol):
    with env, rasterio.open(sign_href(row["item"].assets[pol.lower()].href, token)) as ds:
        with WarpedVRT(ds, crs=crs, transform=tr, width=shape[1], height=shape[0], resampling=Resampling.bilinear, src_nodata=ds.nodata) as v:
            a = v.read(1).astype("float64")
    a[~np.isfinite(a) | (a <= 0)] = np.nan
    return a
lin = {(k, pol): read(r, pol) for k, r in (("before", sb), ("after", sa)) for pol in ("VV", "VH")}
print("read", round(time.time()-t0, 1), flush=True)
def boxcar(a, n=5):
    ok = np.isfinite(a); s = ndimage.uniform_filter(np.where(ok, a, 0), n); c = ndimage.uniform_filter(ok.astype(float), n)
    with np.errstate(invalid="ignore", divide="ignore"): out = s / c
    out[~ok] = np.nan; return out
target_share = float(ndvi_chg[ndvi_joint].mean())
def evaluate(lr, label):
    joint = np.isfinite(lr) & ndvi_joint
    a = np.abs(lr[joint]); q = float(np.quantile(a, 1 - target_share))
    flag = np.zeros(shape, bool); flag[joint] = np.abs(lr[joint]) > q
    f, n = flag[joint], ndvi_chg[joint]
    inter = int((f & n).sum()); union = int((f | n).sum())
    pf, pn = f.mean(), n.mean(); iou_rand = (pf*pn) / (pf + pn - pf*pn)
    po = float((f == n).mean()); pe = pf*pn + (1-pf)*(1-pn)
    return dict(variant=label, joint_valid_pixels=int(joint.sum()), abs_logratio_cutoff_db=round(q, 3),
                s1_flagged_share=round(float(pf), 6), ndvi_flagged_share=round(float(pn), 6),
                intersection_px=inter, union_px=union, iou=round(inter/union, 4), iou_if_independent=round(float(iou_rand), 4),
                kappa=round((po-pe)/(1-pe), 4),
                share_of_ndvi_flags_also_s1=round(inter/int(n.sum()), 4),
                logratio_median_db=round(float(np.median(lr[joint])), 3))
def lr(pol, filt=False):
    b, a = lin[("before", pol)], lin[("after", pol)]
    if filt: b, a = boxcar(b), boxcar(a)
    with np.errstate(invalid="ignore", divide="ignore"): return 10*np.log10(a/b)
res = []
for filt in (False, True):
    tag = " (5x5 boxcar)" if filt else " (no speckle filter)"
    vv, vh = lr("VV", filt), lr("VH", filt)
    res.append(evaluate(vv, "VV" + tag)); res.append(evaluate(vh, "VH" + tag))
    res.append(evaluate(np.sqrt(vv**2 + vh**2), "VV+VH magnitude" + tag))
for r in res: print(r, flush=True)
def sc(r): return dict(id=r["id"], datetime=r["dt"].isoformat(), gap_days_vs_s2=r["gap_days"], relative_orbit=r["orbit"], orbit_state=r["state"], platform=r["platform"], polarizations=r["pols"])
info = dict(commit=subprocess.check_output(["git","-C",str(REPO),"rev-parse","HEAD"]).decode().strip(), python=platform.python_version(),
    rasterio=rasterio.__version__, gdal=rasterio.__gdal_version__, runtime_s=round(time.time()-t0, 1),
    s2_dates={k: v.isoformat() for k, v in S2.items()}, pair_used={"before": sc(sb), "after": sc(sa)},
    nearest_any_geometry={k: sc(v) for k, v in nearest_any.items()},
    candidates_within_30d={k: [sc(r) for r in rows] for k, rows in cand.items()},
    target_share_from_ndvi=target_share, results=res)
(OUT/"T04_run.json").write_text(json.dumps(info, indent=2, default=str) + "\n")
print("done", round(time.time()-t0, 1))
