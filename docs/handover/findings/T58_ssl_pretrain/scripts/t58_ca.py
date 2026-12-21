"""T58 California: score frozen M1, A6 (mean of seeds 45-47), A1 reference, B012, P2 on the four T51 boxes.
Same domain, target and patch filter as T52b nn_ca.py; bootstrap over 1 km blocks for pixel and patch F1 vs M1."""
import json, sys
from pathlib import Path
import numpy as np, torch, lightgbm as lgb
sys.path.insert(0, "/tmp/nn/scripts")
import nn_ca as C
from nn_run import seq_index, TempCNN, prep, predict, prf, M1_FILE
T58 = Path("/mnt/project-files/sentinel-handover/T58_ssl_pretrain/out")
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
mu, sd, names = C.train_stats()
sidx = seq_index(names)
nets = {}
for s in (45, 46, 47):
    n = TempCNN(44); n.load_state_dict(torch.load(T58 / f"a6_finetuned_seed{s}.pt")); nets[s] = n.eval()
a1 = TempCNN(44); a1.load_state_dict(torch.load(T58 / "a1_reference_seed45.pt")); a1.eval()
m1 = lgb.Booster(model_file=M1_FILE)
ARMS = ["M1", "A6", "A1", "B012", "P2"]
flags_all = {k: [] for k in ARMS}; D_all, T_all, bid_all = [], [], []
per_box = {}
for bi, cid in enumerate(C.BOXES):
    B = C.load_box(cid); assert B["names"] == names
    H, W = B["shape"]; X = B["X"]
    seq, xs = prep(X, sidx, mu, sd)
    pm = m1.predict(X)
    p6 = np.mean([predict(nets[s], seq, xs) for s in (45, 46, 47)], axis=0)
    p1 = predict(a1, seq, xs)
    dpub = X[:, names.index("d_pub")]
    g24 = X[:, names.index("gain_ndvi_2024")]; g25 = X[:, names.index("gain_ndvi_2025")]
    ok = B["joint"] & ~B["water"]
    flags = {"M1": pm > 0.5, "A6": p6 > 0.5, "A1": p1 > 0.5, "B012": dpub > 0.12, "P2": (g24 > 0.08) & (g25 > 0.08)}
    D = B["D"]; T = B["tgt"]
    per_box[cid] = {"target_share_D": round(float(T[D].mean()), 4), "n_D": int(D.sum())}
    for k, f in flags.items():
        f2 = f & ok
        per_box[cid][k + "_pixel"] = prf(f2, T, D)
        pf = C.patch_filter(f2.reshape(H, W)).ravel() & ok
        per_box[cid][k + "_patch"] = prf(pf, T, D)
        flags_all[k].append((f2, pf))
    D_all.append(D); T_all.append(T)
    blocks = (np.arange(H * W) // W // 100) * 100 + (np.arange(H * W) % W) // 100
    bid_all.append(blocks + bi * 100000)
    print(cid, "M1 pix", per_box[cid]["M1_pixel"]["f1"], "A6 pix", per_box[cid]["A6_pixel"]["f1"],
          "M1 patch", per_box[cid]["M1_patch"]["f1"], "A6 patch", per_box[cid]["A6_patch"]["f1"], flush=True)
D = np.concatenate(D_all); T = np.concatenate(T_all); bid = np.concatenate(bid_all)
pooled = {}
for k in ARMS:
    for variant, idx in (("pixel", 0), ("patch", 1)):
        f = np.concatenate([x[idx] for x in flags_all[k]])
        pooled[f"{k}_{variant}"] = prf(f, T, D)
ub = np.unique(bid[D]); ids = np.searchsorted(ub, bid)
cnt = {}
for k in ARMS:
    for variant, idx in (("pixel", 0), ("patch", 1)):
        f = np.concatenate([x[idx] for x in flags_all[k]]) & D
        tp = np.bincount(ids, weights=(f & T), minlength=len(ub))
        fp = np.bincount(ids, weights=(f & ~T), minlength=len(ub))
        fn = np.bincount(ids, weights=(~f & T & D), minlength=len(ub))
        cnt[(k, variant)] = (tp, fp, fn)
def f1(key, s):
    tp, fp, fn = cnt[key]; a, b, c = tp[s].sum(), fp[s].sum(), fn[s].sum()
    return 2 * a / max(2 * a + b + c, 1e-9)
boot = {}
for k in ("A6", "A1", "B012", "P2"):
    for variant in ("pixel", "patch"):
        d = []
        rng = np.random.default_rng(58)
        for _ in range(1000):
            s = rng.integers(0, len(ub), len(ub))
            d.append(f1((k, variant), s) - f1(("M1", variant), s))
        d = np.array(d)
        boot[f"{k}_minus_M1_{variant}_F1_ci95"] = [round(float(np.percentile(d, 2.5)), 4), round(float(np.percentile(d, 97.5)), 4)]
res = {"boxes": per_box, "pooled": pooled, "bootstrap_1km": boot,
       "majority_accuracy_pooled": round(float(max(T[D].mean(), 1 - T[D].mean())), 4), "n_D_total": int(D.sum()), "n_blocks": int(len(ub))}
(OUT / "ca_t58_scores.json").write_text(json.dumps(res, indent=1))
print(json.dumps({"pooled": {k: (v["f1"], v["precision"], v["recall"]) for k, v in pooled.items()}, "bootstrap": boot}, indent=1))
