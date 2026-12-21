"""T45 step 3 (added after the pre-registered run, see T45_result.md "Additions"): head-to-head table.

All options on the same domain, targets and 1 km block bootstrap (seed 45):
 B030 (published 0.30), R1a 0.28 / R1b 0.2776 (T31), B012 (T36 R2), P2 (T39 two-year persistence, mask
 taken from T39), box 2 own 0.15, ML models (T45 out-of-fold on Alqueva, trained-on-Alqueva on box 2),
 and one exploratory rule not in any pre-registration: X2 = abs(d_pub) > 0.12 (change in either direction).
Also: how many of the T40 box-2 fields (27 new orchards on irrigated summer cropland, flagged decrease
at 0.15) each option detects.

Usage: python -I t45_compare.py <repo> <sentinel-handover dir> <outdir>
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np
from rasterio.features import rasterize
from rasterio.transform import Affine
from shapely import wkt

REPO = Path(sys.argv[1]).resolve()
HO = Path(sys.argv[2]).resolve()
OUT = Path(sys.argv[3]).resolve()
sys.path.insert(0, str(REPO / "pipeline" / "src"))
import case_study as cs  # noqa: E402

SEED = 45
M = np.load(OUT / "T45_masks.npz")


def ndvi(S, lay):
    with np.errstate(invalid="ignore", divide="ignore"):
        return (S[f"{lay}_nir"] - S[f"{lay}_red"]) / (S[f"{lay}_nir"] + S[f"{lay}_red"])


def prf(pred, tgt, dom):
    tp = int((pred & tgt & dom).sum()); fp = int((pred & ~tgt & dom).sum())
    fn = int((~pred & tgt & dom).sum()); tn = int((~pred & ~tgt & dom).sum())
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    return {"P": p, "R": r, "F1": 2 * p * r / (p + r) if p + r else 0.0, "accuracy": (tp + tn) / (tp + fp + fn + tn)}


def run(cid):
    S = np.load(OUT / f"{cid}_bands.npz")
    fj = json.loads((OUT / f"{cid}_fetch.json").read_text())
    gr = fj["grid"]
    H, W = gr["height"], gr["width"]
    joint = S["pub2018_valid"] & S["pub2025_valid"]
    water = S["water_pub2018"] | S["water_pub2025"]
    d = np.nan_to_num(ndvi(S, "pub2025") - ndvi(S, "pub2018"), nan=0.0)

    def fin(f):
        return cs.keep_patches_ge(f & joint & ~water, 100)

    if cid == "alqueva_olive":
        mk = np.load(HO / "T34_data/T34_masks.npz"); D = np.load(HO / "T36_data/T36_masks.npz")["D"]
        t39 = np.load(HO / "T39_data/T39_alqueva_olive_masks.npz"); pre = "alq_"
        rr, cc = np.indices((H, W)); halfB = ((rr // 200 + cc // 200) % 2) == 1
    else:
        mk = np.load(HO / "T38_data/T38_box2_t015_masks.npz"); D = np.load(HO / "T39_data/T39_alentejo_box2_masks.npz")["D"]
        t39 = np.load(HO / "T39_data/T39_alentejo_box2_masks.npz"); pre = "box2_"; halfB = None
    flags = {"B030": fin(d > 0.30), "R1a_028": fin(d > 0.28), "R1b_02776": fin(d > 0.2776),
             "B012": fin(d > 0.12), "P2_T39": t39["P2_0p08"]}
    if cid != "alqueva_olive":
        flags["B015_own"] = fin(d > 0.15)
    flags["X2_absdpub_012_exploratory"] = fin(np.abs(d) > 0.12)
    for k in ("M1_lgbm_F1", "M2_rf_F1", "M1_lgbm_F2ctx"):
        flags[k] = M[pre + k]
    checks = {"B030_vs_T45_masks": int((flags["B030"] ^ M[pre + "B030"]).sum()),
              "B012_vs_T45_masks": int((flags["B012"] ^ M[pre + "B012"]).sum())}
    tg = {"cos": mk["c25perm"], "osm": mk["osm_perm"]}

    # bootstrap
    def boot(dom):
        b = ((np.indices((H, W))[0] // 100) * 1000 + np.indices((H, W))[1] // 100)[dom]
        _, bix = np.unique(b, return_inverse=True); nb = bix.max() + 1
        draws = np.random.default_rng(SEED).integers(0, nb, (1000, nb))
        out = {}
        for t, T in tg.items():
            T = T[dom]; st = {}
            for k, f in flags.items():
                pr = f[dom]
                c = np.stack([np.bincount(bix, pr & T, nb), np.bincount(bix, pr & ~T, nb), np.bincount(bix, ~pr & T, nb)], 1)
                s = c[draws].sum(1)
                st[k] = (2 * s[:, 0] / np.maximum(2 * s[:, 0] + s[:, 1] + s[:, 2], 1), s[:, 0] / np.maximum(s[:, 0] + s[:, 1], 1))
            for k in flags:
                e = {"F1_ci95": np.percentile(st[k][0], [2.5, 97.5]).tolist(),
                     "P_ci95": np.percentile(st[k][1], [2.5, 97.5]).tolist()}
                for r in ("P2_T39", "B012"):
                    if r != k:
                        e[f"dF1_vs_{r}_ci95"] = np.percentile(st[k][0] - st[r][0], [2.5, 97.5]).tolist()
                        e[f"dP_vs_{r}_ci95"] = np.percentile(st[k][1] - st[r][1], [2.5, 97.5]).tolist()
                out.setdefault(k, {})[t] = e
        return out, int(nb)

    res = {}
    for scope, dom in (("full", D),) + ((("halfB", D & halfB),) if halfB is not None else ()):
        bs, nb = boot(dom)
        res[scope] = {"blocks_1km": nb}
        for k, f in flags.items():
            res[scope][k] = {t: {**prf(f, T, dom), **bs[k][t]} for t, T in tg.items()}
            res[scope][k]["flagged_ha_box"] = round(float(f.sum()) * 0.01, 2)
            res[scope][k]["farmland_false_flag_share_D"] = float(f[dom & mk["osm_farm"]].mean())
            both = joint & mk["c18perm"] & mk["c25perm"]
            res[scope][k]["cos_perm_both_years_flagged_share"] = float(f[both].mean())

    t40 = None
    if cid != "alqueva_olive":
        tr = Affine(*gr["transform"][:6])
        feats = json.loads((HO / "T40_data/T40_fields.geojson").read_text())["features"]
        rows = []
        for ft in feats:
            p = ft["properties"]
            m = rasterize([(wkt.loads(p["utm_wkt"]), 1)], out_shape=(H, W), transform=tr, fill=0, dtype="uint8").astype(bool)
            rows.append({"osm": p["osm_record"], "group": p["group"], "px": int(m.sum()),
                         **{k: round(float(f[m].mean()), 3) for k, f in flags.items()}})
        t40 = {"rows": rows, "summary": {}}
        for grp in sorted({r["group"] for r in rows}):
            rs = [r for r in rows if r["group"] == grp]
            t40["summary"][grp] = {k: {"n": len(rs), "detected_ge50": sum(r[k] >= 0.5 for r in rs),
                                       "missed_lt10": sum(r[k] < 0.1 for r in rs)} for k in flags}
    return {"checks": checks, "scores": res, "t40": t40}


out = {"alqueva_olive": run("alqueva_olive"), "alentejo_box2": run("alentejo_box2")}
(OUT / "T45_compare.json").write_text(json.dumps(out, indent=1))
with open(OUT / "T45_head_to_head.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["box", "scope", "option", "target", "P", "R", "F1", "accuracy", "F1_lo", "F1_hi",
                "dF1_vs_P2_lo", "dF1_vs_P2_hi", "dP_vs_P2_lo", "dP_vs_P2_hi", "dF1_vs_B012_lo", "dF1_vs_B012_hi",
                "flagged_ha_box", "farmland_false_flag_share", "cos_perm_both_years_flagged_share"])
    for cid, r in out.items():
        for scope, s in r["scores"].items():
            for k, v in s.items():
                if k == "blocks_1km":
                    continue
                for t in ("cos", "osm"):
                    e = v[t]
                    g = lambda key: e.get(key, [None, None])
                    w.writerow([cid, scope, k, t] + [round(e[x], 4) for x in ("P", "R", "F1", "accuracy")]
                               + [round(x, 4) if x is not None else "" for x in
                                  g("F1_ci95") + g("dF1_vs_P2_T39_ci95") + g("dP_vs_P2_T39_ci95") + g("dF1_vs_B012_ci95")]
                               + [v["flagged_ha_box"], round(v["farmland_false_flag_share_D"], 4),
                                  round(v["cos_perm_both_years_flagged_share"], 4)])
print(json.dumps({c: out[c]["checks"] for c in out}))
print(json.dumps(out["alentejo_box2"]["t40"]["summary"], indent=0))
