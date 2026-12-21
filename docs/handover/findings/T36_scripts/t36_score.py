"""T36 step 2: build the features, tune every rule of T36_rule.md on half A, score on half B.

Usage: python -I t36_score.py <repo> <sentinel-handover dir> <outdir>
Needs <outdir>/T36_stack.npz from t36_fetch.py.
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
from scipy import ndimage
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
pubmask = np.load(HO / "ndvi_mask.npz")
log = {"timings": {}}


def utm(geom):
    return stransform(to_utm, shape(geom)).buffer(0)


def ras(geoms):
    geoms = [x for x in geoms if not x.is_empty]
    if not geoms:
        return np.zeros((H, W), bool)
    return rasterize([(x, 1) for x in geoms], out_shape=(H, W), transform=TR, fill=0,
                     dtype="uint8").astype(bool)


# ---------------- labels ----------------
cos18 = json.loads((CASE / "reference_cos2018v4.geojson").read_text())["features"]
cos25 = json.loads((CASE / "reference_cos2025v1.geojson").read_text())["features"]
c18perm = ras([utm(f["geometry"]) for f in cos18 if f["properties"]["cos18v4_n4_c"].startswith("2.2")])
c25perm = ras([utm(f["geometry"]) for f in cos25 if f["properties"]["cos25v1_n4_c"].startswith("2.2")])
c18water = ras([utm(f["geometry"]) for f in cos18 if f["properties"]["cos18v4_n4_c"].startswith("9")])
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

# ---------------- domain and split ----------------
joint = pubmask["joint"]
water = S["water_pub2018"] | S["water_pub2025"]
D = joint & ~c18perm & ~c18water
rr, cc = np.indices((H, W))
A = ((rr // 200 + cc // 200) % 2) == 0
B = ~A
blk1k = (rr // 100) * 100 + (cc // 100)  # 1 km block id

# ---------------- features ----------------
d_pub = S["pub2025"] - S["pub2018"]
amp = S["pub2025"] - S["may2025"]
gy = {y: S[f"ann{y}"] - S["ann2018"] for y in range(2019, 2026)}
s_ann2 = np.minimum(gy[2024], gy[2025])
s_ann3 = np.minimum(s_ann2, gy[2023])


def local_std(a, size=3):
    ok = np.isfinite(a)
    x = np.where(ok, a, 0.0).astype("float64")
    n = ndimage.uniform_filter(ok.astype("float64"), size)
    m1 = ndimage.uniform_filter(x, size)
    m2 = ndimage.uniform_filter(x * x, size)
    with np.errstate(invalid="ignore", divide="ignore"):
        mu = m1 / n
        var = m2 / n - mu * mu
    out = np.sqrt(np.clip(var, 0, None))
    out[n < 0.99] = np.nan  # require all 9 neighbours valid
    return out.astype("float32")


tex25 = local_std(S["pub2025"])
tex18 = local_std(S["pub2018"])


def coherence(a, sigma=1.5):
    x = np.nan_to_num(a.astype("float64"))
    gx = ndimage.sobel(x, axis=1)
    gyy = ndimage.sobel(x, axis=0)
    jxx = ndimage.gaussian_filter(gx * gx, sigma)
    jyy = ndimage.gaussian_filter(gyy * gyy, sigma)
    jxy = ndimage.gaussian_filter(gx * gyy, sigma)
    return (np.sqrt((jxx - jyy) ** 2 + 4 * jxy ** 2) / (jxx + jyy + 1e-12)).astype("float32")


coh25 = coherence(S["nir_pub2025"])
log["timings"]["features_s"] = round(time.time() - T0, 1)


def gt(a, t):
    return np.isfinite(a) & (a > t)


def finish(flag):
    """Water exclusion + 1 ha patch filter, as in the published run."""
    return cs.keep_patches_ge(flag & joint & ~water, 100)


# R0 check against the published pixel flags
r0_raw = gt(d_pub, 0.30) & joint & ~water
log["R0_check"] = {"published_inc_px": int(pubmask["inc"].sum()), "R0_raw_px": int(r0_raw.sum()),
                   "xor_px_before_patch_filter": int((r0_raw ^ pubmask["inc"]).sum()),
                   "xor_px_after_patch_filter": int((finish(gt(d_pub, 0.30)) ^ pubmask["inc"]).sum())}


def prf(pred, tgt, dom):
    tp = int((pred & tgt & dom).sum())
    fp = int((pred & ~tgt & dom).sum())
    fn = int((~pred & tgt & dom).sum())
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    return {"P": p, "R": r, "F1": 2 * p * r / (p + r) if p + r else 0.0, "tp": tp, "fp": fp, "fn": fn}


# ---------------- rules ----------------
TGRID = [round(x, 2) for x in np.arange(0.02, 0.401, 0.01)]
GGRID = [round(x, 2) for x in np.arange(0.04, 0.301, 0.02)]
PGRID = [round(x, 2) for x in np.arange(0.05, 0.951, 0.05)]
stable = np.isfinite(amp) & (np.abs(amp) <= 0.15)

# logistic regression features (R7)
feat_names = ["d_pub", "min_g2024_g2025", "abs_amp", "tex25", "tex25_minus_tex18", "coh25"]
F = np.stack([d_pub, s_ann2, np.abs(amp), tex25, tex25 - tex18, coh25], -1)
Fok = np.all(np.isfinite(F), -1)


def fit_logit(train):
    sel = train & D & Fok
    X = F[sel]
    mu, sd = X.mean(0), X.std(0)
    m = LogisticRegression(max_iter=500).fit((X - mu) / sd, c25perm[sel])
    prob = np.zeros((H, W), "float32")
    prob[Fok] = m.predict_proba((F[Fok] - mu) / sd)[:, 1]
    return prob, {"features": feat_names, "mean": mu.tolist(), "sd": sd.tolist(),
                  "coef_standardised": m.coef_[0].tolist(), "intercept": float(m.intercept_[0]),
                  "n_train_px": int(sel.sum()), "train_target_share": float(c25perm[sel].mean())}


def tune(make, params, train):
    best = None
    for prm in params:
        f = finish(make(prm))
        s = prf(f, c25perm, D & train)["F1"]
        key = (s, prm if not isinstance(prm, tuple) else prm[0])
        if best is None or key > best[0]:  # tie -> higher threshold
            best = (key, prm, f)
    return best[2], best[1], best[0][0]


def build_rules(train):
    """Return {rule: (flag mask, parameter, tuning F1)} with parameters tuned on `train`."""
    rules = {}
    rules["R0"] = (finish(gt(d_pub, 0.30)), 0.30, None)
    rules["R1a"] = (finish(gt(d_pub, 0.28)), 0.28, None)
    rules["R1b"] = (finish(gt(d_pub, 0.2776)), 0.2776, None)
    rules["R2"] = tune(lambda t: gt(d_pub, t), TGRID, train)
    rules["R3a"] = (finish(gt(s_ann2, 0.30)), 0.30, None)
    rules["R3b"] = tune(lambda t: gt(s_ann2, t), TGRID, train)
    rules["R3c"] = tune(lambda t: gt(s_ann3, t), TGRID, train)
    rules["R4a"] = (finish(gt(d_pub, 0.30) & stable), 0.30, None)
    rules["R4b"] = tune(lambda t: gt(d_pub, t) & stable, TGRID, train)
    dom_tr = train & D
    for rid, feat in (("R5", tex25), ("R6", coh25)):
        qs = np.nanpercentile(feat[dom_tr], np.arange(0, 100, 10))
        params = [(t, round(float(q), 5)) for t in GGRID for q in qs]
        rules[rid] = tune(lambda p, feat=feat: gt(d_pub, p[0]) & np.isfinite(feat) & (feat >= p[1]),
                          params, train)
    prob, info = fit_logit(train)
    f7, pstar, s7 = tune(lambda p: prob > p, PGRID, train)
    rules["R7"] = (f7, pstar, s7)
    return rules, info, prob


def score(rules, test):
    dom = D & test
    out = {}
    for rid, (f, prm, stune) in rules.items():
        out[rid] = {"param": prm, "tune_F1_cos": stune,
                    "cos": prf(f, c25perm, dom), "osm": prf(f, osm_perm, dom),
                    "flagged_ha_box": round(float(f.sum()) * 0.01, 2),
                    "flagged_ha_test_D": round(float((f & dom).sum()) * 0.01, 2),
                    "farmland_false_flag_share": float(f[dom & osm_farm].mean())}
    return out


rules_A, logit_A, prob_A = build_rules(A)
log["timings"]["tune_A_s"] = round(time.time() - T0, 1)
main = score(rules_A, B)
log["logit_trained_on_A"] = logit_A

# ---------------- fields ----------------
fid_rows = []
for x in fields:
    if x["cls"] not in ("orchard", "vineyard"):
        continue
    m = ras([x["geom"]])
    n = int(m.sum())
    if n < 100:
        continue
    x["mask"] = m
    x["n"] = n
    x["frac_c18"] = float(c18perm[m].mean())
    x["frac_B"] = float(B[m].mean())
    x["new"] = x["frac_c18"] < 0.5
    x["pre2018_v1"] = x["ver"] == 1 and x["edit"] < "2018-08-18"
c_fields = {}
with open(HO / "T34_data/T34_ortho_check.csv") as fh:
    for r in csv.DictReader(fh):
        if r["stratum"].startswith("C_"):
            c_fields[r["id"]] = r["label_2023"]
pf = [x for x in fields if "mask" in x]
for rid, (f, prm, _) in rules_A.items():
    newB = [x for x in pf if x["new"] and x["frac_B"] >= 0.5]
    fr = [float(f[x["mask"]].mean()) for x in newB]
    v1 = [x for x in pf if x["pre2018_v1"]]
    vin = [x for x in pf if x["cls"] == "vineyard" and x["frac_B"] >= 0.5]
    cB = [x for x in pf if x["id"] in c_fields and x["frac_B"] >= 0.5]
    main[rid]["fields"] = {
        "new_fields_in_B": len(newB),
        "detected_ge50": sum(v >= 0.5 for v in fr), "partly_10_50": sum(0.1 <= v < 0.5 for v in fr),
        "missed_lt10": sum(v < 0.1 for v in fr),
        "new_area_flagged_share": float(sum(f[x["mask"]].sum() for x in newB) / sum(x["n"] for x in newB)),
        "pre2018_v1_fields": len(v1),
        "pre2018_v1_flagged_share": float(sum(f[x["mask"]].sum() for x in v1) / max(sum(x["n"] for x in v1), 1)),
        "pre2018_v1_fields_detected_ge50": sum(float(f[x["mask"]].mean()) >= 0.5 for x in v1),
        "vineyard_fields_in_B": len(vin),
        "vineyard_flagged_share": float(sum(f[x["mask"]].sum() for x in vin) / max(sum(x["n"] for x in vin), 1)),
        "T34_C_fields_in_B": len(cB),
        "T34_C_rows_in_B": sum(c_fields[x["id"]] == "rows" for x in cB),
        "T34_C_rows_detected_ge50": sum(c_fields[x["id"]] == "rows" and float(f[x["mask"]].mean()) >= 0.5
                                        for x in cB),
        "T34_C_rows_flagged_ge10": sum(c_fields[x["id"]] == "rows" and float(f[x["mask"]].mean()) >= 0.1
                                       for x in cB),
    }

# ---------------- block bootstrap ----------------
def bootstrap(rules, test, out):
    dom = D & test
    bids = np.unique(blk1k[dom])
    lut = np.full(blk1k.max() + 1, -1)
    lut[bids] = np.arange(len(bids))
    bix = lut[blk1k[dom]]
    rng = np.random.default_rng(36)
    draws = rng.integers(0, len(bids), (1000, len(bids)))

    def f1s(f, tgt):
        pr, tg = f[dom], tgt[dom]
        c = np.stack([np.bincount(bix, pr & tg, len(bids)), np.bincount(bix, pr & ~tg, len(bids)),
                      np.bincount(bix, ~pr & tg, len(bids))], 1)
        s = c[draws].sum(1)
        return 2 * s[:, 0] / np.maximum(2 * s[:, 0] + s[:, 1] + s[:, 2], 1)

    for tname, tgt in (("cos", c25perm), ("osm", osm_perm)):
        base = {b: f1s(rules[b][0], tgt) for b in ("R0", "R2")}
        for rid in rules:
            v = f1s(rules[rid][0], tgt)
            out[rid][tname]["F1_ci95"] = np.percentile(v, [2.5, 97.5]).tolist()
            for b in ("R0", "R2"):
                out[rid][tname][f"dF1_vs_{b}_ci95"] = np.percentile(v - base[b], [2.5, 97.5]).tolist()
    return int(len(bids))


nb = bootstrap(rules_A, B, main)
log["bootstrap"] = {"blocks_in_B": nb, "replicates": 1000, "seed": 36, "block_px": 100}

# ---------------- swap sensitivity ----------------
rules_B, logit_B, _ = build_rules(B)
swap = score(rules_B, A)
log["bootstrap"]["blocks_in_A_swap"] = bootstrap(rules_B, A, swap)
log["logit_trained_on_B"] = logit_B
log["timings"]["total_s"] = round(time.time() - T0, 1)
log["domain_px"] = {"D": int(D.sum()), "D_A": int((D & A).sum()), "D_B": int((D & B).sum()),
                    "cos_target_share_D_B": float(c25perm[D & B].mean()),
                    "osm_target_share_D_B": float(osm_perm[D & B].mean())}


def jsonable(o):
    if isinstance(o, dict):
        return {str(k): jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [jsonable(v) for v in o]
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    return o


(OUT / "T36_scores.json").write_text(json.dumps(jsonable({"main_tune_A_score_B": main,
                                                          "swap_tune_B_score_A": swap, "log": log}), indent=1))
np.savez_compressed(OUT / "T36_masks.npz", D=D, A=A, **{rid: v[0] for rid, v in rules_A.items()})
print(json.dumps(jsonable(log), indent=1)[:3000])
