"""T50 step 1: refit the frozen M1 models exactly as T45 and check them against T45_masks.npz.

Usage: python -I t50_fit.py <repo> <outdir>   (outdir holds the T45 band stacks)
Writes <outdir>/models/M1_fold{k}.txt, M1_all.txt, <outdir>/T50_fit.json, <outdir>/T50_base.npz
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import HO, load_t45  # noqa: E402

REPO, OUT = Path(sys.argv[1]), Path(sys.argv[2])
T = load_t45(REPO, OUT)
T0 = time.time()
(OUT / "models").mkdir(exist_ok=True)
A, B = T["load_case"]("alqueva_olive"), T["load_case"]("alentejo_box2")
H, W = A["H"], A["W"]
rr, cc = np.indices((H, W))
blk = (rr // 200) * 100 + (cc // 200)
perm = np.random.default_rng(45).permutation(np.unique(blk))
fold_of_blk = {int(b): i % 5 for i, b in enumerate(perm)}
fold = np.vectorize(fold_of_blk.get)(blk)
t45 = np.load(HO / "T45_data/T45_masks.npz")
assert (fold == t45["alq_fold"]).all()
yA = A["c25perm"].ravel()
oof = np.zeros(H * W, "float32")
for k in range(5):
    test = fold == k
    near = ndimage.binary_dilation(test, structure=np.ones((61, 61), bool))
    idx = T["sample"]((A["D"] & ~near).ravel(), np.random.default_rng(45 + k))
    m, p = T["fit_predict"](T["lgbm"], A["X"][idx], yA[idx], A["X"])
    m.booster_.save_model(str(OUT / f"models/M1_fold{k}.txt"))
    oof[test.ravel()] = p[test.ravel()]
    print("fold", k, round(time.time() - T0), flush=True)
idxA = T["sample"](A["D"].ravel(), np.random.default_rng(45))
m, pB = T["fit_predict"](T["lgbm"], A["X"][idxA], yA[idxA], B["X"])
m.booster_.save_model(str(OUT / "models/M1_all.txt"))
fA = T["finish"](A, oof.reshape(H, W) > 0.5)
fB = T["finish"](B, pB.reshape(B["H"], B["W"]) > 0.5)
chk = {"alq_flags_px_differing_vs_T45": int((fA ^ t45["alq_M1_lgbm_F1"]).sum()),
       "box2_flags_px_differing_vs_T45": int((fB ^ t45["box2_M1_lgbm_F1"]).sum()),
       "alq_prob_max_abs_diff_x1000": int(np.abs(np.round(oof.reshape(H, W) * 1000).astype(int) - t45["alq_prob_M1_oof"].astype(int)).max()),
       "box2_prob_max_abs_diff_x1000": int(np.abs(np.round(pB.reshape(B["H"], B["W"]) * 1000).astype(int) - t45["box2_prob_M1"].astype(int)).max()),
       "alq_cos": T["prf"](fA, A["c25perm"], A["D"]), "box2_cos": T["prf"](fB, B["c25perm"], B["D"]),
       "alq_osm": T["prf"](fA, A["osm_perm"], A["D"]), "box2_osm": T["prf"](fB, B["osm_perm"], B["D"]),
       "runtime_s": round(time.time() - T0)}
(OUT / "T50_fit.json").write_text(json.dumps(chk, indent=1))
np.savez_compressed(OUT / "T50_base.npz", alq_fold=fold.astype("int8"), alq_prob=oof.reshape(H, W), box2_prob=pB.reshape(B["H"], B["W"]),
                    alq_M1=fA, box2_M1=fB)
print(json.dumps(chk, indent=1))
