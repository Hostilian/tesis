"""T62 scoring: frozen C0 (M1) and fix arms on box 2 (T1), California (T2) and Ribatejo (T3). Rule: T62_error_fix/T62_rule.md."""
import json, sys
from pathlib import Path
import numpy as np, lightgbm as lgb
from scipy import ndimage
sys.path.insert(0, "/tmp/nn/scripts")
import nn_run as nr
from nn_run import prf
MODELS = Path("/tmp/t62/fix/models"); OUT = Path("/tmp/t62/fix/out"); OUT.mkdir(parents=True, exist_ok=True)
SEEDS = [62, 63, 64]; ARMS = ["C1", "F1", "F2", "F3", "F1b"]
def patch_filter(f2d, min_px=100):
    lab, n = ndimage.label(f2d, structure=np.ones((3, 3)))
    if n == 0: return f2d
    sizes = np.bincount(lab.ravel()); keep = sizes >= min_px; keep[0] = False
    return keep[lab]

def block_ids(H, W, b=100):
    r = np.arange(H)[:, None] // b; c = np.arange(W)[None, :] // b
    return (r * (W // b + 2) + c).ravel()

def score_set(name, X, D, T, ok, H, W, need_patch=True):
    """returns dict: probs per model key, flags pixel/patch, block ids (D only)"""
    out = {"name": name, "D": D, "T": T, "H": H, "W": W, "blk": block_ids(H, W)}
    preds = {"C0": lgb.Booster(model_file=nr.M1_FILE).predict(X)}
    for arm in ARMS:
        for s in SEEDS:
            preds[f"{arm}_{s}"] = lgb.Booster(model_file=str(MODELS / f"{arm}_seed{s}.txt")).predict(X)
    flags = {}
    for k, p in preds.items():
        f2 = ((p > 0.5) & ok).reshape(H, W)
        flags[k] = (f2.ravel(), patch_filter(f2).ravel())
    out["flags"] = flags
    return out

# ---- sets ----
sets = []
Bx = nr.load("box2")
sets.append(score_set("box2", Bx["X"], Bx["joint"] & ~Bx["c18"], Bx["c25"].ravel(), (Bx["joint"] & ~Bx["water"]).ravel(), *Bx["shape"]))
sets[-1]["D"] = sets[-1]["D"].ravel()
# California: reuse T52b helpers (load_box, patch_filter, cdl) without running its main()
import importlib.util
ns = {}; exec(compile(open("/mnt/project-files/sentinel-handover/T52b_neural/scripts/nn_ca.py").read().split("def main():")[0], "nn_ca", "exec"), ns)
ca_X, ca_D, ca_T, ca_ok, ca_blk, ca_pos = [], [], [], [], [], 0
ca_sets = []
for cid in ns["BOXES"]:
    B = ns["load_box"](cid)
    H, W = B["shape"]
    s = score_set(cid, B["X"], B["D"], B["tgt"], (B["joint"] & ~B["water"]), H, W)
    ca_sets.append(s)
sets_ca = {"name": "california", "D": np.concatenate([s["D"] for s in ca_sets]), "T": np.concatenate([s["T"] for s in ca_sets]),
           "blk": np.concatenate([s["blk"] + 100000 * i for i, s in enumerate(ca_sets)])}
sets_ca["flags"] = {k: (np.concatenate([s["flags"][k][0] for s in ca_sets]), np.concatenate([s["flags"][k][1] for s in ca_sets])) for k in ca_sets[0]["flags"]}
sets.append(sets_ca)
# Ribatejo: reuse the setup block of err_ribatejo.py (everything before the M1 call)
src = open("/tmp/t62/err/err_ribatejo.py").read().split("m1 = lgb.Booster")[0]
rns = {}; exec(compile(src, "err_ribatejo_setup", "exec"), rns)
rb = score_set("ribatejo", rns["X"], rns["D"], rns["perm25"], rns["ok"], rns["H"], rns["W"])
sets.append(rb)

# ---- metrics and block bootstrap ----
rng = np.random.default_rng(62)
def counts(flag, T, D, blk):
    f, t = flag & D, T & D
    return f, t
results = {}
for S in sets:
    D, T, blk = S["D"], S["T"], S["blk"]
    ub, inv = np.unique(blk[D], return_inverse=True)
    res = {}
    def stats(flag):
        f = flag & D
        tp = np.bincount(inv, weights=(f & T)[D], minlength=len(ub))
        fp = np.bincount(inv, weights=(f & ~T)[D], minlength=len(ub))
        fn = np.bincount(inv, weights=(~f & T)[D], minlength=len(ub))
        return tp, fp, fn
    def f1_of(tp, fp, fn):
        p = tp.sum() / max(tp.sum() + fp.sum(), 1); r = tp.sum() / max(tp.sum() + fn.sum(), 1)
        return 2 * p * r / max(p + r, 1e-9), p, r
    c0_pix = stats(S["flags"]["C0"][0]); c0_pat = stats(S["flags"]["C0"][1])
    arms_out = {}
    for arm in ["C0"] + ARMS:
        if arm == "C0":
            pix_per, pat_per = [c0_pix], [c0_pat]
        else:
            pix_per = [stats(S["flags"][f"{arm}_{s}"][0]) for s in SEEDS]
            pat_per = [stats(S["flags"][f"{arm}_{s}"][1]) for s in SEEDS]
        pf = [f1_of(*x) for x in pix_per]; pa = [f1_of(*x) for x in pat_per]
        arms_out[arm] = {"pixel_F1_seed_mean": round(float(np.mean([x[0] for x in pf])), 4),
                         "pixel_F1_seed_range": [round(float(min(x[0] for x in pf)), 4), round(float(max(x[0] for x in pf)), 4)],
                         "patch_F1_seed_mean": round(float(np.mean([x[0] for x in pa])), 4),
                         "patch_F1_seed_range": [round(float(min(x[0] for x in pa)), 4), round(float(max(x[0] for x in pa)), 4)],
                         "patch_precision": round(float(np.mean([x[1] for x in pa])), 4), "patch_recall": round(float(np.mean([x[2] for x in pa])), 4),
                         "pixel_precision": round(float(np.mean([x[1] for x in pf])), 4), "pixel_recall": round(float(np.mean([x[2] for x in pf])), 4)}
        arms_out[arm]["_pix"] = pix_per; arms_out[arm]["_pat"] = pat_per
    # bootstrap: 1000 block resamples, mean over seeds, difference vs C0 (98.3 % intervals)
    reps = 1000; idx_reps = [rng.integers(0, len(ub), len(ub)) for _ in range(reps)]
    boot = {}
    for kind, ki in (("pixel", "_pix"), ("patch", "_pat")):
        base = []
        for r_ in idx_reps:
            tp, fp, fn = c0_pix if kind == "pixel" else c0_pat
            base.append(f1_of(tp[r_], fp[r_], fn[r_])[0])
        base = np.array(base)
        for arm in ARMS:
            diffs = []
            for r_ in idx_reps:
                v = []
                for (tp, fp, fn) in arms_out[arm][ki]:
                    v.append(f1_of(tp[r_], fp[r_], fn[r_])[0])
                diffs.append(np.mean(v))
            d = np.array(diffs) - base
            boot.setdefault(arm, {})[kind] = {"mean_diff": round(float(np.mean(d)), 4),
                "ci98.3": [round(float(np.percentile(d, 0.85)), 4), round(float(np.percentile(d, 99.15)), 4)]}
    for arm in arms_out:
        arms_out[arm].pop("_pix"); arms_out[arm].pop("_pat")
    results[S["name"]] = {"arms": arms_out, "bootstrap_vs_C0": boot, "n_D": int(D.sum()), "target_share": round(float(T[D].mean()), 4)}
    print(S["name"], "C0 pixel", arms_out["C0"]["pixel_F1_seed_mean"], "C0 patch", arms_out["C0"]["patch_F1_seed_mean"], flush=True)

# ---- verdict per rule ----
verdict = {}
for arm in ARMS:
    pri = {}
    for name, key in (("box2", "pixel"), ("california", "patch"), ("ribatejo", "patch")):
        d = results[name]["arms"][arm][f"{key}_F1_seed_mean"] - results[name]["arms"]["C0"][f"{key}_F1_seed_mean"]
        ci = results[name]["bootstrap_vs_C0"][arm][key]["ci98.3"]
        pri[name] = {"diff": round(float(d), 4), "ci98.3": ci, "ci_excludes_zero": (ci[0] > 0 or ci[1] < 0), "beats_C0": d > 0, "loss_over_0.02": d < -0.02}
    cond1 = all(v["beats_C0"] for v in pri.values())
    cond2 = sum(v["ci_excludes_zero"] and v["diff"] > 0 for v in pri.values()) >= 2
    cond3 = not any(v["loss_over_0.02"] for v in pri.values())
    verdict[arm] = {"sets": pri, "cond1_beats_on_all_three": cond1, "cond2_CI_excludes_0_on_two": cond2, "cond3_no_loss_over_0.02": cond3,
                    "robust_fix": bool(cond1 and cond2 and cond3)}
results["verdict"] = verdict
(OUT / "t62_scores.json").write_text(json.dumps(results, indent=1, default=float, ensure_ascii=False))
print(json.dumps(verdict, indent=1, default=float, ensure_ascii=False))
