"""T47 step 4: timing check of establishment years against COS 2023, and detection by COS 2025 class.

Usage: python -I -W ignore t47_extra.py <workdir/out with T47_masks.npz> <cos dir> <cos tag> <outdir>
"""
import json, sys
from pathlib import Path
import numpy as np
from shapely.geometry import shape
from shapely.ops import transform as stransform
from pyproj import Transformer
from rasterio.features import rasterize
from rasterio.transform import Affine

M = np.load(Path(sys.argv[1]) / "T47_masks.npz"); COSDIR = Path(sys.argv[2]); TAG = sys.argv[3]; OUT = Path(sys.argv[4])
X0, X1, Y0, Y1 = 560000.0, 609780.0, 4190220.0, 4250000.0
TR = Affine(10, 0, X0, 0, -10, Y1)
P2, D, HO, c25, est = M["P2"], M["D"], M["HO"], M["c25perm"], M["est"]
H, W = P2.shape
tf = Transformer.from_crs(4326, 32629, always_xy=True).transform

def raster_codes(col, key, keep):
    fc = json.loads((COSDIR / f"{col}_perm_water_{TAG}.geojson").read_text())
    codes = sorted({f["properties"][key] for f in fc["features"] if keep(f["properties"][key])})
    lut = {c: i + 1 for i, c in enumerate(codes)}
    shapes = []
    for f in fc["features"]:
        c = f["properties"][key]
        if keep(c):
            g = stransform(tf, shape(f["geometry"])); b = g.bounds
            if b[2] < X0 or b[0] > X1 or b[3] < Y0 or b[1] > Y1:
                continue
            shapes.append((g, lut[c]))
    r = rasterize(shapes, out_shape=(H, W), transform=TR, dtype="uint8")
    return r, {v: k for k, v in lut.items()}

c23, lut23 = raster_codes("cos2023v1", "cos23_n4_c", lambda c: c.startswith("2.2"))
c23perm = c23 > 0
n4_25, lut25 = raster_codes("cos2025v1", "cos25v1_n4_c", lambda c: c.startswith("2.2"))
res = {}
# timing: P2 flags in D by establishment year vs COS 2023 permanent crop
rows = []
for Y in range(2019, 2025):
    m = (est == Y) & D
    rows.append(dict(year=Y, ha=round(m.sum() / 100, 1),
                     share_cos2023_perm=round(float((m & c23perm).sum() / max(m.sum(), 1)), 4),
                     share_cos2025_perm=round(float((m & c25).sum() / max(m.sum(), 1)), 4)))
res["establishment_vs_cos2023"] = rows
# missed COS new perm (held-out): already perm in 2023 or new only in 2025?
miss = c25 & HO & ~P2; hit = c25 & HO & P2
res["cos_new_perm_heldout"] = dict(
    hit_ha=round(hit.sum() / 100, 1), miss_ha=round(miss.sum() / 100, 1),
    miss_share_perm_in_cos2023=round(float((miss & c23perm).sum() / miss.sum()), 4),
    hit_share_perm_in_cos2023=round(float((hit & c23perm).sum() / hit.sum()), 4),
    recall_if_perm_by_2023=round(float((hit & c23perm).sum() / (c25 & HO & c23perm).sum()), 4),
    recall_if_new_after_2023=round(float((hit & ~c23perm).sum() / (c25 & HO & ~c23perm).sum()), 4))
# by COS 2025 level-4 class
cls = []
for v, code in lut25.items():
    m = (n4_25 == v) & HO
    if m.sum() < 1000:
        continue
    cls.append(dict(cos25_n4=code, ha=round(m.sum() / 100, 1), recall=round(float((m & P2).sum() / m.sum()), 4)))
res["recall_by_cos2025_class_heldout"] = sorted(cls, key=lambda r: -r["ha"])
(OUT / "T47_extra.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
print(json.dumps(res, indent=1, ensure_ascii=False))

# secondary score (not in the rule; reported as a deviation/extra): target = new permanent crop already mapped
# by COS 2023 (perm in 2023 and 2025), with COS-2025-only new perm (planted after the 2023 map) left out of the domain.
tgt2 = c25 & c23perm
dom2 = HO & ~(c25 & ~c23perm)
tp = int((P2 & tgt2 & dom2).sum()); fp = int((P2 & ~tgt2 & dom2).sum()); fn = int((~P2 & tgt2 & dom2).sum()); tn = int((~P2 & ~tgt2 & dom2).sum())
P = tp / (tp + fp); R = tp / (tp + fn); n = tp + fp + fn + tn
po = (tp + tn) / n; pe = ((tp + fp) * (tp + fn) + (fn + tn) * (fp + tn)) / n / n
res["score_established_by_2023"] = dict(P=round(P, 4), R=round(R, 4), F1=round(2 * P * R / (P + R), 4), OA=round(po, 4),
                                        OA_majority=round(max(tp + fn, fp + tn) / n, 4), kappa=round((po - pe) / (1 - pe), 4),
                                        excluded_young_ha=round((c25 & ~c23perm & HO).sum() / 100, 1))
# 2 km block bootstrap for it
yy, xx = np.mgrid[0:H, 0:W]; bid = (yy // 200) * ((W + 199) // 200) + (xx // 200); del yy, xx
nb = int(bid.max()) + 1
bc = {k: np.bincount(bid[dom2 & m], minlength=nb) for k, m in
      (("tp", P2 & tgt2), ("fp", P2 & ~tgt2), ("fn", ~P2 & tgt2), ("tn", ~P2 & ~tgt2))}
ids = np.flatnonzero(sum(bc.values()) > 0); rng = np.random.default_rng(47); f1s = []; oas = []
for _ in range(1000):
    s = rng.choice(ids, ids.size, replace=True); a, b, c, d = (bc[k][s].sum() for k in ("tp", "fp", "fn", "tn"))
    f1s.append(2 * a / (2 * a + b + c)); oas.append((a + d) / (a + b + c + d))
res["score_established_by_2023"]["F1_95ci_2km"] = [round(float(np.percentile(f1s, 2.5)), 4), round(float(np.percentile(f1s, 97.5)), 4)]
res["score_established_by_2023"]["OA_95ci_2km"] = [round(float(np.percentile(oas, 2.5)), 4), round(float(np.percentile(oas, 97.5)), 4)]
(OUT / "T47_extra.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
print(res["score_established_by_2023"])
