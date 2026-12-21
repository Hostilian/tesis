"""T50 tests 2 and 3: block bootstrap at five block sizes and the toroidal random-shift null.

Usage: python -I t50_boot_null.py <repo> <outdir>
Writes <outdir>/T50_bootstrap.csv, T50_null.json
"""
import csv
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import HO, load_t45  # noqa: E402

REPO, OUT = Path(sys.argv[1]), Path(sys.argv[2])
T = load_t45(REPO, OUT)
T0 = time.time()
SEED = 50
t45 = np.load(HO / "T45_data/T45_masks.npz")
base = np.load(OUT / "T50_base.npz")
rows, nulls = [], {}
for cid, pre, t39 in (("alqueva_olive", "alq", "T39_alqueva_olive_masks.npz"), ("alentejo_box2", "box2", "T39_alentejo_box2_masks.npz")):
    c = T["load_case"](cid)
    P2 = np.load(HO / "T39_data" / t39)["P2_0p08"]
    opts = {"M1": base[f"{pre}_M1"], "P2": P2, "B012": t45[f"{pre}_B012"], "B030": t45[f"{pre}_B030"]}
    D, H, W = c["D"], c["H"], c["W"]
    rr, cc = np.indices((H, W))
    # ---- bootstrap
    for bpx in (25, 50, 100, 200, 400):
        blk = (rr // bpx) * 10000 + (cc // bpx)
        ub, bix = np.unique(blk.ravel(), return_inverse=True)
        nb = len(ub)
        draws = np.random.default_rng(SEED).integers(0, nb, (1000, nb))
        Df = D.ravel()
        stats = {}
        for k, f in opts.items():
            ff = f.ravel()
            area_box = np.bincount(bix, ff, nb)[draws].sum(1) * 0.01
            area_D = np.bincount(bix, ff & Df, nb)[draws].sum(1) * 0.01
            e = {"area_box": area_box, "area_D": area_D}
            for tn, tg in (("cos", c["c25perm"].ravel()), ("osm", c["osm_perm"].ravel())):
                tp = np.bincount(bix, ff & tg & Df, nb)[draws].sum(1)
                fp = np.bincount(bix, ff & ~tg & Df, nb)[draws].sum(1)
                fn = np.bincount(bix, ~ff & tg & Df, nb)[draws].sum(1)
                e[f"{tn}_P"] = tp / np.maximum(tp + fp, 1)
                e[f"{tn}_R"] = tp / np.maximum(tp + fn, 1)
                e[f"{tn}_F1"] = 2 * tp / np.maximum(2 * tp + fp + fn, 1)
            stats[k] = e
        for k, e in stats.items():
            row = {"box": cid, "block_m": bpx * 10, "n_blocks": nb, "option": k,
                   "area_box_ha": round(float(opts[k].sum()) * 0.01, 1), "area_D_ha": round(float((opts[k] & D).sum()) * 0.01, 1)}
            for s, v in e.items():
                lo, hi = np.percentile(v, [2.5, 97.5])
                row[f"{s}_lo"], row[f"{s}_hi"] = round(float(lo), 4), round(float(hi), 4)
            if k != "P2":
                for tn in ("cos", "osm"):
                    d = e[f"{tn}_F1"] - stats["P2"][f"{tn}_F1"]
                    lo, hi = np.percentile(d, [2.5, 97.5])
                    row[f"dF1_vs_P2_{tn}_lo"], row[f"dF1_vs_P2_{tn}_hi"] = round(float(lo), 4), round(float(hi), 4)
            rows.append(row)
        print(cid, bpx, round(time.time() - T0), flush=True)
    # ---- toroidal shift null
    rng = np.random.default_rng(SEED)
    dys = rng.integers(200, H - 200 + 1, 999)
    dxs = rng.integers(200, W - 200 + 1, 999)
    out = {"offsets_first5": list(zip(dys[:5].tolist(), dxs[:5].tolist()))}
    for tn, tg in (("cos", c["c25perm"]), ("osm", c["osm_perm"])):
        tgD = tg[D]

        def f1(pred):
            tp = int((pred & tgD).sum()); fp = int((pred & ~tgD).sum()); fn = int((~pred & tgD).sum())
            return 2 * tp / max(2 * tp + fp + fn, 1)

        obs = {k: f1(f[D]) for k, f in opts.items()}
        nul = {k: np.empty(999) for k in opts}
        for i, (dy, dx) in enumerate(zip(dys, dxs)):
            for k, f in opts.items():
                nul[k][i] = f1(np.roll(f, (dy, dx), (0, 1))[D])
        e = {}
        for k in opts:
            e[k] = {"observed_F1": obs[k], "null_mean": float(nul[k].mean()), "null_p99": float(np.percentile(nul[k], 99)),
                    "null_max": float(nul[k].max()), "p": float((1 + (nul[k] >= obs[k]).sum()) / 1000)}
        d_obs = obs["M1"] - obs["P2"]
        d_nul = nul["M1"] - nul["P2"]
        e["M1_minus_P2"] = {"observed": d_obs, "null_mean": float(d_nul.mean()), "null_p99": float(np.percentile(d_nul, 99)),
                            "null_max": float(d_nul.max()), "p": float((1 + (d_nul >= d_obs).sum()) / 1000)}
        out[tn] = e
    nulls[cid] = out
    print(cid, "null", round(time.time() - T0), flush=True)
with open(OUT / "T50_bootstrap.csv", "w", newline="") as fh:
    keys = list(dict.fromkeys(k for r in rows for k in r))
    w = csv.DictWriter(fh, fieldnames=keys)
    w.writeheader()
    w.writerows(rows)
nulls["runtime_s"] = round(time.time() - T0)
(OUT / "T50_null.json").write_text(json.dumps(nulls, indent=1))
print(json.dumps(nulls, indent=1)[:3000])
