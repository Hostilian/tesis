"""T62 step 1d: frozen M1 errors on Ribatejo R3 (COS 2025 2.2.x target, domain as T59), by COS class and canopy/change proxies."""
import json, sys
from pathlib import Path
import numpy as np, lightgbm as lgb, rasterio
from rasterio import features as rfeat
from rasterio.transform import Affine
from pyproj import Transformer
from shapely.geometry import shape, mapping
from shapely.ops import transform as shp_t
sys.path.insert(0, "/tmp/nn/scripts")
from nn_run import M1_FILE, prf
from t51_common import features
from scipy import ndimage

BANDS = Path("/tmp/nn/ca/bands"); COSC = Path("/tmp/t62/cos/cos_cache")
BB = "-8.726_39.167_-8.612_39.257"
z = np.load(BANDS / "ribatejo_r3_bands.npz"); fetch = json.load(open(BANDS / "ribatejo_r3_fetch.json"))
g = fetch["grid"]; grid_tr = Affine(*g["transform"][:6]); crs = g["crs"]; H, W = g["height"], g["width"]
S = {k: z[k] for k in z.files if k.endswith(("_blue", "_red", "_nir", "_swir16"))}
names, X = features(S); X = X.reshape(H * W, -1)
joint = (z["pub2018_valid"] & z["pub2025_valid"]).ravel()
water = (z["water_pub2018"] | z["water_pub2025"]).ravel()

def code_raster(coll, prefix):
    feats = json.load(open(COSC / f"{coll}_{BB}.json"))
    tr = Transformer.from_crs(4326, crs, always_xy=True).transform
    codes = sorted({f["properties"][f"{prefix}_n4_c"] for f in feats if f.get("geometry")})
    idx = {c: i + 1 for i, c in enumerate(codes)}
    shapes = [(mapping(shp_t(tr, shape(f["geometry"]))), idx[f["properties"][f"{prefix}_n4_c"]]) for f in feats if f.get("geometry")]
    arr = rfeat.rasterize(shapes, out_shape=(H, W), transform=grid_tr, fill=0, dtype="uint16")
    n4_of = {v: k for k, v in idx.items()}
    n2_of = {f["properties"][f"{prefix}_n4_c"]: f["properties"][f"{prefix}_n2_l"] for f in feats if f.get("geometry")}
    return arr, n4_of, n2_of

c18, n4_18, _ = code_raster("cos2018v4", "cos18v4")
c25, n4_25, n2_25map = code_raster("cos2025v1", "cos25v1")
lut18 = np.array([""] + [n4_18[v] for v in range(1, c18.max() + 1)], dtype=object)
lut25 = np.array([""] + [n4_25[v] for v in range(1, c25.max() + 1)], dtype=object)
perm18 = np.array([s.startswith("2.2.") for s in lut18])[c18].ravel()
perm25 = np.array([s.startswith("2.2.") for s in lut25])[c25].ravel()
n2_25 = np.array(["none"] + [n2_25map.get(s, "none") for s in lut25[1:]], dtype=object)[c25].ravel()
feats18 = json.load(open(COSC / f"cos2018v4_{BB}.json"))
w18 = {f["properties"]["cos18v4_n4_c"] for f in feats18 if str(f["properties"].get("cos18v4_n1_c")) == "9"}
water18 = np.isin(lut18[c18].ravel(), list(w18))
D = joint & ~perm18 & ~water18
ok = joint & ~water
m1 = lgb.Booster(model_file=M1_FILE)
p = m1.predict(X)
flag2d = ((p > 0.5) & ok).reshape(H, W)
def patch_filter(f2d, min_px=100):
    lab, n = ndimage.label(f2d, structure=np.ones((3, 3)))
    if n == 0: return f2d
    sizes = np.bincount(lab.ravel()); keep = sizes >= min_px; keep[0] = False
    return keep[lab]
pf = patch_filter(flag2d).ravel(); fl = flag2d.ravel()
T = perm25
res = {"n_D": int(D.sum()), "target_share": round(float(T[D].mean()), 4)}
res["M1_pixel"] = prf(fl, T, D); res["M1_patch"] = prf(pf, T, D)
col = lambda n: X[:, names.index(n)]
ndvi25 = col("ndvi_2025"); ndvimax = col("ndvi_max"); dpub = col("d_pub")
edge = np.zeros((H, W), bool); c2 = c25.reshape(H, W)
for dy, dx in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
    edge |= np.roll(np.roll(c2, dy, 0), dx, 1) != c2
edge = edge.ravel()
fn = D & T & ~pf; fp = D & ~T & pf
res["FN_px"] = int(fn.sum()); res["FP_px"] = int(fp.sum())
res["FN_by_cause"] = {"field edge": int((fn & edge).sum()), "young/sparse canopy (max NDVI<0.30)": int((fn & ~edge & (ndvimax < 0.30)).sum()),
    "NDVI decline d_pub<-0.10": int((fn & ~edge & (ndvimax >= 0.30) & (dpub < -0.10)).sum()),
    "small change |d_pub|<=0.10": int((fn & ~edge & (ndvimax >= 0.30) & (np.abs(dpub) <= 0.10)).sum()),
    "gain d_pub>0.10, not flagged": int((fn & ~edge & (ndvimax >= 0.30) & (dpub > 0.10)).sum())}
res["FP_by_cause"] = {"field edge": int((fp & edge).sum()), "greening d_pub>0.10": int((fp & ~edge & (dpub > 0.10)).sum()),
    "small change |d_pub|<=0.10": int((fp & ~edge & (np.abs(dpub) <= 0.10)).sum()), "decline d_pub<-0.10": int((fp & ~edge & (dpub < -0.10)).sum())}
res["FN_by_COS2025_n2"] = {str(k): int((fn & (n2_25 == k)).sum()) for k in np.unique(n2_25[fn])}
res["FP_by_COS2025_n2"] = {str(k): int((fp & (n2_25 == k)).sum()) for k in np.unique(n2_25[fp])}
res["recall_by_ndvi2025_bin_target"] = {}
for lo, hi, lab in [(-9, 0.30, "<0.30"), (0.30, 0.5, "0.30-0.50"), (0.5, 9, ">=0.50")]:
    m = T & D & (ndvi25 > lo) & (ndvi25 <= hi)
    res["recall_by_ndvi2025_bin_target"][lab] = round(float((fl & m).sum() / max(m.sum(), 1)), 3)
out = Path("/tmp/t62/err/out"); out.mkdir(parents=True, exist_ok=True)
(out / "ribatejo_error_causes.json").write_text(json.dumps(res, indent=1, default=float, ensure_ascii=False))
print(json.dumps(res, indent=1, default=float, ensure_ascii=False))
