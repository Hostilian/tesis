"""T50 test 1: date sensitivity of the frozen M1 across the T41 main-set pairs (no refit).

Usage: python -I t50_dates.py <repo> <outdir>
Writes <outdir>/T50_dates.csv and T50_dates_summary.json
"""
import csv
import json
import sys
import time
from pathlib import Path

import lightgbm as lgb
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import HO, load_t45  # noqa: E402

REPO, OUT = Path(sys.argv[1]), Path(sys.argv[2])
T = load_t45(REPO, OUT)
T0 = time.time()
base = np.load(OUT / "T50_base.npz")
fold = base["alq_fold"]
models = {k: lgb.Booster(model_file=str(OUT / f"models/M1_fold{k}.txt")) for k in range(5)}
mall = lgb.Booster(model_file=str(OUT / "models/M1_all.txt"))
B4 = ("blue", "red", "nir", "swir16")
rows = []
for cid in ("alqueva_olive", "alentejo_box2"):
    c = T["load_case"](cid)
    S0 = {k: c["S"][k] for k in c["S"].files}
    Dd = np.load(OUT / f"{cid}_dates.npz")
    dj = json.loads((OUT / f"{cid}_dates.json").read_text())["dates"]
    ok = {d for d, v in dj.items() if v["valid_share"] >= 0.95}
    d18 = sorted(d for d in dj if d.startswith("2018") and d in ok)
    d25 = sorted(d for d in dj if d.startswith("2025") and d in ok)
    ref = base["alq_M1" if cid == "alqueva_olive" else "box2_M1"]
    for b18 in d18:
        for a25 in d25:
            for var in ("A", "B"):
                S = dict(S0)
                lays = {"pub2018": b18, "pub2025": a25}
                if var == "B":
                    lays.update({"ann2018": b18, "ann2025": a25})
                for lay, d in lays.items():
                    for b in B4:
                        S[f"{lay}_{b}"] = Dd[f"{d}_{b}"]
                _, X, _ = T["features"](S)
                X = X.reshape(-1, X.shape[-1])
                if cid == "alqueva_olive":
                    p = np.zeros(len(X), "float32")
                    for k, m in models.items():
                        sel = (fold == k).ravel()
                        p[sel] = m.predict(X[sel], num_threads=2)
                else:
                    p = mall.predict(X, num_threads=2).astype("float32")
                cc = dict(c)
                cc["joint"] = Dd[f"{b18}_valid"] & Dd[f"{a25}_valid"]
                cc["water"] = Dd[f"{b18}_water"] | Dd[f"{a25}_water"]
                f = T["finish"](cc, p.reshape(c["H"], c["W"]) > 0.5)
                pc, po = T["prf"](f, c["c25perm"], c["D"]), T["prf"](f, c["osm_perm"], c["D"])
                rows.append({"box": cid, "variant": var, "d2018": b18, "d2025": a25,
                             "published_pair": b18 == "20180818" and a25 == "20250821",
                             "flag_ha_D": round(float((f & c["D"]).sum()) * 0.01, 1), "flag_ha_box": round(float(f.sum()) * 0.01, 1),
                             "cos_P": round(pc["P"], 4), "cos_R": round(pc["R"], 4), "cos_F1": round(pc["F1"], 4),
                             "osm_P": round(po["P"], 4), "osm_R": round(po["R"], 4), "osm_F1": round(po["F1"], 4),
                             "jaccard_vs_published": round(float((f & ref).sum() / max((f | ref).sum(), 1)), 4)})
        print(cid, b18, round(time.time() - T0), flush=True)
    print(cid, "dropped (valid<0.95):", sorted(set(dj) - ok), flush=True)
with open(OUT / "T50_dates.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
summ = {}
for cid in ("alqueva_olive", "alentejo_box2"):
    for var in ("A", "B"):
        R = [r for r in rows if r["box"] == cid and r["variant"] == var]
        e = {"n_pairs": len(R)}
        for k in ("flag_ha_D", "flag_ha_box", "cos_F1", "osm_F1", "cos_P", "cos_R", "jaccard_vs_published"):
            v = np.array([r[k] for r in R])
            e[k] = {"min": float(v.min()), "p25": float(np.percentile(v, 25)), "median": float(np.median(v)),
                    "p75": float(np.percentile(v, 75)), "max": float(v.max())}
        pub = [r for r in R if r["published_pair"]]
        if pub:
            e["published"] = pub[0]
            e["published_pct_flag_ha_D"] = float(np.mean([r["flag_ha_D"] <= pub[0]["flag_ha_D"] for r in R]) * 100)
            e["published_pct_cos_F1"] = float(np.mean([r["cos_F1"] <= pub[0]["cos_F1"] for r in R]) * 100)
        summ[f"{cid}_{var}"] = e
summ["runtime_s"] = round(time.time() - T0)
(OUT / "T50_dates_summary.json").write_text(json.dumps(summ, indent=1, default=str))
print("done", summ["runtime_s"])
