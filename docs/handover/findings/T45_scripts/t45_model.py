"""T45 step 2: features, spatial block CV on Alqueva, transfer to box 2, baselines, scores (T45_rule.md).

Usage: python -I t45_model.py <repo> <sentinel-handover dir> <outdir>
Needs <outdir>/alqueva_olive_bands.npz and <outdir>/alentejo_box2_bands.npz from t45_fetch.py.
Writes <outdir>/T45_scores.json, T45_folds.csv, T45_fields.csv, T45_masks.npz, T45_importance.csv.
"""
import csv
import json
import sys
import time
from pathlib import Path

import lightgbm as lgb
import numpy as np
from pyproj import Transformer
from rasterio.features import rasterize
from rasterio.transform import Affine
from scipy import ndimage
from shapely.geometry import box, shape
from shapely.ops import transform as stransform
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import average_precision_score, roc_auc_score

REPO = Path(sys.argv[1]).resolve()
HO = Path(sys.argv[2]).resolve()
OUT = Path(sys.argv[3]).resolve()
sys.path.insert(0, str(REPO / "pipeline" / "src"))
import case_study as cs  # noqa: E402

T0 = time.time()
SEED = 45
YEARS = list(range(2018, 2026))
log = {"timings": {}, "checks": {}}
to_utm = Transformer.from_crs(4326, 32629, always_xy=True).transform


def nd(a, b):
    with np.errstate(invalid="ignore", divide="ignore"):
        return (a - b) / (a + b)


# ---------------------------------------------------------------- features
def features(S, context=False):
    L = {}
    names, cols = [], []

    def add(n, a):
        names.append(n)
        cols.append(a.astype("float32"))

    for lay in ["pub2018", "pub2025", "may2025"] + [f"ann{y}" for y in YEARS]:
        b = {k: S[f"{lay}_{k}"] for k in ("blue", "red", "nir", "swir16")}
        L[lay] = {"ndvi": nd(b["nir"], b["red"]), "ndmi": nd(b["nir"], b["swir16"]),
                  "bsi": nd(b["swir16"] + b["red"], b["nir"] + b["blue"])}
    for y in YEARS:
        for k in ("ndvi", "ndmi", "bsi"):
            add(f"{k}_{y}", L[f"ann{y}"][k])
    g = {y: L[f"ann{y}"]["ndvi"] - L["ann2018"]["ndvi"] for y in YEARS[1:]}
    for y in YEARS[1:]:
        add(f"gain_ndvi_{y}", g[y])
    d_pub = L["pub2025"]["ndvi"] - L["pub2018"]["ndvi"]
    amp = L["pub2025"]["ndvi"] - L["may2025"]["ndvi"]
    add("pub_ndvi_2018", L["pub2018"]["ndvi"])
    add("pub_ndvi_2025", L["pub2025"]["ndvi"])
    add("d_pub", d_pub)
    add("d_pub_ndmi", L["pub2025"]["ndmi"] - L["pub2018"]["ndmi"])
    add("may2025_ndvi", L["may2025"]["ndvi"])
    add("amp", amp)
    add("abs_amp", np.abs(amp))
    stack = np.stack([L[f"ann{y}"]["ndvi"] for y in YEARS], 0)
    ok = np.isfinite(stack)
    n = ok.sum(0)
    x = np.array(YEARS, "float64")[:, None, None]
    with np.errstate(invalid="ignore", divide="ignore"):
        xm = np.where(ok, x, 0).sum(0) / n
        ym = np.nansum(stack, 0) / n
        sxy = np.where(ok, (x - xm) * (np.nan_to_num(stack) - ym), 0).sum(0)
        sxx = np.where(ok, (x - xm) ** 2, 0).sum(0)
        slope = np.where(n >= 3, sxy / sxx, np.nan)
    allnan = n == 0
    add("ndvi_slope", slope)
    add("ndvi_std", np.where(n >= 3, np.nanstd(np.where(ok, stack, np.nan), 0), np.nan))
    add("ndvi_max", np.where(allnan, np.nan, np.nanmax(np.where(ok, stack, -9), 0)))
    add("min_g2024_g2025", np.minimum(g[2024], g[2025]))
    add("n_years_gain_gt_012", sum(np.nan_to_num(g[y], nan=-9) > 0.12 for y in YEARS[1:]).astype("float32"))
    add("year_of_max_ndvi", np.where(allnan, np.nan, np.argmax(np.where(ok, stack, -9), 0) + 2018.0))
    if context:
        for nme, a in (("ndvi_2025", L["pub2025"]["ndvi"]), ("d_pub", d_pub), ("bsi_2025", L["pub2025"]["bsi"])):
            okk = np.isfinite(a)
            z = np.where(okk, a, 0.0).astype("float64")
            c = ndimage.uniform_filter(okk.astype("float64"), 5)
            m1 = ndimage.uniform_filter(z, 5)
            m2 = ndimage.uniform_filter(z * z, 5)
            with np.errstate(invalid="ignore", divide="ignore"):
                mu = m1 / c
                sd = np.sqrt(np.clip(m2 / c - mu * mu, 0, None))
            mu[c < 0.5] = np.nan
            sd[c < 0.5] = np.nan
            add(f"ctx5_mean_{nme}", mu)
            add(f"ctx5_std_{nme}", sd)
    return names, np.stack(cols, -1), d_pub


