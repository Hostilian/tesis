"""T47 step 7: score the frozen M1 flags on W (T47_ml_rule.md), next to P2 on the same pixels.

Usage: python -I -W ignore t47_ml_score.py <T47_masks.npz> <T47_ml_W.npz> <T47_stack.npz> <cos dir> <outdir>
"""
import json, sys
from pathlib import Path
import numpy as np
from shapely.geometry import shape
from shapely.ops import transform as stransform
from pyproj import Transformer
from rasterio.features import rasterize
from rasterio.transform import Affine

M = np.load(sys.argv[1]); ML = np.load(sys.argv[2]); ST = np.load(sys.argv[3]); COS = Path(sys.argv[4]); OUT = Path(sys.argv[5])
X0, X1, Y0, Y1 = 560000.0, 609780.0, 4190220.0, 4250000.0
P2, D, HO, tgt, est = M["P2"], M["D"], M["HO"], M["c25perm"], M["est"]
F = ML["flag"]; H, W = F.shape
tf = Transformer.from_crs(4326, 32629, always_xy=True).transform
shapes = []
for f in json.loads((COS / "cos2023v1_perm_water_W.geojson").read_text())["features"]:
    if f["properties"]["cos23_n4_c"].startswith("2.2"):
        shapes.append((stransform(tf, shape(f["geometry"])), 1))
c23 = rasterize(shapes, out_shape=(H, W), transform=Affine(10, 0, X0, 0, -10, Y1), dtype="uint8").astype(bool)

def mets(tp, fp, fn, tn):
    P = tp / (tp + fp); R = tp / (tp + fn); n = tp + fp + fn + tn; po = (tp + tn) / n
    pe = ((tp + fp) * (tp + fn) + (fn + tn) * (fp + tn)) / n / n
    return dict(P=round(P, 4), R=round(R, 4), F1=round(2 * P * R / (P + R), 4), OA=round(po, 4),
                OA_majority=round(max(tp + fn, fp + tn) / n, 4), kappa=round((po - pe) / (1 - pe), 4),
                flagged_ha=round((tp + fp) / 100, 1), target_ha=round((tp + fn) / 100, 1))
yy, xx = np.mgrid[0:H, 0:W]
bid2 = (yy // 200) * ((W + 199) // 200) + (xx // 200); bid10 = (yy // 1000) * ((W + 999) // 1000) + (xx // 1000); del yy, xx
def bc(flag, dom, t, bid):
    nb = int(bid.max()) + 1
    return {k: np.bincount(bid[dom & m], minlength=nb).astype("int64") for k, m in
            (("tp", flag & t), ("fp", flag & ~t), ("fn", ~flag & t), ("tn", ~flag & ~t))}
def tot(b, s=None):
    return [int(b[k].sum() if s is None else b[k][s].sum()) for k in ("tp", "fp", "fn", "tn")]
def f1(c):
    return 2 * c[0] / (2 * c[0] + c[1] + c[2])

res = {}
for scope, dom, t in (("all_heldout", HO, tgt), ("established_by_2023", HO & ~(tgt & ~c23), tgt & c23)):
    bm, bp = bc(F, dom, t, bid2), bc(P2, dom, t, bid2)
    ids = np.flatnonzero(sum(bm.values()) > 0); rng = np.random.default_rng(47); fm, fp_, dd = [], [], []
    for _ in range(1000):
        s = rng.choice(ids, ids.size, replace=True); a, b = f1(tot(bm, s)), f1(tot(bp, s))
        fm.append(a); fp_.append(b); dd.append(a - b)
    q = lambda v: [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)]
    res[scope] = {"M1": dict(mets(*tot(bm)), F1_95ci=q(fm)), "P2": dict(mets(*tot(bp)), F1_95ci=q(fp_)),
                  "dF1_M1_minus_P2_95ci": q(dd), "n_blocks_2km": int(ids.size)}
    print(scope, res[scope], flush=True)
m = tgt & HO
res["recall_by_cos2023_status"] = {
    "perm_in_cos2023": {"ha": round((m & c23).sum() / 100, 1), "M1": round(float((F & m & c23).sum() / (m & c23).sum()), 4),
                        "P2": round(float((P2 & m & c23).sum() / (m & c23).sum()), 4)},
    "new_in_cos2025_only": {"ha": round((m & ~c23).sum() / 100, 1), "M1": round(float((F & m & ~c23).sum() / (m & ~c23).sum()), 4),
                            "P2": round(float((P2 & m & ~c23).sum() / (m & ~c23).sum()), 4)}}
b = bc(F, HO, tgt, bid10); cells = []
for i in range(int(bid10.max()) + 1):
    c = [int(b[k][i]) for k in ("tp", "fp", "fn", "tn")]
    if c[0] + c[2] >= 5000:
        cells.append(dict(cell=i, row=i // 5, col=i % 5, **mets(*c)))
res["cells_10km_M1"] = cells
f = [c["F1"] for c in cells]
res["cells_10km_M1_summary"] = dict(n=len(f), F1_min=min(f), F1_median=float(np.median(f)), F1_max=max(f))
res["pre2018_perm_flag_share_M1"] = round(float((F & M["c18perm"] & ML["joint"] & ~ML["water"]).sum() / (M["c18perm"] & ML["joint"] & ~ML["water"]).sum()), 4)
# cohorts for M1 flags (T47 establishment definition, recomputed for M1 flags)
nd = {y: np.where(ST[f"ndvi{y}"] == -32768, np.nan, ST[f"ndvi{y}"] / 1e4).astype("float32") for y in range(2018, 2026)}
g = {y: nd[y] - nd[2018] for y in range(2019, 2026)}
e = np.zeros((H, W), "int16")
for Y in range(2019, 2026):
    ok = F.copy()
    with np.errstate(invalid="ignore"):
        for Z in range(Y, 2026):
            ok &= ~(np.isfinite(g[Z]) & (g[Z] <= 0.08))
        ok &= np.isfinite(g[Y]) & (g[Y] > 0.08)
    e[(e == 0) & ok] = Y
coh = []
for Y in list(range(2019, 2026)) + [0]:
    mm = (e == Y) & F & D
    coh.append(dict(year=Y if Y else "no_persistent_gain", ha=round(mm.sum() / 100, 1),
                    ha_cos25perm=round((mm & tgt).sum() / 100, 1),
                    median_g2025=round(float(np.nanmedian(g[2025][mm])), 4) if mm.any() else None))
res["cohorts_M1_D"] = coh
res["W_totals_D"] = dict(M1_flag_ha=round((F & D).sum() / 100, 1), P2_flag_ha=round((P2 & D).sum() / 100, 1),
                         cos_new_perm_ha=round((tgt & D).sum() / 100, 1))
np.savez_compressed(OUT / "T47_ml_est.npz", est_M1=e)
(OUT / "T47_ml_scores.json").write_text(json.dumps(res, indent=1, default=str))
print(json.dumps({k: res[k] for k in ("recall_by_cos2023_status", "cells_10km_M1_summary", "pre2018_perm_flag_share_M1", "cohorts_M1_D", "W_totals_D")}, indent=1, default=str))
