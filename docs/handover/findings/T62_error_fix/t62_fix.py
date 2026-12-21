"""T62 fixes (rule: T62_error_fix/T62_rule.md). Train F1/F2/F3 and controls on Alqueva only; score frozen on box 2, California, Ribatejo."""
import json, sys, time
from pathlib import Path
import numpy as np, lightgbm as lgb, rasterio
from rasterio import features as rfeat
from rasterio.transform import Affine
from pyproj import Transformer
from shapely.geometry import shape, mapping
from shapely.ops import transform as shp_t
from scipy import ndimage
sys.path.insert(0, "/tmp/nn/scripts")
import nn_run as nr
from nn_run import prf
T0 = time.time()
OUT = Path("/tmp/t62/fix"); (OUT / "models").mkdir(parents=True, exist_ok=True)
PARAMS = dict(objective="binary", learning_rate=0.05, num_leaves=31, min_data_in_leaf=100, feature_fraction=0.8,
              bagging_fraction=0.8, bagging_freq=1, lambda_l2=1.0, num_threads=4, verbosity=-1)
NTREE = 400
SEEDS = [62, 63, 64]
N_TRAIN = 200_000
POS_SHARE = 0.3793   # M1 training positive share (T51_frozen_model.json)

# ---------- Alqueva training pool (training area only) ----------
A = nr.load("alqueva")
names = A["names"]; X = A["X"]; H, W = A["shape"]
col = lambda n: X[:, names.index(n)]
domA = A["joint"] & ~A["c18"] & np.isfinite(X).all(1)
y = A["c25"]
# COS 2025 level-2 class per pixel (rasterised from the repo reference file, Alqueva grid)
g = json.load(open("/tmp/nn/bands/alqueva_olive_fetch.json"))["grid"]
tr_aff = Affine(*g["transform"][:6]); crs = g["crs"]
ref = json.load(open("/home/user/tesis/docs/case-study/data/alqueva_olive/reference_cos2025v1.geojson"))["features"]
tr = Transformer.from_crs(4326, crs, always_xy=True).transform
codes = sorted({f["properties"]["cos25v1_n4_c"] for f in ref if f.get("geometry")})
idx = {c: i + 1 for i, c in enumerate(codes)}
shapes = [(mapping(shp_t(tr, shape(f["geometry"]))), idx[f["properties"]["cos25v1_n4_c"]]) for f in ref if f.get("geometry")]
ras = rfeat.rasterize(shapes, out_shape=(H, W), transform=tr_aff, fill=0, dtype="uint16").ravel()
n2map = {f["properties"]["cos25v1_n4_c"]: f["properties"]["cos25v1_n2_c"] for f in ref if f.get("geometry")}
lut = np.array([""] + [n2map.get(c, "none") for c in codes], dtype=object)
n2A = lut[ras]
# COS 2.1 temporary crops and 2.3 pastures (n2 codes "21" and "23")
crop_or_pasture = np.isin(n2A, ["21", "23"])
pos_pool = np.flatnonzero(domA & y)
neg_pool = np.flatnonzero(domA & ~y)
neg_cp = np.flatnonzero(domA & ~y & crop_or_pasture)
neg_other = np.flatnonzero(domA & ~y & ~crop_or_pasture)
young = col("ndvi_max") < 0.30
pos_young = np.flatnonzero(domA & y & young)
pos_rest = np.flatnonzero(domA & y & ~young)
print("pools: pos", len(pos_pool), "pos_young", len(pos_young), "neg", len(neg_pool), "neg_cp", len(neg_cp), flush=True)

def sample(arm, seed):
    rng = np.random.default_rng(seed)
    n_pos = int(round(N_TRAIN * POS_SHARE)); n_neg = N_TRAIN - n_pos
    if arm in ("C1", "F1", "F1b"):
        pos = rng.choice(pos_pool, n_pos, replace=False)
    else:  # F2, F3: 30 % of positives from young canopy
        n_y = min(int(round(0.30 * n_pos)), len(pos_young))
        pos = np.concatenate([rng.choice(pos_young, n_y, replace=False), rng.choice(pos_rest, n_pos - n_y, replace=False)])
    if arm == "F1b":  # exploratory: all negatives pasture or temporary crops
        pos = rng.choice(pos_pool, n_pos, replace=False)
        neg = rng.choice(neg_cp, n_neg, replace=False)
    elif arm in ("C1", "F2"):
        neg = rng.choice(neg_pool, n_neg, replace=False)
    else:  # F1, F3: 50 % of negatives from pasture and annual crops
        n_c = n_neg // 2
        neg = np.concatenate([rng.choice(neg_cp, n_c, replace=False), rng.choice(neg_other, n_neg - n_c, replace=False)])
    idx_all = np.concatenate([pos, neg]); lab = np.concatenate([np.ones(len(pos)), np.zeros(len(neg))])
    return idx_all, lab

models = {}
for arm in ["C1", "F1", "F2", "F3", "F1b"]:
    for seed in SEEDS:
        if (OUT / "models" / f"{arm}_seed{seed}.txt").exists():
            continue
        idx_all, lab = sample(arm, seed)
        ds = lgb.Dataset(X[idx_all], label=lab)
        m = lgb.train(dict(PARAMS, seed=seed), ds, num_boost_round=NTREE)
        m.save_model(str(OUT / "models" / f"{arm}_seed{seed}.txt"))
        models[(arm, seed)] = m
        print(arm, seed, "trained", round(time.time() - T0), "s", "pos share", round(lab.mean(), 3), flush=True)
