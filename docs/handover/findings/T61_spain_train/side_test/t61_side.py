"""T61 EXPLORATORY side test (not pre-registered, not a transfer result).
Presence label: CORINE 2018 permanent crop (221, 222, 223) on the fetched Spanish grid.
Spatial split: west part trains, east part tests, 100 px (1 km) gap. LightGBM, seed 45.
Usage: python -I t61_side.py <bands.npz> <corine_codes.npy> <out.json>
"""
import json, sys
sys.path.insert(0, "/mnt/project-files/sentinel-handover/T51_scripts")
import numpy as np
import lightgbm as lgb
from t51_common import features

npz, codes_path, out_path = sys.argv[1], sys.argv[2], sys.argv[3]
z = np.load(npz)
S = {k: z[k] for k in z.files if k.endswith(("_blue", "_red", "_nir", "_swir16"))}
names, X = features(S)
H, W = z["pub2018_valid"].shape
X = X.reshape(H, W, -1)
joint = z["pub2018_valid"] & z["pub2025_valid"]
water = z["water_pub2018"] | z["water_pub2025"]
code = np.load(codes_path)
y = np.isin(code, [221, 222, 223])
dom = joint & ~water
cols = np.arange(W)[None, :].repeat(H, 0)
split = W // 2
train = dom & (cols < split - 50) & np.isfinite(X).all(2)
test = dom & (cols > split + 50) & np.isfinite(X).all(2)
rng = np.random.default_rng(45)
ti = np.flatnonzero(train.ravel()); si = np.flatnonzero(test.ravel())
ti = rng.choice(ti, size=min(200_000, ti.size), replace=False)
Xf = X.reshape(H * W, -1); yf = y.ravel()
params = dict(objective='binary', num_leaves=63, learning_rate=0.05, feature_fraction=0.8,
                  bagging_fraction=0.8, bagging_freq=1, seed=45, verbose=-1)
m = lgb.train(params, lgb.Dataset(Xf[ti], yf[ti].astype(int)), num_boost_round=300)
p = m.predict(Xf[si]) > 0.5
t = yf[si]
tp = int((p & t).sum()); fp = int((p & ~t).sum()); fn = int((~p & t).sum()); tn = int((~p & ~t).sum())
prec = tp / max(tp + fp, 1); rec = tp / max(tp + fn, 1); f1 = 2 * prec * rec / max(prec + rec, 1e-9)
res = {"label": "CORINE 2018 permanent crop presence (EXPLORATORY side test, not pre-registered, not comparable with M1 change task)",
       "train_px_pool": int(train.sum()), "train_px_used": int(ti.size), "test_px": int(si.size),
       "test_positive_share": round(float(t.mean()), 4), "majority_accuracy": round(float(max(t.mean(), 1 - t.mean())), 4),
       "accuracy": round((tp + tn) / t.size, 4), "precision": round(prec, 4), "recall": round(rec, 4), "F1": round(f1, 4),
       "confusion": {"tp": tp, "fp": fp, "fn": fn, "tn": tn}, "features": len(names), "seed": 45,
       "grid": [H, W], "split_col": split, "gap_px": 50}
json.dump(res, open(out_path, "w"), indent=1)
print(json.dumps(res, indent=1))
