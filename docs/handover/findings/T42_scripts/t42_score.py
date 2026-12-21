"""T42 step 2: field-level radar separation (Part 1) and pixel rules (Part 2) of T42_rule.md.

Usage: python -I t42_score.py <repo> <sentinel-handover dir> <outdir>
Needs <outdir>/T36_stack.npz (T36_scripts/t36_fetch.py) and <outdir>/T42_s1_stack.npz (t42_fetch_s1.py).
"""
import csv
import json
import sys
import time
from pathlib import Path

import numpy as np
from pyproj import Transformer
from rasterio.features import rasterize
from rasterio.transform import Affine
from shapely.geometry import box, shape
from shapely.ops import transform as stransform
from sklearn.linear_model import LogisticRegression

REPO = Path(sys.argv[1]).resolve()
HO = Path(sys.argv[2]).resolve()
OUT = Path(sys.argv[3]).resolve()
sys.path.insert(0, str(REPO / "pipeline" / "src"))
import case_study as cs  # noqa: E402

T0 = time.time()
CASE = REPO / "docs/case-study/data/alqueva_olive"
res = json.loads((CASE / "results.json").read_text())
g = res["aoi"]["grid"]
TR = Affine(*g["transform"])
W, H = g["width"], g["height"]
to_utm = Transformer.from_crs(4326, 32629, always_xy=True).transform
GRID_BOX = box(*g["bounds"])
S = np.load(OUT / "T36_stack.npz")
R = np.load(OUT / "T42_s1_stack.npz")
pubmask = np.load(HO / "ndvi_mask.npz")
t36m = np.load(HO / "T36_data/T36_masks.npz")
log = {"timings": {}}


def utm(geom):
    return stransform(to_utm, shape(geom)).buffer(0)


def ras(geoms):
    geoms = [x for x in geoms if not x.is_empty]
    if not geoms:
        return np.zeros((H, W), bool)
    return rasterize([(x, 1) for x in geoms], out_shape=(H, W), transform=TR, fill=0,
                     dtype="uint8").astype(bool)


# ---------------- labels (as T36) ----------------
cos18 = json.loads((CASE / "reference_cos2018v4.geojson").read_text())["features"]
cos25 = json.loads((CASE / "reference_cos2025v1.geojson").read_text())["features"]
K18, K25 = "cos18v4_n4_c", "cos25v1_n4_c"
c18perm = ras([utm(f["geometry"]) for f in cos18 if f["properties"][K18].startswith("2.2")])
c25perm = ras([utm(f["geometry"]) for f in cos25 if f["properties"][K25].startswith("2.2")])
c18water = ras([utm(f["geometry"]) for f in cos18 if f["properties"][K18].startswith("9")])
c18ann = ras([utm(f["geometry"]) for f in cos18 if f["properties"][K18].startswith("2.1")])
c25ann = ras([utm(f["geometry"]) for f in cos25 if f["properties"][K25].startswith("2.1")])
osm = json.loads((HO / "T34_data/osm_land_use.geojson").read_text())["features"]
fields = []
for f in osm:
    p = f["properties"]
    if p["class"] not in ("orchard", "vineyard", "farmland"):
        continue
    geom = utm(f["geometry"]).intersection(GRID_BOX)
    if geom.is_empty or geom.area < 1:
        continue
    rec = p["osm_record"][0] if p["osm_record"] else ""
    fields.append(dict(id=rec.split("@")[0], ver=int(rec.split("@")[1]) if "@" in rec else None,
                       edit=p["osm_update_time"][0][:10], cls=p["class"], geom=geom))
osm_perm = ras([x["geom"] for x in fields if x["cls"] in ("orchard", "vineyard")])
osm_farm = ras([x["geom"] for x in fields if x["cls"] == "farmland"]) & ~osm_perm
t34m = np.load(HO / "T34_data/T34_masks.npz")
log["label_check_vs_T34_masks_pixels_differing"] = {
    k: int((v ^ t34m[k]).sum()) for k, v in
    (("c18perm", c18perm), ("c25perm", c25perm), ("osm_perm", osm_perm), ("osm_farm", osm_farm))}

