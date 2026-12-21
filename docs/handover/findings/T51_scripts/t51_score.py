"""T51 step 3: apply the frozen M1 (unchanged) to the 4 pre-registered boxes; score vs CDL 2025 (T51_rule.md).

Usage: python -I -W ignore t51_score.py <repo> <s2 dir> <frozen model txt> <outdir>
"""
import json, sys
from pathlib import Path
import lightgbm as lgb
import numpy as np
from scipy import ndimage
sys.path.insert(0, str(Path(__file__).resolve().parent))
from t51_common import features  # noqa: E402
REPO, S2, MODEL, OUT = (Path(a).resolve() for a in sys.argv[1:5]); OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(REPO / "pipeline" / "src"))
import case_study as cs  # noqa: E402
P = [66, 67, 68, 69, 71, 72, 74, 75, 76, 77, 204, 210, 211, 212, 215, 217, 218, 220, 223]
WT = [83, 111]
mdl = lgb.Booster(model_file=str(MODEL))
scenes = json.loads((S2 / "T51_scenes.json").read_text())
boxes = [b["cell"] for b in scenes["boxes"]]
res, fl, tg, dom, blk, bid = {}, {}, {}, {}, {}, {}
rows = []
for k, cell in enumerate(boxes):
    S = dict(np.load(S2 / f"{cell}_bands.npz"))
    C = dict(np.load(S2 / f"{cell}_cdl.npz"))
    names, X = features(S); X = X.reshape(-1, len(names))
    H, W = S["pub2018_valid"].shape
    p = mdl.predict(X).reshape(H, W)
    joint = S["pub2018_valid"] & S["pub2025_valid"]
    water = S["water_pub2018"] | S["water_pub2025"]
    d_pub = (S["pub2025_nir"] - S["pub2025_red"]) / (S["pub2025_nir"] + S["pub2025_red"]) - (S["pub2018_nir"] - S["pub2018_red"]) / (S["pub2018_nir"] + S["pub2018_red"])
    g = lambda y: ((S[f"ann{y}_nir"] - S[f"ann{y}_red"]) / (S[f"ann{y}_nir"] + S[f"ann{y}_red"]) - (S["ann2018_nir"] - S["ann2018_red"]) / (S["ann2018_nir"] + S["ann2018_red"]))
    post = lambda f: cs.keep_patches_ge(f & joint & ~water, 100)
    flags = {"M1": post(p > 0.5), "B012": post(np.nan_to_num(d_pub, nan=-9) > 0.12),
             "P2": post((np.nan_to_num(g(2024), nan=-9) > 0.08) & (np.nan_to_num(g(2025), nan=-9) > 0.08))}
    D = joint & ~np.isin(C["cdl2018"], P) & ~np.isin(C["cdl2018"], WT)
    target = np.isin(C["cdl2025"], P)
    ag = np.isin(C["cdl2018"], list(range(1, 62)) + list(range(66, 78)) + list(range(204, 255)))
    fl[cell], tg[cell], dom[cell] = flags, target, D
    blk[cell] = ((np.arange(H)[:, None] // 100) * 1000 + (np.arange(W)[None, :] // 100)) * np.ones((H, W), int)
    bid[cell] = k
    for name, f in flags.items():
        tp = int((f & target & D).sum()); fp = int((f & ~target & D).sum()); fn = int((~f & target & D).sum()); tn = int((~f & ~target & D).sum())
        pr = tp / max(tp + fp, 1); rc = tp / max(tp + fn, 1)
        rows.append({"cell": cell, "option": name, "P": pr, "R": rc, "F1": 2 * pr * rc / max(pr + rc, 1e-9), "acc": (tp + tn) / max(D.sum(), 1),
                     "D_px": int(D.sum()), "target_share_D": float(target[D].mean()), "majority_acc": float(max(target[D].mean(), 1 - target[D].mean())),
                     "farm_false_flag": float(f[D & ag & ~target].mean()) if (D & ag & ~target).any() else None})
    print(cell, round(float(p[D].mean()), 3), flush=True)
# pooled bootstrap, 1 km blocks over all boxes
allb, allD = [], []
for cell in boxes:
    allb.append(np.where(dom[cell], blk[cell] + bid[cell] * 10_000_000, -1).ravel())
ub = np.concatenate(allb); keep = ub >= 0
_, bix = np.unique(ub[keep], return_inverse=True); nb = bix.max() + 1
def stats(opt):
    cnts = np.zeros((nb, 4))
    off = 0
    for cell in boxes:
        f = fl[cell][opt].ravel(); t = tg[cell].ravel(); d = dom[cell].ravel()
        m = d
        cnts_c = np.stack([f & t, f & ~t, ~f & t, ~f & ~t], 1)[m]
        cnts_b = ub[np.flatnonzero(m)]
        ids = np.searchsorted(np.unique(ub[keep]), cnts_b)
        for c in range(4):
            cnts[:, c] += np.bincount(ids, cnts_c[:, c], nb)
    return cnts
rng = np.random.default_rng(51); reps = 1000
draws = rng.integers(0, nb, (reps, nb))
C = {o: stats(o) for o in ("M1", "B012", "P2")}
def f1s(c):
    s = c[draws].sum(1)
    return 2 * s[:, 0] / np.maximum(2 * s[:, 0] + s[:, 1] + s[:, 2], 1), (s[:, 0] + s[:, 3]) / s.sum(1)
F = {o: f1s(C[o]) for o in C}
boot = {"F1_M1_ci95": np.percentile(F["M1"][0], [2.5, 97.5]).tolist(), "acc_M1_ci95": np.percentile(F["M1"][1], [2.5, 97.5]).tolist(),
        "dF1_M1_minus_B012_ci95": np.percentile(F["M1"][0] - F["B012"][0], [2.5, 97.5]).tolist(),
        "dF1_M1_minus_P2_ci95": np.percentile(F["M1"][0] - F["P2"][0], [2.5, 97.5]).tolist()}
# sign-flip (paired, correct pixels by block)
def correct(opt):
    out = np.zeros(nb)
    for cell in boxes:
        t = tg[cell].ravel(); d = dom[cell].ravel(); f = fl[cell][opt].ravel()
        ids = np.searchsorted(np.unique(ub[keep]), ub[np.flatnonzero(d)])
        out += np.bincount(ids, (f == t)[d], nb)
    return out
da = correct("M1") - correct("B012")
sg = np.random.default_rng(51).choice([-1, 1], (10_000, nb))
p1 = float((1 + ((sg * da).sum(1) >= da.sum()).sum()) / 10_001)
pooled = {o: {"F1": float(2 * C[o][:, 0].sum() / (2 * C[o][:, 0].sum() + C[o][:, 1].sum() + C[o][:, 2].sum())),
              "acc": float((C[o][:, 0].sum() + C[o][:, 3].sum()) / C[o].sum())} for o in C}
out = {"rows": rows, "pooled": pooled, "bootstrap": boot, "signflip_M1_vs_B012_p": p1, "blocks": int(nb), "boxes": boxes}
(OUT / "T51_scores.json").write_text(json.dumps(out, indent=1, default=float))
import csv
with open(OUT / "T51_scores.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print(json.dumps({"pooled": pooled, "boot": boot, "p": p1}, indent=1, default=float))
