"""T50 tests 6 and 7: failure analysis (young orchards, vineyards, pivot land, false positives) and T16b readiness.

Usage: python -I t50_failure.py <repo> <outdir>
Writes <outdir>/T50_failure.json, T50_fields_failure.csv, T50_t16b.json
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
base = np.load(OUT / "T50_base.npz")
t45 = np.load(HO / "T45_data/T45_masks.npz")
res, frows = {}, []
for cid, pre in (("alqueva_olive", "alq"), ("alentejo_box2", "box2")):
    c = T["load_case"](cid)
    f, D, tg = base[f"{pre}_M1"], c["D"], c["c25perm"]
    X = c["X"].reshape(c["H"], c["W"], -1)
    col = {n: X[..., i] for i, n in enumerate(c["names"])}
    pos = D & tg
    e = {}

    def rec(mask):
        n = int(mask.sum())
        return {"n_px": n, "recall": round(float(f[mask].mean()), 4) if n else None,
                "recall_B012": round(float(t45[f"{pre}_B012"][mask].mean()), 4) if n else None}

    n25 = col["pub_ndvi_2025"]
    e["recall_by_ndvi2025"] = {f"{lo}-{hi}": rec(pos & (n25 >= lo) & (n25 < hi))
                               for lo, hi in ((-1, 0.2), (0.2, 0.3), (0.3, 0.4), (0.4, 0.5), (0.5, 0.6), (0.6, 2))}
    n18 = col["pub_ndvi_2018"]
    e["recall_by_2018_state"] = {"green_2018_ndvi_gt_0.5": rec(pos & (n18 > 0.5)), "not_green_2018": rec(pos & (n18 <= 0.5))}
    if cid == "alqueva_olive":
        fy = np.load(HO / "T20_data/T20_pixel_first_year.npy")
        e["recall_by_T20_first_crossing_year"] = {str(y): rec(pos & (fy == y)) for y in (0, 2019, 2020, 2021, 2022, 2023, 2024, 2025)}
    fp = f & ~tg & D
    e["false_positives"] = {"n_px": int(fp.sum()),
                            "share_green_2018": round(float((n18 > 0.5)[fp].mean()), 4),
                            "share_ndvi2025_lt_0.3": round(float((n25 < 0.3)[fp].mean()), 4),
                            "share_osm_farmland": round(float(c["osm_farm"][fp].mean()), 4),
                            "share_osm_orchard_vineyard": round(float(c["osm_perm"][fp].mean()), 4),
                            "median_ndvi_slope": round(float(np.nanmedian(col["ndvi_slope"][fp])), 4),
                            "median_abs_amp": round(float(np.nanmedian(col["abs_amp"][fp])), 4)}
    fn = ~f & tg & D
    e["false_negatives"] = {"n_px": int(fn.sum()), "share_green_2018": round(float((n18 > 0.5)[fn].mean()), 4),
                            "share_ndvi2025_lt_0.3": round(float((n25 < 0.3)[fn].mean()), 4),
                            "median_ndvi_2025": round(float(np.nanmedian(n25[fn])), 4),
                            "median_ndvi_2025_true_positives": round(float(np.nanmedian(n25[f & tg & D])), 4),
                            "median_ndvi_slope": round(float(np.nanmedian(col["ndvi_slope"][fn])), 4),
                            "median_ndvi_slope_true_positives": round(float(np.nanmedian(col["ndvi_slope"][f & tg & D])), 4)}
    fields = T["osm_fields"](c)
    grp = {}
    for x in fields:
        sh = float(f[x["mask"]].mean())
        ha = x["n"] * 0.01
        kind = ("new_" if x["new"] else "old_") + x["cls"]
        sz = "<2ha" if ha < 2 else "2-5ha" if ha < 5 else "5-20ha" if ha < 20 else ">=20ha"
        m = x["mask"]
        frows.append({"box": cid, "osm_id": x["id"], "kind": kind, "ha": round(ha, 2), "size_bin": sz,
                      "M1_flagged_share": round(sh, 4), "B012_flagged_share": round(float(t45[f"{pre}_B012"][m].mean()), 4),
                      "median_ndvi_2025": round(float(np.nanmedian(n25[m])), 3), "median_ndvi_2018": round(float(np.nanmedian(n18[m])), 3),
                      "median_ndvi_slope": round(float(np.nanmedian(col["ndvi_slope"][m])), 4),
                      "median_abs_amp": round(float(np.nanmedian(col["abs_amp"][m])), 4)})
        grp.setdefault(kind, []).append(frows[-1])
    summ = {}
    for kind, L in grp.items():
        s = {"fields": len(L), "detected_ge50": sum(r["M1_flagged_share"] >= 0.5 for r in L),
             "missed_lt10": sum(r["M1_flagged_share"] < 0.1 for r in L),
             "median_flagged_share": round(float(np.median([r["M1_flagged_share"] for r in L])), 3),
             "median_ndvi_2025": round(float(np.median([r["median_ndvi_2025"] for r in L])), 3),
             "median_ndvi_slope": round(float(np.median([r["median_ndvi_slope"] for r in L])), 4),
             "median_abs_amp": round(float(np.median([r["median_abs_amp"] for r in L])), 4)}
        if kind.startswith("new"):
            s["by_size"] = {b: {"fields": len([r for r in L if r["size_bin"] == b]),
                                "detected_ge50": sum(r["M1_flagged_share"] >= 0.5 for r in L if r["size_bin"] == b)}
                            for b in ("<2ha", "2-5ha", "5-20ha", ">=20ha")}
            yng = [r for r in L if r["median_ndvi_2025"] < 0.35]
            s["young_canopy_ndvi2025_lt_0.35"] = {"fields": len(yng), "detected_ge50": sum(r["M1_flagged_share"] >= 0.5 for r in yng),
                                                  "missed_lt10": sum(r["M1_flagged_share"] < 0.1 for r in yng)}
        summ[kind] = s
    e["osm_fields"] = summ
    res[cid] = e
    if cid == "alqueva_olive":
        cA = c
    print(cid, round(time.time() - T0), flush=True)
with open(OUT / "T50_fields_failure.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(frows[0]))
    w.writeheader()
    w.writerows(frows)
(OUT / "T50_failure.json").write_text(json.dumps(res, indent=1))

# ---------------- T16b readiness and dry run (Stehman 2014, strata != map classes)
des = json.loads((HO / "T16b_buffer/T16b_design.json").read_text())
pts = json.loads((HO / "T16b_buffer/T16b_answer_key_points.geojson").read_text())["features"]
c = cA
M1 = base["alq_M1"]
strata = list(des["strata"])
Nh = {h: des["strata"][h]["N_pixels"] for h in strata}
recs = []
for p in pts:
    q = p["properties"]
    r_, c_ = q["row"], q["col"]
    recs.append({"h": q["map_stratum"], "m1": bool(M1[r_, c_]), "b030": bool(t45["alq_B030"][r_, c_]),
                 "cos_new": bool(c["c25perm"][r_, c_] & c["D"][r_, c_]), "osm_new": bool(c["osm_perm"][r_, c_] & c["D"][r_, c_]),
                 "inD": bool(c["D"][r_, c_])})
out = {"points": len(recs), "M1_positive_by_stratum": {h: sum(x["m1"] for x in recs if x["h"] == h) for h in strata},
       "n_by_stratum": {h: sum(1 for x in recs if x["h"] == h) for h in strata},
       "points_in_D": sum(x["inD"] for x in recs)}
joint = np.load(HO / "ndvi_mask.npz")["joint"]
assert sum(Nh.values()) == int(joint.sum()), "strata do not cover the joint-valid population"


def ratio(yk, xk):
    """Stehman (2014) stratified ratio estimator R = sum N_h ybar_h / sum N_h xbar_h, with its variance."""
    Y = sum(Nh[h] * np.mean([yk(x) for x in recs if x["h"] == h]) for h in strata)
    Xt = sum(Nh[h] * np.mean([xk(x) for x in recs if x["h"] == h]) for h in strata)
    R = Y / Xt
    v = 0.0
    for h in strata:
        xs = [x for x in recs if x["h"] == h]
        u = np.array([yk(x) - R * xk(x) for x in xs], float)
        v += Nh[h] ** 2 * (1 - len(xs) / Nh[h]) * u.var(ddof=1) / len(xs)
    return float(R), float(np.sqrt(v) / Xt)


def total(yk):
    t = sum(Nh[h] * np.mean([yk(x) for x in recs if x["h"] == h]) for h in strata)
    v = 0.0
    for h in strata:
        a = np.array([yk(x) for x in recs if x["h"] == h], float)
        v += Nh[h] ** 2 * (1 - len(a) / Nh[h]) * a.var(ddof=1) / len(a)
    return float(t) * 0.01, float(np.sqrt(v)) * 0.01


dry = {}
pop = joint
for mp in ("m1", "b030"):
    full = M1 if mp == "m1" else t45["alq_B030"]
    for ref in ("cos_new", "osm_new"):
        refmap = (c["c25perm"] if ref == "cos_new" else c["osm_perm"]) & c["D"]
        ua, ua_se = ratio(lambda x: x[mp] and x[ref], lambda x: x[mp])
        pa, pa_se = ratio(lambda x: x[mp] and x[ref], lambda x: x[ref])
        ar, ar_se = total(lambda x: x[ref])
        tp = int((full & refmap & pop).sum())
        dry[f"{mp}_vs_{ref}"] = {"UA_est": round(ua, 3), "UA_95ci_halfwidth": round(1.96 * ua_se, 3),
                                 "UA_census": round(tp / int((full & pop).sum()), 3),
                                 "PA_est": round(pa, 3), "PA_95ci_halfwidth": round(1.96 * pa_se, 3),
                                 "PA_census": round(tp / int((refmap & pop).sum()), 3),
                                 "ref_area_est_ha": round(ar, 0), "ref_area_95ci_halfwidth_ha": round(1.96 * ar_se, 0),
                                 "ref_area_census_ha": round(float((refmap & pop).sum()) * 0.01, 0)}
out["dry_run_stand_in_labels"] = dry
(OUT / "T50_t16b.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