# ---------------- domain and split (as T36) ----------------
joint = pubmask["joint"]
water = S["water_pub2018"] | S["water_pub2025"]
D = joint & ~c18perm & ~c18water
rr, cc = np.indices((H, W))
A = ((rr // 200 + cc // 200) % 2) == 0
B = ~A
blk1k = (rr // 100) * 100 + (cc // 100)
log["domain_check_vs_T36_masks_pixels_differing"] = {"D": int((D ^ t36m["D"]).sum()), "A": int((A ^ t36m["A"]).sum())}

# ---------------- features ----------------
d_pub = S["pub2025"] - S["pub2018"]


def db(a):
    with np.errstate(all="ignore"):
        return (10 * np.log10(a)).astype("float32")


dVH = db(R["med2025_VH"]) - db(R["med2018_VH"])
dVV = db(R["med2025_VV"]) - db(R["med2018_VV"])
dXR = dVH - dVV
t04 = {"dVH": db(R["t04_2025_VH"]) - db(R["t04_2018_VH"]), "dVV": db(R["t04_2025_VV"]) - db(R["t04_2018_VV"])}
t04["dXR"] = t04["dVH"] - t04["dVV"]
okR = np.isfinite(dVH) & np.isfinite(dVV)
log["radar_valid"] = {"share_grid": float(okR.mean()), "share_D": float(okR[D].mean()),
                      "median_dVH_D": float(np.nanmedian(dVH[D])), "median_dVV_D": float(np.nanmedian(dVV[D])),
                      "median_dVH_D_t04": float(np.nanmedian(t04["dVH"][D]))}


def gt(a, t):
    return np.isfinite(a) & (a > t)


def finish(flag):
    return cs.keep_patches_ge(flag & joint & ~water, 100)


def prf(pred, tgt, dom):
    tp = int((pred & tgt & dom).sum())
    fp = int((pred & ~tgt & dom).sum())
    fn = int((~pred & tgt & dom).sum())
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    return {"P": p, "R": r, "F1": 2 * p * r / (p + r) if p + r else 0.0, "tp": tp, "fp": fp, "fn": fn}


# ---------------- fields ----------------
c_fields = {}
with open(HO / "T34_data/T34_ortho_check.csv") as fh:
    for r in csv.DictReader(fh):
        if r["stratum"].startswith("C_"):
            c_fields[r["id"]] = r["label_2023"]
pf = []
for x in fields:
    m = ras([x["geom"]])
    n = int(m.sum())
    if n < 100:
        continue
    x.update(mask=m, n=n, frac_c18=float(c18perm[m].mean()), frac_B=float(B[m].mean()),
             frac_stable_ann=float((c18ann & c25ann)[m].mean()), frac_R0=float(pubmask["inc"][m].mean()))
    x["new"] = x["cls"] in ("orchard", "vineyard") and x["frac_c18"] < 0.5
    x["pre2018_v1"] = x["cls"] in ("orchard", "vineyard") and x["ver"] == 1 and x["edit"] < "2018-08-18"
    if x["cls"] == "orchard" and x["frac_c18"] < 0.5:
        x["p1"] = "NEW_ORCH"
    elif x["cls"] == "farmland" and x["frac_stable_ann"] >= 0.5:
        x["p1"] = "ANNUAL"
    elif x["cls"] == "vineyard":
        x["p1"] = "VINEYARD"
    elif x["pre2018_v1"] and x["cls"] == "orchard":
        x["p1"] = "OLD_ORCH"
    else:
        x["p1"] = None
    x["young_missed"] = x["p1"] == "NEW_ORCH" and x["frac_R0"] < 0.5
    pf.append(x)

# ---------------- Part 1: field-level AUC ----------------
FEATS = {"dVH": dVH, "dVV": dVV, "dXR": dXR, "d_pub": d_pub,
         "t04_dVH": t04["dVH"], "t04_dVV": t04["dVV"], "t04_dXR": t04["dXR"]}


def field_val(x, a):
    v = a[x["mask"]]
    ok = np.isfinite(v)
    return float(v[ok].mean()) if ok.mean() >= 0.5 else None


def auc(pos, neg):
    pos, neg = np.asarray(pos), np.asarray(neg)
    allv = np.concatenate([pos, neg])
    order = np.argsort(allv, kind="mergesort")
    sv = allv[order]
    i = 0
    rk = np.empty(len(allv))
    while i < len(sv):
        j = i
        while j + 1 < len(sv) and sv[j + 1] == sv[i]:
            j += 1
        rk[order[i:j + 1]] = (i + j) / 2 + 1
        i = j + 1
    ranks = rk
    return float((ranks[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


def classes(half):
    sel = [x for x in pf if (half is None or (x["frac_B"] >= 0.5 if half == "B" else x["frac_B"] < 0.5))]
    out = {"NEW_ORCH": [x for x in sel if x["p1"] == "NEW_ORCH"],
           "YOUNG_MISSED": [x for x in sel if x["young_missed"]],
           "ANNUAL": [x for x in sel if x["p1"] == "ANNUAL"],
           "VINEYARD": [x for x in sel if x["p1"] == "VINEYARD"],
           "OLD_ORCH": [x for x in sel if x["p1"] == "OLD_ORCH"]}
    return out


PAIRS = [("NEW_ORCH", "ANNUAL"), ("NEW_ORCH", "VINEYARD"), ("YOUNG_MISSED", "ANNUAL"), ("YOUNG_MISSED", "VINEYARD"),
         ("OLD_ORCH", "ANNUAL")]
rng = np.random.default_rng(42)


def part1(half):
    cl = classes(half)
    out = {"n_fields": {k: len(v) for k, v in cl.items()}, "class_medians": {}, "auc": {}}
    vals = {f: {k: [v for v in (field_val(x, a) for x in xs) if v is not None] for k, xs in cl.items()}
            for f, a in FEATS.items()}
    for f in FEATS:
        out["class_medians"][f] = {k: (float(np.median(v)) if v else None) for k, v in vals[f].items()}
        out["auc"][f] = {}
        for p, n in PAIRS:
            P_, N_ = vals[f][p], vals[f][n]
            if len(P_) < 2 or len(N_) < 2:
                continue
            a0 = auc(P_, N_)
            bs = [auc(rng.choice(P_, len(P_)), rng.choice(N_, len(N_))) for _ in range(2000)]
            lo, hi = np.percentile(bs, [2.5, 97.5])
            verdict = ("separates" if a0 >= 0.70 and lo > 0.5 else "weak" if lo > 0.5 else "no separation")
            out["auc"][f][f"{p}_vs_{n}"] = {"auc": a0, "ci95": [float(lo), float(hi)], "n_pos": len(P_),
                                             "n_neg": len(N_), "verdict": verdict}
    return out, vals


p1B, valsB = part1("B")
p1all, valsAll = part1(None)
log["timings"]["part1_s"] = round(time.time() - T0, 1)

# per-field table
field_rows = []
for x in pf:
    if x["p1"] is None:
        continue
    row = {"osm_id": x["id"], "class": x["p1"], "young_missed": x["young_missed"], "pixels": x["n"],
           "frac_in_B": round(x["frac_B"], 3), "frac_cos2018_perm": round(x["frac_c18"], 3),
           "frac_stable_annual": round(x["frac_stable_ann"], 3), "frac_R0_flagged": round(x["frac_R0"], 3)}
    for f, a in FEATS.items():
        v = field_val(x, a)
        row[f] = None if v is None else round(v, 4)
    field_rows.append(row)

# ---------------- Part 2: pixel rules ----------------
TGRID = [round(x, 2) for x in np.arange(0.02, 0.401, 0.01)]
S1GRID = [round(x, 2) for x in np.arange(-1.0, 8.001, 0.25)]
S2GRID = [round(x, 2) for x in np.arange(-3.0, 6.001, 0.25)]
F1G = [(round(a, 2), round(b, 2)) for a in np.arange(0.04, 0.301, 0.02) for b in np.arange(-2.0, 4.001, 0.5)]
F2G = [(round(a, 2), round(b, 2)) for a in np.arange(0.10, 0.401, 0.02) for b in np.arange(1.0, 8.001, 0.5)]
PGRID = [round(x, 2) for x in np.arange(0.05, 0.951, 0.05)]
Fx = np.stack([d_pub, dVH, dVV], -1)
Fok = np.all(np.isfinite(Fx), -1)


def tune(make, params, train):
    best = None
    for prm in params:
        f = finish(make(prm))
        s = prf(f, c25perm, D & train)["F1"]
        key = (s, prm if not isinstance(prm, tuple) else prm[0])
        if best is None or key > best[0]:
            best = (key, prm, f)
    return best[2], best[1], best[0][0]


def fit_logit(train):
    sel = train & D & Fok
    X = Fx[sel]
    mu, sd = X.mean(0), X.std(0)
    mdl = LogisticRegression(max_iter=500).fit((X - mu) / sd, c25perm[sel])
    prob = np.zeros((H, W), "float32")
    prob[Fok] = mdl.predict_proba((Fx[Fok] - mu) / sd)[:, 1]
    return prob, {"features": ["d_pub", "dVH", "dVV"], "mean": mu.tolist(), "sd": sd.tolist(),
                  "coef_standardised": mdl.coef_[0].tolist(), "intercept": float(mdl.intercept_[0]),
                  "n_train_px": int(sel.sum())}


def build_rules(train):
    rules = {}
    rules["R0"] = (finish(gt(d_pub, 0.30)), 0.30, None)
    rules["R2"] = tune(lambda t: gt(d_pub, t), TGRID, train)
    rules["S1"] = tune(lambda t: gt(dVH, t), S1GRID, train)
    rules["S2"] = tune(lambda t: gt(dXR, t), S2GRID, train)
    rules["F1"] = tune(lambda p: gt(d_pub, p[0]) & gt(dVH, p[1]), F1G, train)
    rules["F2"] = tune(lambda p: gt(d_pub, p[0]) | (gt(dVH, p[1]) & gt(d_pub, 0.05)), F2G, train)
    prob, info = fit_logit(train)
    rules["F3"] = tune(lambda p: prob > p, PGRID, train)
    return rules, info


def score(rules, test):
    dom = D & test
    out = {}
    for rid, (f, prm, stune) in rules.items():
        out[rid] = {"param": prm, "tune_F1_cos": stune, "cos": prf(f, c25perm, dom), "osm": prf(f, osm_perm, dom),
                    "flagged_ha_box": round(float(f.sum()) * 0.01, 2),
                    "farmland_false_flag_share": float(f[dom & osm_farm].mean())}
        inB = (lambda x: x["frac_B"] >= 0.5) if test is B else (lambda x: x["frac_B"] < 0.5)
        newT = [x for x in pf if x["new"] and inB(x)]
        fr = [float(f[x["mask"]].mean()) for x in newT]
        v1 = [x for x in pf if x["pre2018_v1"]]
        vin = [x for x in pf if x["cls"] == "vineyard" and inB(x)]
        ym = [x for x in pf if x["young_missed"] and inB(x)]
        cT = [x for x in pf if x["id"] in c_fields and c_fields[x["id"]] == "rows" and inB(x)]
        out[rid]["fields"] = {
            "new_fields": len(newT), "detected_ge50": sum(v >= 0.5 for v in fr),
            "partly_10_50": sum(0.1 <= v < 0.5 for v in fr), "missed_lt10": sum(v < 0.1 for v in fr),
            "pre2018_v1_flagged_share": float(sum(f[x["mask"]].sum() for x in v1) / max(sum(x["n"] for x in v1), 1)),
            "pre2018_v1_fields_detected_ge50": sum(float(f[x["mask"]].mean()) >= 0.5 for x in v1),
            "vineyard_fields": len(vin),
            "vineyard_flagged_share": float(sum(f[x["mask"]].sum() for x in vin) / max(sum(x["n"] for x in vin), 1)),
            "young_missed_fields": len(ym),
            "young_missed_detected_ge50": sum(float(f[x["mask"]].mean()) >= 0.5 for x in ym),
            "T34_C_rows": len(cT), "T34_C_rows_detected_ge50": sum(float(f[x["mask"]].mean()) >= 0.5 for x in cT)}
    return out


def bootstrap(rules, test, out):
    dom = D & test
    bids = np.unique(blk1k[dom])
    lut = np.full(blk1k.max() + 1, -1)
    lut[bids] = np.arange(len(bids))
    bix = lut[blk1k[dom]]
    r = np.random.default_rng(36)
    draws = r.integers(0, len(bids), (1000, len(bids)))

    def f1s(f, tgt):
        pr, tg = f[dom], tgt[dom]
        c = np.stack([np.bincount(bix, pr & tg, len(bids)), np.bincount(bix, pr & ~tg, len(bids)),
                      np.bincount(bix, ~pr & tg, len(bids))], 1)
        s = c[draws].sum(1)
        return 2 * s[:, 0] / np.maximum(2 * s[:, 0] + s[:, 1] + s[:, 2], 1)

    for tname, tgt in (("cos", c25perm), ("osm", osm_perm)):
        base = f1s(rules["R2"][0], tgt)
        for rid in rules:
            v = f1s(rules[rid][0], tgt)
            out[rid][tname]["F1_ci95"] = np.percentile(v, [2.5, 97.5]).tolist()
            out[rid][tname]["dF1_vs_R2_ci95"] = np.percentile(v - base, [2.5, 97.5]).tolist()
    return int(len(bids))


rules_A, logit_A = build_rules(A)
main = score(rules_A, B)
nbB = bootstrap(rules_A, B, main)
log["timings"]["tune_A_s"] = round(time.time() - T0, 1)
rules_B, logit_B = build_rules(B)
swap = score(rules_B, A)
nbA = bootstrap(rules_B, A, swap)
log["bootstrap"] = {"blocks_B": nbB, "blocks_A_swap": nbA, "replicates": 1000, "seed": 36}
log["logit_trained_on_A"] = logit_A
log["logit_trained_on_B"] = logit_B
log["R2_check_t_on_A"] = rules_A["R2"][1]
log["R2_mask_xor_vs_T36_px"] = int((rules_A["R2"][0] ^ t36m["R2"]).sum())
log["timings"]["total_s"] = round(time.time() - T0, 1)

# pixel-level class distributions in D (whole box), for context
pix = {}
cls_pix = {"new_orch_pixels": D & c25perm & osm_perm, "stable_annual_pixels": D & c18ann & c25ann & ~osm_perm}
for name, msk in cls_pix.items():
    pix[name] = {f: {"n": int((msk & np.isfinite(a)).sum()),
                     "q25_50_75": np.nanpercentile(a[msk], [25, 50, 75]).tolist()} for f, a in
                 (("dVH", dVH), ("dVV", dVV), ("dXR", dXR), ("d_pub", d_pub))}


def jsonable(o):
    if isinstance(o, dict):
        return {str(k): jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [jsonable(v) for v in o]
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    if isinstance(o, np.bool_):
        return bool(o)
    return o


(OUT / "T42_scores.json").write_text(json.dumps(jsonable(
    {"part1_fields_B": p1B, "part1_fields_whole_box": p1all, "part2_tune_A_score_B": main,
     "part2_swap_tune_B_score_A": swap, "pixel_class_quartiles_D": pix, "log": log}), indent=1))
with open(OUT / "T42_fields.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(field_rows[0]))
    w.writeheader()
    w.writerows(field_rows)
np.savez_compressed(OUT / "T42_masks.npz", **{rid: v[0] for rid, v in rules_A.items()})
np.savez_compressed(OUT / "T42_radar_features.npz", dVH=dVH.astype("float16"), dVV=dVV.astype("float16"),
                    n2018=R["n2018_VH"], n2025=R["n2025_VH"])
print(json.dumps(jsonable(log), indent=1)[:2500])
