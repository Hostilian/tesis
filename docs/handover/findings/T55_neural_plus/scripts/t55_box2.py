"""T55 A3 ensemble + scoring on box 2 (pixel level, T52b domain). Usage: python3 t55_box2.py"""
import json, sys
import numpy as np
sys.path.insert(0, "/tmp/nn/scripts")
from nn_run import load, M1_FILE
import lightgbm as lgb
B = load("box2")
P = np.load("/tmp/nn/out/box2_probs.npz")
dom = B["joint"] & ~B["c18"]; tgt = B["c25"] & dom; ok = ~B["water"] & B["joint"]
H, W = B["shape"]
rid = (np.arange(H * W) // W) // 100; cid = (np.arange(H * W) % W) // 100
blk = rid * 100 + cid
ids = np.unique(blk[dom])
m1 = lgb.Booster(model_file=M1_FILE).predict(B["X"])
probs = {"M1": m1, "tempcnn": P["tempcnn"], "transformer": P["transformer"],
         "A3_ensemble": (m1 + P["tempcnn"] + P["transformer"]) / 3.0}
def flag_counts(flag):
    f = flag & ok & dom
    tp = np.bincount(blk, weights=(f & tgt), minlength=blk.max() + 1)
    fp = np.bincount(blk, weights=(f & ~tgt), minlength=blk.max() + 1)
    fn = np.bincount(blk, weights=(~f & tgt), minlength=blk.max() + 1)
    return tp, fp, fn
def scores(c):
    tp, fp, fn = [x.sum() for x in c]
    P_ = tp / max(tp + fp, 1); R = tp / max(tp + fn, 1)
    return dict(precision=round(P_, 4), recall=round(R, 4), f1=round(2 * tp / max(2 * tp + fp + fn, 1), 4))
C = {k: flag_counts(v > 0.5) for k, v in probs.items()}
rows = {k: scores(C[k]) for k in C}
rng = np.random.default_rng(45)
boot = {k: [] for k in C}
for _ in range(1000):
    s = rng.choice(ids, size=len(ids), replace=True)
    f1 = {}
    for k in C:
        tp, fp, fn = [x[s].sum() for x in C[k]]
        f1[k] = 2 * tp / max(2 * tp + fp + fn, 1e-9)
    for k in C:
        boot[k].append(f1[k] - f1["M1"])
diff = {k: {"f1_minus_M1": round(rows[k]["f1"] - rows["M1"]["f1"], 4),
            "ci95": [round(float(np.percentile(boot[k], 2.5)), 4), round(float(np.percentile(boot[k], 97.5)), 4)]} for k in C}
out = {"rows_box2_pixel": rows, "diff_vs_M1": diff, "n_dom": int(dom.sum()), "rule": "T55_neural_plus_rule.md"}
json.dump(out, open("/tmp/nn/out/t55_box2.json", "w"), indent=1)
print(json.dumps(out, indent=1))
