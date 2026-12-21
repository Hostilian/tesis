"""T57 step 3: frozen M1 (T51 model, unchanged) on the R3 box; COS 2018/2025 rasterised to the box's 10 m grid; scores per T57_rule.md.
Usage: python -I -W ignore t57_score.py <repo> <s2 dir> <cos cache dir> <box json> <outdir>
"""
import json, sys
from pathlib import Path
import numpy as np, lightgbm as lgb, rasterio
from rasterio.features import rasterize
from rasterio import Affine
from shapely.geometry import shape
from shapely.ops import transform as shp_transform, unary_union
from pyproj import Transformer
from scipy import ndimage
T51 = Path("/mnt/project-files/sentinel-handover/T51_scripts")
sys.path.insert(0, str(T51))
from t51_common import features  # noqa: E402
REPO, S2, COS, BOXF, OUT = (Path(a).resolve() for a in sys.argv[1:6]); OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(REPO / "pipeline" / "src"))
import case_study as cs  # noqa: E402

MODEL = Path("/mnt/project-files/sentinel-handover/T51_data/T51_M1_frozen_lgbm.txt")
assert __import__("hashlib").sha256(MODEL.read_bytes()).hexdigest() == "e0aec65f645b9006d046130bf136233acb37c52d0d5e603f7e3823d9ac2939ad"
mdl = lgb.Booster(model_file=str(MODEL))
B = json.loads(BOXF.read_text())  # {"cell","bbox","grid"}
cell = B["cell"]; grid = B["grid"]
S = dict(np.load(S2 / f"{cell}_bands.npz"))
H, W = int(grid["height"]), int(grid["width"]); assert S["pub2018_valid"].shape == (H, W)
tr = Affine(*grid["transform"][:6]); crs = grid["crs"]
to_utm = Transformer.from_crs("EPSG:4326", crs, always_xy=True).transform

def cos_code_raster(coll, prefix, want):
    feats = json.loads(Path(B["cos_paths"][coll]).read_text())
    shapes = []
    for f in feats:
        if not want(str(f["properties"][prefix])): continue
        g = shp_transform(to_utm, shape(f["geometry"]))
        if not g.is_valid: g = g.buffer(0)
        shapes.append((g, 1))
    if not shapes: return np.zeros((H, W), bool)
    return rasterize(shapes, out_shape=(H, W), transform=tr, fill=0, dtype="uint8", all_touched=False).astype(bool)

perm18 = cos_code_raster("cos2018v4", "cos18v4_n4_c", lambda c: c.startswith("2.2."))
water18 = cos_code_raster("cos2018v4", "cos18v4_n1_c", lambda c: c == "9")
perm25 = cos_code_raster("cos2025v1", "cos25v1_n4_c", lambda c: c.startswith("2.2."))
classes = {"vineyard": lambda c: c.startswith("2.2.1"), "fruit_orchard": lambda c: c.startswith("2.2.2"),
           "olive": lambda c: c.startswith("2.2.3"), "other_permanent": lambda c: c.startswith("2.2.") and not c[:5] in ("2.2.1", "2.2.2", "2.2.3")}
cls25 = {k: cos_code_raster("cos2025v1", "cos25v1_n4_c", fn) for k, fn in classes.items()}

names, X = features(S); X = X.reshape(-1, len(names))
p = mdl.predict(X).reshape(H, W)
# T58 A6 (mean of seeds 45-47) and A1 reference: frozen weights, Alqueva-only training, unchanged here
import torch
sys.path.insert(0, "/tmp/nn/scripts")
from nn_run import seq_index, TempCNN, prep, predict
import nn_ca as _C
_mu, _sd, _names = _C.train_stats(); assert _names == names
_seq, _xs = prep(X, seq_index(names), _mu, _sd)
_T58 = Path("/mnt/project-files/sentinel-handover/T58_ssl_pretrain/out")
_nets = []
for _s in (45, 46, 47):
    _n = TempCNN(44); _n.load_state_dict(torch.load(_T58 / f"a6_finetuned_seed{_s}.pt")); _nets.append(_n.eval())
p6 = np.mean([predict(_n, _seq, _xs) for _n in _nets], axis=0).reshape(H, W)
_a1 = TempCNN(44); _a1.load_state_dict(torch.load(_T58 / "a1_reference_seed45.pt")); pa1 = predict(_a1.eval(), _seq, _xs).reshape(H, W)
joint = S["pub2018_valid"] & S["pub2025_valid"]
water = S["water_pub2018"] | S["water_pub2025"]
d_pub = (S["pub2025_nir"] - S["pub2025_red"]) / (S["pub2025_nir"] + S["pub2025_red"]) - (S["pub2018_nir"] - S["pub2018_red"]) / (S["pub2018_nir"] + S["pub2018_red"])
g = lambda y: ((S[f"ann{y}_nir"] - S[f"ann{y}_red"]) / (S[f"ann{y}_nir"] + S[f"ann{y}_red"]) - (S["ann2018_nir"] - S["ann2018_red"]) / (S["ann2018_nir"] + S["ann2018_red"]))
post = lambda f: cs.keep_patches_ge(f & joint & ~water, 100)
flags = {"A6": post(p6 > 0.5), "A1": post(pa1 > 0.5), "M1": post(p > 0.5), "B012": post(np.nan_to_num(d_pub, nan=-9) > 0.12),
         "P2": post((np.nan_to_num(g(2024), nan=-9) > 0.08) & (np.nan_to_num(g(2025), nan=-9) > 0.08))}
