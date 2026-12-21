"""Summaries for T25_result.md. Usage: python -I summarise.py <outdir>"""
import csv, json, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
OUT = Path(sys.argv[1])
YRS = list(range(2019, 2026))
res = {}
for name in ("T25_patch_trajectories.csv", "T25_patch_trajectories_published_ends.csv"):
    rows = list(csv.DictReader(open(OUT / name)))
    S = {}
    for cc in ("increase", "decrease"):
        R = [r for r in rows if r["change_class"] == cc]
        s = {"n": len(R), "ha": round(sum(float(r["area_ha"]) for r in R), 2)}
        for mode in ("raw", "centred"):
            fy = defaultdict(lambda: [0, 0.0]); cl = defaultdict(lambda: [0, 0.0])
            grp = defaultdict(lambda: {"n": 0, "ha": 0.0, "first": defaultdict(int), "class": defaultdict(int)})
            for r in R:
                k = r[f"first_cross_{mode}"] or "never"; a = float(r["area_ha"])
                fy[k][0] += 1; fy[k][1] += a
                cl[r[f"class_{mode}"]][0] += 1; cl[r[f"class_{mode}"]][1] += a
                g = grp[r["cos_group"]]; g["n"] += 1; g["ha"] += a; g["first"][k] += 1; g["class"][r[f"class_{mode}"]] += 1
            s[mode] = {"first": {k: [v[0], round(v[1], 2)] for k, v in sorted(fy.items())},
                       "class": {k: [v[0], round(v[1], 2)] for k, v in cl.items()},
                       "lost2025": sum(r[f"lost_2025_{mode}"] == "True" for r in R),
                       "cos": {k: {"n": v["n"], "ha": round(v["ha"], 2), "first": dict(v["first"]), "class": dict(v["class"])} for k, v in grp.items()}}
        S[cc] = s
    res[name] = S
# pixel check: share of patch px crossing (centred) between 2018 and 2025 ends
z = np.load(OUT / "T25_bsi_stack.npz"); lab = np.load(OUT / "T25_pixel_first_year.npz")["patch_label"]
run = json.load(open(OUT / "T25_run.json"))
rows = list(csv.DictReader(open(OUT / "T25_patch_trajectories.csv")))
d = z["2025"] - z["2018"]; m = run["scene_shift"]["main"]["box_median_delta_vs_2018"]["2025"]
inc = np.isin(lab, [i + 1 for i, r in enumerate(rows) if r["change_class"] == "increase"])
dec = np.isin(lab, [i + 1 for i, r in enumerate(rows) if r["change_class"] == "decrease"])
res["pixel_check_rule_ends"] = {"inc_px": int(inc.sum()), "dec_px": int(dec.sum()),
    "inc_share_centred_gt_t": float(np.nanmean((d - m)[inc] > 0.05)), "dec_share_centred_lt_minus_t": float(np.nanmean((d - m)[dec] < -0.05)),
    "inc_share_raw_gt_t": float(np.nanmean(d[inc] > 0.05)), "dec_share_raw_lt_minus_t": float(np.nanmean(d[dec] < -0.05))}
# COS group membership overview
g = defaultdict(lambda: [0, 0.0])
for r in rows: g[(r["change_class"], r["cos_group"], r["cos2018_n4"], r["cos2025_n4"])][0] += 1; g[(r["change_class"], r["cos_group"], r["cos2018_n4"], r["cos2025_n4"])][1] += float(r["area_ha"])
res["cos_transitions"] = {" | ".join(k): [v[0], round(v[1], 2)] for k, v in sorted(g.items(), key=lambda x: -x[1][1])}
(OUT / "T25_summary.json").write_text(json.dumps(res, indent=1))
print(json.dumps(res, indent=1))