# ---------------------------------------------------------------- cases
def load_case(cid):
    S = np.load(OUT / f"{cid}_bands.npz")
    fj = json.loads((OUT / f"{cid}_fetch.json").read_text())
    gr = fj["grid"]
    H, W = gr["height"], gr["width"]
    tr = Affine(*gr["transform"][:6])
    joint = S["pub2018_valid"] & S["pub2025_valid"]
    water = S["water_pub2018"] | S["water_pub2025"]
    if cid == "alqueva_olive":
        m = np.load(HO / "T34_data/T34_masks.npz")
        D = np.load(HO / "T36_data/T36_masks.npz")["D"]
        pub_inc = m["inc"]
        osm_file = HO / "T34_data/osm_land_use.geojson"
        log["checks"]["alqueva_joint_vs_ndvi_mask_px_differing"] = int((joint ^ np.load(HO / "ndvi_mask.npz")["joint"]).sum())
    else:
        m = np.load(HO / "T38_data/T38_box2_t015_masks.npz")
        D = np.load(HO / "T39_data/T39_alentejo_box2_masks.npz")["D"]
        pub_inc = m["inc"]
        osm_file = HO / "T38_data/osm_land_use_box2.geojson"
    c = dict(cid=cid, S=S, H=H, W=W, tr=tr, joint=joint, water=water, D=D, pub_inc=pub_inc,
             c18perm=m["c18perm"], c25perm=m["c25perm"], osm_perm=m["osm_perm"], osm_farm=m["osm_farm"],
             grid_box=box(*gr["bounds"]), osm_file=osm_file, fetch=fj)
    names, X, d_pub = features(S)
    names2, X2, _ = features(S, context=True)
    c.update(names=names, X=X.reshape(-1, len(names)), names2=names2, X2=X2.reshape(-1, len(names2)), d_pub=d_pub)
    return c


def finish(c, flag):
    return cs.keep_patches_ge(flag & c["joint"] & ~c["water"], 100)


def prf(pred, tgt, dom):
    tp = int((pred & tgt & dom).sum())
    fp = int((pred & ~tgt & dom).sum())
    fn = int((~pred & tgt & dom).sum())
    tn = int((~pred & ~tgt & dom).sum())
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    spec = tn / (tn + fp) if tn + fp else 0.0
    n = tp + fp + fn + tn
    return {"P": p, "R": r, "F1": 2 * p * r / (p + r) if p + r else 0.0, "accuracy": (tp + tn) / n,
            "balanced_accuracy": (r + spec) / 2, "majority_class_accuracy": max(tp + fn, tn + fp) / n,
            "tp": tp, "fp": fp, "fn": fn, "tn": tn}