D = joint & ~perm18 & ~water18
target = perm25
target_D = target[D]
blk = (np.arange(H)[:, None] // 100) * 100 + (np.arange(W)[None, :] // 100)
ub = np.where(D, blk, -1).ravel(); keep = ub >= 0
_, bix = np.unique(ub[keep], return_inverse=True); nb = int(bix.max() + 1)
bidx = np.full(H * W, -1); bidx[keep] = bix

def counts(f):
    t = target.ravel(); fl = f.ravel(); d = D.ravel()
    cc = np.stack([fl & t, fl & ~t, ~fl & t, ~fl & ~t], 1)[d]
    out = np.zeros((nb, 4))
    ids = bidx[d]
    for c in range(4): out[:, c] = np.bincount(ids, cc[:, c], nb)
    return out

C = {o: counts(flags[o]) for o in flags}
def pr_f1_acc(c):
    tp, fp, fn, tn = c
    P = tp / max(tp + fp, 1); R = tp / max(tp + fn, 1)
    return {"precision": P, "recall": R, "F1": 2 * P * R / max(P + R, 1e-9), "accuracy": (tp + tn) / max(c.sum(), 1)}
pooled = {o: pr_f1_acc(C[o].sum(0)) for o in C}
majority_acc = float(max(target_D.mean(), 1 - target_D.mean()))
# AUC and average precision of M1 probability (pixels in D)
pd_ = p[D]; yd = target_D
order = np.argsort(-pd_, kind="stable"); ys = yd[order]
tps = np.cumsum(ys); fps = np.cumsum(~ys)
prec = tps / np.arange(1, len(ys) + 1); rec = tps / max(ys.sum(), 1)
ap = float(np.sum(np.diff(np.r_[0, rec]) * prec))
ranks = np.argsort(np.argsort(pd_)) + 1
npos = int(yd.sum()); nneg = int((~yd).sum())
auc = float((ranks[yd].sum() - npos * (npos + 1) / 2) / max(npos * nneg, 1))
# per class recall (COS 2025 class in box, within D)
recall_cls = {}
for k, m in cls25.items():
    mm = m & D
    if mm.sum() == 0: recall_cls[k] = None; continue
    recall_cls[k] = {"pixels_D": int(mm.sum()), "recall_M1": float((flags["M1"] & mm).sum() / mm.sum()),
                     "recall_B012": float((flags["B012"] & mm).sum() / mm.sum()), "recall_P2": float((flags["P2"] & mm).sum() / mm.sum())}
# block bootstrap, 1000 reps, seed 57
rng = np.random.default_rng(57); reps = 1000
draws = rng.integers(0, nb, (reps, nb))
def f1s(c):
    s = c[draws].sum(1)
    f1 = 2 * s[:, 0] / np.maximum(2 * s[:, 0] + s[:, 1] + s[:, 2], 1)
    acc = (s[:, 0] + s[:, 3]) / s.sum(1)
    return f1, acc
F = {o: f1s(C[o]) for o in C}
boot = {"F1_M1": np.percentile(F["M1"][0], [2.5, 97.5]).tolist(), "accuracy_M1": np.percentile(F["M1"][1], [2.5, 97.5]).tolist(),
        "F1_B012": np.percentile(F["B012"][0], [2.5, 97.5]).tolist(), "F1_P2": np.percentile(F["P2"][0], [2.5, 97.5]).tolist(),
        "dF1_M1_minus_B012": np.percentile(F["M1"][0] - F["B012"][0], [2.5, 97.5]).tolist(),
        "dF1_M1_minus_P2": np.percentile(F["M1"][0] - F["P2"][0], [2.5, 97.5]).tolist()}
boot["dF1_A6_minus_M1"] = np.percentile(F["A6"][0] - F["M1"][0], [2.5, 97.5]).tolist()
# paired block sign-flip, M1 vs B012 on correct/incorrect, one-sided, 10,000 flips, seed 57
def correct(o):
    t = target.ravel(); fl = flags[o].ravel(); d = D.ravel()
    return np.bincount(bidx[d], (fl == t)[d].astype(float), nb)
da = correct("M1") - correct("B012")
sg = np.random.default_rng(57).choice([-1, 1], (10_000, nb))
p1 = float((1 + ((sg * da).sum(1) >= da.sum()).sum()) / 10_001)
out = {"cell": cell, "bbox": B["bbox"], "pixels_D": int(D.sum()), "target_share_D": float(target_D.mean()),
       "majority_accuracy": majority_acc, "pooled": pooled, "AUC_M1_prob": auc, "AP_M1_prob": ap,
       "recall_by_COS2025_class": recall_cls, "bootstrap_1km_blocks": boot, "blocks": nb,
       "signflip_M1_vs_B012_one_sided_p": p1,
       "pixels_flagged": {o: int(flags[o][D].sum()) for o in flags}}
(OUT / "T57_R3_scores.json").write_text(json.dumps(out, indent=1, default=float))
print(json.dumps(out, indent=1, default=float))
