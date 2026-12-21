"""T51 step 1: rebuild the frozen T45 M1 model exactly (T45 box-2 transfer fit), save it, and check it.

Frozen model = LightGBM, T45_rule.md hyper-parameters, trained on all of the Alqueva box (domain D = T36 D,
target = COS 2025 permanent crop from T34_masks.npz), 200,000 pixels drawn with numpy default_rng(45).
Check: its box-2 probabilities must match T45_masks.npz box2_prob_M1 (stored x1000, uint16).

Usage: python -I t51_freeze.py <sentinel-handover dir> <work dir with *_bands.npz> <outdir>
"""
import hashlib, json, sys
from pathlib import Path
import lightgbm as lgb
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from t51_common import features  # noqa: E402

SH, WORK, OUT = (Path(a).resolve() for a in sys.argv[1:4]); OUT.mkdir(parents=True, exist_ok=True)
SEED = 45
A = np.load(WORK / "alqueva_olive_bands.npz")
names, XA = features(A); XA = XA.reshape(-1, len(names))
DA = np.load(SH / "T36_data/T36_masks.npz")["D"].ravel(); yA = np.load(SH / "T34_data/T34_masks.npz")["c25perm"].ravel()
idx = np.sort(np.random.default_rng(SEED).choice(np.flatnonzero(DA), 200_000, replace=False))
mdl = lgb.LGBMClassifier(n_estimators=400, learning_rate=0.05, num_leaves=31, min_child_samples=100,
                         colsample_bytree=0.8, subsample=0.8, subsample_freq=1, reg_lambda=1.0,
                         random_state=SEED, n_jobs=4, verbose=-1).fit(XA[idx], yA[idx])
mf = OUT / "T51_M1_frozen_lgbm.txt"; mdl.booster_.save_model(str(mf))
B = np.load(WORK / "alentejo_box2_bands.npz")
_, XB = features(B); XB = XB.reshape(-1, len(names))
pB = lgb.Booster(model_file=str(mf)).predict(XB)
ref = np.load(SH / "T45_data/T45_masks.npz")["box2_prob_M1"].ravel().astype(int)
mine = np.round(pB * 1000).astype(int)
log = {"model_file": mf.name, "model_sha256": hashlib.sha256(mf.read_bytes()).hexdigest(), "feature_names": names,
       "train_pixels": int(len(idx)), "train_positive_share": float(yA[idx].mean()), "lightgbm": lgb.__version__,
       "check_box2_vs_T45": {"pixels": int(len(ref)), "max_abs_diff_x1000": int(np.abs(mine - ref).max()),
                             "pixels_differing": int((mine != ref).sum()),
                             "flag_p_gt_0.5_differing": int(((pB > 0.5) != (ref > 500)).sum())}}
(OUT / "T51_frozen_model.json").write_text(json.dumps(log, indent=1))
print(json.dumps(log["check_box2_vs_T45"]), log["model_sha256"])