def lgbm():
    return lgb.LGBMClassifier(n_estimators=400, learning_rate=0.05, num_leaves=31, min_child_samples=100,
                              colsample_bytree=0.8, subsample=0.8, subsample_freq=1, reg_lambda=1.0,
                              random_state=SEED, n_jobs=4, verbose=-1)


def rf():
    return RandomForestClassifier(n_estimators=300, min_samples_leaf=20, max_features="sqrt",
                                  random_state=SEED, n_jobs=4)


MODELS = {"M1_lgbm_F1": (lgbm, "X"), "M2_rf_F1": (rf, "X"), "M1_lgbm_F2ctx": (lgbm, "X2")}


def sample(mask_flat, rng, nmax=200_000):
    idx = np.flatnonzero(mask_flat)
    if len(idx) > nmax:
        idx = np.sort(rng.choice(idx, nmax, replace=False))
    return idx


def fit_predict(make, Xtr, ytr, Xall):
    m = make().fit(Xtr, ytr)
    p = np.zeros(len(Xall), "float32")
    for s in range(0, len(Xall), 250_000):
        p[s:s + 250_000] = m.predict_proba(Xall[s:s + 250_000])[:, 1]
    return m, p


# ---------------------------------------------------------------- fields
def osm_fields(c):
    out = []
    for f in json.loads(Path(c["osm_file"]).read_text())["features"]:
        p = f["properties"]
        if p["class"] not in ("orchard", "vineyard"):
            continue
        geom = stransform(to_utm, shape(f["geometry"])).buffer(0).intersection(c["grid_box"])
        if geom.is_empty:
            continue
        mk = rasterize([(geom, 1)], out_shape=(c["H"], c["W"]), transform=c["tr"], fill=0, dtype="uint8").astype(bool)
        if mk.sum() < 100:
            continue
        rec = p["osm_record"][0] if p["osm_record"] else ""
        ver = int(rec.split("@")[1]) if "@" in rec else None
        out.append(dict(id=rec.split("@")[0], cls=p["class"], ver=ver, edit=p["osm_update_time"][0][:10],
                        mask=mk, n=int(mk.sum()), frac_c18=float(c["c18perm"][mk].mean())))
    for x in out:
        x["new"] = x["frac_c18"] < 0.5
        x["pre2018_v1"] = x["ver"] == 1 and x["edit"] < "2018-08-18"
    return out


def field_scores(c, f, fields):
    new = [x for x in fields if x["new"]]
    fr = [float(f[x["mask"]].mean()) for x in new]
    v1 = [x for x in fields if x["pre2018_v1"]]
    vin = [x for x in fields if x["cls"] == "vineyard"]
    valid = c["joint"]
    both = valid & c["c18perm"] & c["c25perm"]

    def share(xs):
        n = sum(int((x["mask"] & valid).sum()) for x in xs)
        return float(sum(int((f & x["mask"] & valid).sum()) for x in xs) / n) if n else None

    return {"new_fields": len(new), "detected_ge50": sum(v >= 0.5 for v in fr),
            "partly_10_50": sum(0.1 <= v < 0.5 for v in fr), "missed_lt10": sum(v < 0.1 for v in fr),
            "farmland_false_flag_share_D": float(f[c["D"] & c["osm_farm"]].mean()),
            "pre2018_v1_fields": len(v1), "pre2018_v1_flagged_share": share(v1),
            "pre2018_v1_fields_ge50": sum(float(f[x["mask"]].mean()) >= 0.5 for x in v1),
            "cos_perm_both_years_flagged_share": float(f[both].mean()) if both.any() else None,
            "vineyard_fields": len(vin), "vineyard_flagged_share": share(vin)}


