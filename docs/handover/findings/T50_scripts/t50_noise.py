"""T50 test 5: label noise. Train on all Alqueva with perturbed labels, apply to box 2, score against clean COS / OSM.

Usage: python -I t50_noise.py <repo> <outdir>
Writes <outdir>/T50_noise.csv, T50_noise.json
"""
import csv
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
SEED = 50
A, B = T["load_case"]("alqueva_olive"), T["load_case"]("alentejo_box2")
base = np.load(OUT / "T50_base.npz")
yA = A["c25perm"].ravel()
idxA = T["sample"](A["D"].ravel(), np.random.default_rng(45))
rows = []


def run(name, idx, y):
    _, p = T["fit_predict"](T["lgbm"], A["X"][idx], y, B["X"])
    f = T["finish"](B, p.reshape(B["H"], B["W"]) > 0.5)
    row = {"variant": name, "train_px": int(len(idx)), "train_pos_share": round(float(np.mean(y)), 4)}
    for tn, tg in (("cos", "c25perm"), ("osm", "osm_perm")):
        e = T["prf"](f, B[tg], B["D"])
        row[f"{tn}_P"], row[f"{tn}_R"], row[f"{tn}_F1"] = round(e["P"], 4), round(e["R"], 4), round(e["F1"], 4)
    row["flag_ha_D"] = round(float((f & B["D"]).sum()) * 0.01, 1)
    rows.append(row)
    print(row, round(time.time() - T0), flush=True)
    return f


run("clean_COS", idxA, yA[idxA])
rng = np.random.default_rng(SEED)
for r in (0.05, 0.10, 0.20, 0.30):
    y = yA[idxA].copy()
    fl = rng.random(len(y)) < r
    y[fl] = ~y[fl]
    run(f"flip_symmetric_{int(r*100)}pct", idxA, y)
for r in (0.10, 0.20, 0.40):
    y = yA[idxA].copy()
    fl = y & (rng.random(len(y)) < r)
    y[fl] = False
    run(f"flip_pos_to_neg_{int(r*100)}pct", idxA, y)
edge = ndimage.binary_dilation(A["c25perm"], iterations=2) & ~ndimage.binary_erosion(A["c25perm"], iterations=2)
idx = T["sample"]((A["D"] & ~edge).ravel(), np.random.default_rng(45))
run("drop_within_20m_of_COS_edge", idx, yA[idx])
yO = A["osm_perm"].ravel()
run("train_on_OSM_labels", idxA, yO[idxA])
agree = A["D"] & (A["c25perm"] == A["osm_perm"])
idx = T["sample"](agree.ravel(), np.random.default_rng(45))
run("train_where_COS_and_OSM_agree", idx, yA[idx])

f = base["box2_M1"]
D = B["D"]
fp_cos = f & ~B["c25perm"] & D
fn_cos = ~f & B["c25perm"] & D
info = {"box2_M1_fp_vs_COS_px": int(fp_cos.sum()), "fp_share_OSM_orchard_or_vineyard": float(B["osm_perm"][fp_cos].mean()),
        "box2_M1_fn_vs_COS_px": int(fn_cos.sum()), "fn_share_OSM_orchard_or_vineyard": float(B["osm_perm"][fn_cos].mean()),
        "box2_COS_OSM_agreement_on_D": float((B["c25perm"] == B["osm_perm"])[D].mean()),
        "alq_COS_OSM_agreement_on_D": float((A["c25perm"] == A["osm_perm"])[A["D"]].mean()),
        "alq_edge_px_share_of_D": float(edge[A["D"]].mean())}
fp_osm = f & ~B["osm_perm"] & D
info["box2_M1_fp_vs_OSM_share_COS_positive"] = float(B["c25perm"][fp_osm].mean())
info["runtime_s"] = round(time.time() - T0)
with open(OUT / "T50_noise.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
(OUT / "T50_noise.json").write_text(json.dumps(info, indent=1))
print(json.dumps(info, indent=1))
