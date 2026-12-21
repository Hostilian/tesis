"""T50 addition A1 (not in T50_rule.md, added after test 7 showed that about 44 % of M1's Alqueva flags lie
outside D): can the same model, trained on the whole valid landscape with existing orchards as negatives,
run without a 2018 permanent-crop map? Same features, hyper-parameters, folds, buffer, seed and sample size.

Usage: python -I t50_add_fulldomain.py <repo> <outdir>
Writes <outdir>/T50_add_fulldomain.json
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import load_t45  # noqa: E402

REPO, OUT = Path(sys.argv[1]), Path(sys.argv[2])
T = load_t45(REPO, OUT)
T0 = time.time()
A, B = T["load_case"]("alqueva_olive"), T["load_case"]("alentejo_box2")
base = np.load(OUT / "T50_base.npz")
fold = base["alq_fold"]
for c in (A, B):
    c["Dfull"] = c["joint"] & ~c["water"]
    c["new"] = c["c25perm"] & ~c["c18perm"]
    c["both"] = c["c25perm"] & c["c18perm"]
yA = A["new"].ravel()
H, W = A["H"], A["W"]
oof = np.zeros(H * W, "float32")
for k in range(5):
    test = fold == k
    near = ndimage.binary_dilation(test, structure=np.ones((61, 61), bool))
    idx = T["sample"]((A["Dfull"] & ~near).ravel(), np.random.default_rng(45 + k))
    _, p = T["fit_predict"](T["lgbm"], A["X"][idx], yA[idx], A["X"])
    oof[test.ravel()] = p[test.ravel()]
idx = T["sample"](A["Dfull"].ravel(), np.random.default_rng(45))
_, pB = T["fit_predict"](T["lgbm"], A["X"][idx], yA[idx], B["X"])
flags = {"alqueva_olive": {"M1_D_trained": base["alq_M1"], "A1_full_trained": T["finish"](A, oof.reshape(H, W) > 0.5)},
         "alentejo_box2": {"M1_D_trained": base["box2_M1"], "A1_full_trained": T["finish"](B, pB.reshape(B["H"], B["W"]) > 0.5)}}
res = {}
for cid, c in (("alqueva_olive", A), ("alentejo_box2", B)):
    res[cid] = {}
    for k, f in flags[cid].items():
        e = {"in_D_vs_COS": {m: round(v, 4) for m, v in T["prf"](f, c["c25perm"], c["D"]).items() if m in ("P", "R", "F1")},
             "in_D_vs_OSM": {m: round(v, 4) for m, v in T["prf"](f, c["osm_perm"], c["D"]).items() if m in ("P", "R", "F1")},
             "whole_box_vs_COS_new": {m: round(v, 4) for m, v in T["prf"](f, c["new"], c["Dfull"]).items() if m in ("P", "R", "F1")},
             "flag_ha_box": round(float(f.sum()) * 0.01, 1), "flag_ha_in_D": round(float((f & c["D"]).sum()) * 0.01, 1),
             "share_of_COS_both_years_perm_flagged": round(float(f[c["both"] & c["Dfull"]].mean()), 4)}
        res[cid][k] = e
res["runtime_s"] = round(time.time() - T0)
(OUT / "T50_add_fulldomain.json").write_text(json.dumps(res, indent=1))
print(json.dumps(res, indent=1))