# ---------------------------------------------------------------- bootstrap / test
def blocks1k(c):
    rr, cc = np.indices((c["H"], c["W"]))
    return (rr // 100) * 1000 + (cc // 100)


def bootstrap(c, flags, ref_names, seed=SEED, reps=1000):
    dom = c["D"]
    b = blocks1k(c)[dom]
    ub, bix = np.unique(b, return_inverse=True)
    nb = len(ub)
    rng = np.random.default_rng(seed)
    draws = rng.integers(0, nb, (reps, nb))
    out = {}
    for tname in ("cos", "osm"):
        tg = c["c25perm" if tname == "cos" else "osm_perm"][dom]
        stats = {}
        for k, f in flags.items():
            pr = f[dom]
            cnt = np.stack([np.bincount(bix, pr & tg, nb), np.bincount(bix, pr & ~tg, nb),
                            np.bincount(bix, ~pr & tg, nb), np.bincount(bix, ~pr & ~tg, nb)], 1)
            s = cnt[draws].sum(1)
            f1 = 2 * s[:, 0] / np.maximum(2 * s[:, 0] + s[:, 1] + s[:, 2], 1)
            acc = (s[:, 0] + s[:, 3]) / s.sum(1)
            stats[k] = (f1, acc, cnt)
        out[tname] = {}
        for k in flags:
            f1, acc, _ = stats[k]
            e = {"F1_ci95": np.percentile(f1, [2.5, 97.5]).tolist(), "acc_ci95": np.percentile(acc, [2.5, 97.5]).tolist()}
            for r in ref_names:
                if r != k:
                    e[f"dF1_vs_{r}_ci95"] = np.percentile(f1 - stats[r][0], [2.5, 97.5]).tolist()
            out[tname][k] = e
        out[tname]["_blocks"] = nb
        out[tname]["_stats"] = stats
    return out


def signflip(c, fa, fb, tgt, seed=SEED, reps=10_000):
    dom = c["D"]
    b = blocks1k(c)[dom]
    _, bix = np.unique(b, return_inverse=True)
    t = c[tgt][dom]
    da = np.bincount(bix, fa[dom] == t) - np.bincount(bix, fb[dom] == t)
    obs = da.sum()
    rng = np.random.default_rng(seed)
    sg = rng.choice([-1, 1], (reps, len(da)))
    null = (sg * da).sum(1)
    return {"statistic_correct_px_diff": int(obs), "blocks": int(len(da)), "reps": reps,
            "blocks_model_better": int((da > 0).sum()), "blocks_model_worse": int((da < 0).sum()),
            "p_one_sided": float((1 + (null >= obs).sum()) / (reps + 1))}


# ================================================================ run
A = load_case("alqueva_olive")
Bx = load_case("alentejo_box2")
log["timings"]["features_s"] = round(time.time() - T0, 1)
log["n_features"] = {"F1": len(A["names"]), "F2": len(A["names2"])}

# baselines and checks
base = {}
for c in (A, Bx):
    base[c["cid"]] = {"B030": finish(c, np.nan_to_num(c["d_pub"], nan=-9) > 0.30),
                      "B012": finish(c, np.nan_to_num(c["d_pub"], nan=-9) > 0.12)}
base["alentejo_box2"]["B015"] = finish(Bx, np.nan_to_num(Bx["d_pub"], nan=-9) > 0.15)
log["checks"]["alqueva_B030_vs_published_inc_px_differing"] = int((base["alqueva_olive"]["B030"] ^ A["pub_inc"]).sum())
log["checks"]["box2_B015_vs_T38_inc_px_differing"] = int((base["alentejo_box2"]["B015"] ^ Bx["pub_inc"]).sum())
for c in (A, Bx):
    log["checks"][f"{c['cid']}_D_px"] = int(c["D"].sum())
    log["checks"][f"{c['cid']}_cos_target_share_D"] = float(c["c25perm"][c["D"]].mean())
    log["checks"][f"{c['cid']}_osm_target_share_D"] = float(c["osm_perm"][c["D"]].mean())
print(json.dumps(log["checks"], indent=1), flush=True)

# ---- spatial CV on Alqueva
H, W = A["H"], A["W"]
rr, cc = np.indices((H, W))
blk = (rr // 200) * 100 + (cc // 200)
ublk = np.unique(blk)
rng = np.random.default_rng(SEED)
perm = rng.permutation(ublk)
fold_of_blk = {int(b): i % 5 for i, b in enumerate(perm)}
fold = np.vectorize(fold_of_blk.get)(blk)
yA = A["c25perm"].ravel()
oof = {k: np.zeros(H * W, "float32") for k in MODELS}
fold_rows = []
for k in range(5):
    test = fold == k
    near = ndimage.binary_dilation(test, structure=np.ones((61, 61), bool))  # 30 px Chebyshev buffer
    train = A["D"] & ~near
    idx = sample(train.ravel(), np.random.default_rng(SEED + k))
    for mname, (make, xkey) in MODELS.items():
        _, p = fit_predict(make, A[xkey][idx], yA[idx], A[xkey])
        oof[mname][test.ravel()] = p[test.ravel()]
    fold_rows.append({"fold": k, "test_blocks": int(sum(v == k for v in fold_of_blk.values())),
                      "test_px_D": int((test & A["D"]).sum()), "train_px_D_after_buffer": int(train.sum()),
                      "train_sample": int(len(idx))})
    print("fold", k, round(time.time() - T0, 1), flush=True)
log["timings"]["cv_s"] = round(time.time() - T0, 1)
log["fold_assignment"] = {str(b): f for b, f in fold_of_blk.items()}

flagsA = dict(base["alqueva_olive"])
for mname in MODELS:
    flagsA[mname] = finish(A, oof[mname].reshape(H, W) > 0.5)

# per-fold F1
for row in fold_rows:
    dom = A["D"] & (fold == row["fold"])
    for kname, f in flagsA.items():
        row[f"{kname}_cos_F1"] = round(prf(f, A["c25perm"], dom)["F1"], 4)
        row[f"{kname}_osm_F1"] = round(prf(f, A["osm_perm"], dom)["F1"], 4)

# ---- transfer: train on all Alqueva, test box 2 (and reverse)
probB, probA_rev, imp = {}, {}, None
idxA = sample(A["D"].ravel(), np.random.default_rng(SEED))
idxB = sample(Bx["D"].ravel(), np.random.default_rng(SEED))
yB = Bx["c25perm"].ravel()
for mname, (make, xkey) in MODELS.items():
    mdl, probB[mname] = fit_predict(make, A[xkey][idxA], yA[idxA], Bx[xkey])
    if mname == "M1_lgbm_F1":
        g = mdl.booster_.feature_importance("gain")
        imp = sorted(zip(A["names"], (g / g.sum()).tolist()), key=lambda t: -t[1])
    _, probA_rev[mname] = fit_predict(make, Bx[xkey][idxB], yB[idxB], A[xkey])
log["timings"]["transfer_s"] = round(time.time() - T0, 1)
flagsB = dict(base["alentejo_box2"])
flagsArev = dict(base["alqueva_olive"])
for mname in MODELS:
    flagsB[mname] = finish(Bx, probB[mname].reshape(Bx["H"], Bx["W"]) > 0.5)
    flagsArev[mname] = finish(A, probA_rev[mname].reshape(H, W) > 0.5)


# ---- scoring
def score_all(c, flags, probs, refs):
    dom = c["D"]
    res = {}
    fields = osm_fields(c)
    for kname, f in flags.items():
        e = {"cos": prf(f, c["c25perm"], dom), "osm": prf(f, c["osm_perm"], dom),
             "flagged_ha_box": round(float(f.sum()) * 0.01, 2), "fields_controls": field_scores(c, f, fields)}
        if kname in probs:
            pv = probs[kname][dom.ravel()]
            okp = np.isfinite(pv)
            for tname in ("cos", "osm"):
                tg = c["c25perm" if tname == "cos" else "osm_perm"].ravel()[dom.ravel()]
                e[tname]["AUC_raw_prob"] = float(roc_auc_score(tg[okp], pv[okp]))
                e[tname]["AP_raw_prob"] = float(average_precision_score(tg[okp], pv[okp]))
        res[kname] = e
    bs = bootstrap(c, flags, refs)
    for tname in ("cos", "osm"):
        for kname in flags:
            res[kname][tname].update(bs[tname][kname])
    res["_bootstrap_blocks_1km"] = bs["cos"]["_blocks"]
    res["_signflip_M1_vs_B012"] = {t: signflip(c, flags["M1_lgbm_F1"], flags["B012"], tg)
                                   for t, tg in (("cos", "c25perm"), ("osm", "osm_perm"))}
    res["_signflip_M1_vs_B030"] = {t: signflip(c, flags["M1_lgbm_F1"], flags["B030"], tg)
                                   for t, tg in (("cos", "c25perm"), ("osm", "osm_perm"))}
    return res, fields


resA, fieldsA = score_all(A, flagsA, oof, ["B030", "B012"])
resB, fieldsB = score_all(Bx, flagsB, probB, ["B030", "B012", "B015"])
resArev, _ = score_all(A, flagsArev, probA_rev, ["B030", "B012"])
log["timings"]["total_s"] = round(time.time() - T0, 1)

dec = {}
for t in ("cos", "osm"):
    dec[f"i_cv_dF1_vs_B012_above0_{t}"] = resA["M1_lgbm_F1"][t]["dF1_vs_B012_ci95"][0] > 0
    dec[f"ii_box2_dF1_vs_B012_above0_{t}"] = resB["M1_lgbm_F1"][t]["dF1_vs_B012_ci95"][0] > 0
for nm, r in (("alqueva_cv", resA), ("box2", resB)):
    dec[f"iii_farmland_not_double_{nm}"] = (r["M1_lgbm_F1"]["fields_controls"]["farmland_false_flag_share_D"]
                                            <= 2 * r["B012"]["fields_controls"]["farmland_false_flag_share_D"])
dec["M1_beats_thresholds"] = all(dec.values())
dec["reaches_0.92"] = {nm: {t: {"F1": r["M1_lgbm_F1"][t]["F1"] >= 0.92, "accuracy": r["M1_lgbm_F1"][t]["accuracy"] >= 0.92}
                            for t in ("cos", "osm")} for nm, r in (("alqueva_cv", resA), ("box2", resB))}


def jsonable(o):
    if isinstance(o, dict):
        return {str(k): jsonable(v) for k, v in o.items() if not str(k).startswith("_stats")}
    if isinstance(o, (list, tuple)):
        return [jsonable(v) for v in o]
    if isinstance(o, (np.floating, np.integer, np.bool_)):
        return o.item()
    return o


(OUT / "T45_scores.json").write_text(json.dumps(jsonable({
    "alqueva_spatial_cv": resA, "box2_transfer_train_alqueva": resB, "alqueva_reverse_train_box2": resArev,
    "decision": dec, "folds": fold_rows, "importance_M1_trained_all_alqueva_gain_share": imp[:20],
    "features_F1": A["names"], "features_F2": A["names2"], "log": log}), indent=1))
with open(OUT / "T45_folds.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(fold_rows[0]))
    w.writeheader()
    w.writerows(fold_rows)
with open(OUT / "T45_importance.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["feature", "gain_share"])
    w.writerows(imp)
with open(OUT / "T45_fields.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    keys = list(MODELS) + ["B030", "B012"]
    w.writerow(["box", "osm_id", "class", "osm_version", "osm_last_edit", "pixels", "frac_cos2018_perm", "new",
                "pre2018_v1"] + [f"flagged_share_{k}" for k in keys])
    for nm, fl, fs in (("alqueva_cv", flagsA, fieldsA), ("box2", flagsB, fieldsB)):
        for x in fs:
            w.writerow([nm, x["id"], x["cls"], x["ver"], x["edit"], x["n"], round(x["frac_c18"], 4), x["new"],
                        x["pre2018_v1"]] + [round(float(fl[k][x["mask"]].mean()), 4) for k in keys])
np.savez_compressed(OUT / "T45_masks.npz",
                    alq_fold=fold.astype("int8"),
                    **{f"alq_{k}": v for k, v in flagsA.items()},
                    **{f"box2_{k}": v for k, v in flagsB.items()},
                    alq_prob_M1_oof=np.round(oof["M1_lgbm_F1"].reshape(H, W) * 1000).astype("uint16"),
                    box2_prob_M1=np.round(probB["M1_lgbm_F1"].reshape(Bx["H"], Bx["W"]) * 1000).astype("uint16"))
print(json.dumps(jsonable({"decision": dec, "timings": log["timings"]}), indent=1))
