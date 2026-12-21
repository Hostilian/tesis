import json, sys
import numpy as np
sys.path.insert(0, "/tmp/nn/scripts")
from nn_run import load
B = load("box2")
P = np.load("/tmp/nn/out/box2_probs.npz")
dom = B["joint"] & ~B["c18"]; tgt = B["c25"]; ok = ~B["water"] & B["joint"]
H, W = B["shape"]
rid = (np.arange(H * W) // W) // 100; cid = (np.arange(H * W) % W) // 100
blk = rid * 100 + cid
ids = np.unique(blk[dom])
def counts(flag):
    f = (flag & ok) & dom
    tp = np.bincount(blk, weights=(f & tgt), minlength=blk.max() + 1)
    fp = np.bincount(blk, weights=(f & ~tgt), minlength=blk.max() + 1)
    fn = np.bincount(blk, weights=(~f & tgt & dom), minlength=blk.max() + 1)
    return tp, fp, fn
def f1(tp, fp, fn):
    return 2 * tp / np.maximum(2 * tp + fp + fn, 1e-9)
flags = {k: (P[k] > 0.5) for k in ("tempcnn", "transformer")}
flags["M1"] = None
import lightgbm as lgb
from nn_run import M1_FILE
m1p = lgb.Booster(model_file=M1_FILE).predict(B["X"])
flags["M1"] = m1p > 0.5
C = {k: counts(v) for k, v in flags.items()}
rng = np.random.default_rng(45)
out = {}
for k in ("tempcnn", "transformer"):
    diffs = []
    for _ in range(1000):
        s = rng.choice(ids, size=len(ids), replace=True)
        tot = [np.sum([C[x][i][s] for x in []]) if False else None for i in range(0)]
        def agg(name):
            tp, fp, fn = C[name]
            return tp[s].sum(), fp[s].sum(), fn[s].sum()
        a = agg(k); b = agg("M1")
        f_a = 2 * a[0] / max(2 * a[0] + a[1] + a[2], 1e-9)
        f_b = 2 * b[0] / max(2 * b[0] + b[1] + b[2], 1e-9)
        diffs.append(f_a - f_b)
    d = np.array(diffs)
    out[k + "_minus_M1_F1"] = {"point": None, "ci95": [round(float(np.percentile(d, 2.5)), 4), round(float(np.percentile(d, 97.5)), 4)]}
json.dump(out, open("/tmp/nn/out/box2_boot.json", "w"), indent=1)
print(json.dumps(out, indent=1))
