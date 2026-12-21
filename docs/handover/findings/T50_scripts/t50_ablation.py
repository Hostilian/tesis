"""T50 test 4: feature ablation, added Sentinel-1 / texture, other model families, and importance of the frozen M1.

Usage: python -I t50_ablation.py <repo> <outdir>
Writes <outdir>/T50_ablation.csv, T50_importance.json
"""
import csv
import json
import sys
import time
from pathlib import Path

import lightgbm as lgb
import numpy as np
from scipy import ndimage
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier, export_text

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import HO, group_cols, load_t45  # noqa: E402

REPO, OUT = Path(sys.argv[1]), Path(sys.argv[2])
T = load_t45(REPO, OUT)
T0 = time.time()
SEED = 50
A, B = T["load_case"]("alqueva_olive"), T["load_case"]("alentejo_box2")
names = A["names"]
base = np.load(OUT / "T50_base.npz")
fold = base["alq_fold"]


def nd(a, b):
    with np.errstate(invalid="ignore", divide="ignore"):
        return (a - b) / (a + b)


def lstd(a, k=3):
    ok = np.isfinite(a)
    z = np.where(ok, a, 0.0).astype("float64")
    c = ndimage.uniform_filter(ok.astype("float64"), k)
    with np.errstate(invalid="ignore", divide="ignore"):
        mu = ndimage.uniform_filter(z, k) / c
        sd = np.sqrt(np.clip(ndimage.uniform_filter(z * z, k) / c - mu * mu, 0, None))
    sd[c < 0.5] = np.nan
    return sd


def sobel(a):
    z = np.where(np.isfinite(a), a, np.nanmedian(a)).astype("float64")
    m = np.hypot(ndimage.sobel(z, 0), ndimage.sobel(z, 1))
    m[~np.isfinite(a)] = np.nan
    return m


def texture(c):
    S = c["S"]
    n18, n25 = nd(S["pub2018_nir"], S["pub2018_red"]), nd(S["pub2025_nir"], S["pub2025_red"])
    t = [lstd(S["pub2018_nir"]), lstd(S["pub2025_nir"]), lstd(n25), sobel(n18), sobel(n25)]
    return np.stack(t, -1).reshape(-1, 5).astype("float32")


TEX = {"alqueva_olive": texture(A), "alentejo_box2": texture(B)}
r = np.load(HO / "T42_data/T42_radar_features.npz")
dvh, dvv = r["dVH"].astype("float32"), r["dVV"].astype("float32")
S1 = np.stack([dvh, dvv, dvh - dvv], -1).reshape(-1, 3)


def lr():
    return make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), LogisticRegression(max_iter=1000))


def tree3():
    return DecisionTreeClassifier(max_depth=3, min_samples_leaf=100, random_state=45)


allc = list(range(len(names)))


def drop(g):
    s = set(group_cols(names, g))
    return [i for i in allc if i not in s]


def only(*gs):
    return sorted({i for g in gs for i in group_cols(names, g)})


VAR = [("full_M1", T["lgbm"], allc, None),
       ("drop_ANN", T["lgbm"], drop("ANN"), None), ("drop_GAIN", T["lgbm"], drop("GAIN"), None),
       ("drop_PAIR", T["lgbm"], drop("PAIR"), None), ("drop_SEASON", T["lgbm"], drop("SEASON"), None),
       ("drop_NDMI", T["lgbm"], drop("NDMI"), None), ("drop_BSI", T["lgbm"], drop("BSI"), None),
       ("only_PAIR", T["lgbm"], only("PAIR"), None), ("only_PAIR_SEASON", T["lgbm"], only("PAIR", "SEASON"), None),
       ("only_ANN_GAIN", T["lgbm"], only("ANN", "GAIN"), None), ("only_NDVI", T["lgbm"], only("NDVI"), None),
       ("plus_TEX", T["lgbm"], allc, "tex"), ("plus_S1", T["lgbm"], allc, "s1"), ("plus_S1_TEX", T["lgbm"], allc, "s1tex"),
       ("family_logistic", lr, allc, None), ("family_tree_depth3", tree3, allc, None)]


def build(c, cols, extra):
    X = c["X"][:, cols]
    if extra in ("tex", "s1tex"):
        X = np.hstack([X, TEX[c["cid"]]])
    if extra in ("s1", "s1tex"):
        X = np.hstack([X, S1])
    return X


yA, H, W = A["c25perm"].ravel(), A["H"], A["W"]
rows, extra_out = [], {}
for vname, make, cols, extra in VAR:
    XA = build(A, cols, extra)
    oof = np.zeros(H * W, "float32")
    for k in range(5):
        test = fold == k
        near = ndimage.binary_dilation(test, structure=np.ones((61, 61), bool))
        idx = T["sample"]((A["D"] & ~near).ravel(), np.random.default_rng(45 + k))
        _, p = T["fit_predict"](make, XA[idx], yA[idx], XA)
        oof[test.ravel()] = p[test.ravel()]
    fA = T["finish"](A, oof.reshape(H, W) > 0.5)
    row = {"variant": vname, "n_features": XA.shape[1]}
    for tn, tg in (("cos", "c25perm"), ("osm", "osm_perm")):
        e = T["prf"](fA, A[tg], A["D"])
        row[f"alq_cv_{tn}_P"], row[f"alq_cv_{tn}_R"], row[f"alq_cv_{tn}_F1"] = round(e["P"], 4), round(e["R"], 4), round(e["F1"], 4)
    if extra in ("s1", "s1tex"):
        row["box2_note"] = "no S1 stack for box 2"
    else:
        idxA = T["sample"](A["D"].ravel(), np.random.default_rng(45))
        mdl, pB = T["fit_predict"](make, XA[idxA], yA[idxA], build(B, cols, extra))
        fB = T["finish"](B, pB.reshape(B["H"], B["W"]) > 0.5)
        for tn, tg in (("cos", "c25perm"), ("osm", "osm_perm")):
            e = T["prf"](fB, B[tg], B["D"])
            row[f"box2_{tn}_P"], row[f"box2_{tn}_R"], row[f"box2_{tn}_F1"] = round(e["P"], 4), round(e["R"], 4), round(e["F1"], 4)
        if vname == "family_tree_depth3":
            extra_out["tree_depth3_rules"] = export_text(mdl, feature_names=[names[i] for i in cols], decimals=3)
        if vname == "full_M1":
            row["check_box2_px_differing_vs_base"] = int((fB ^ base["box2_M1"]).sum())
    if vname == "full_M1":
        row["check_alq_px_differing_vs_base"] = int((fA ^ base["alq_M1"]).sum())
    rows.append(row)
    print(vname, row.get("alq_cv_cos_F1"), row.get("box2_cos_F1"), row.get("box2_osm_F1"), round(time.time() - T0), flush=True)
with open(OUT / "T50_ablation.csv", "w", newline="") as fh:
    keys = list(dict.fromkeys(k for r_ in rows for k in r_))
    w = csv.DictWriter(fh, fieldnames=keys)
    w.writeheader()
    w.writerows(rows)

# ---- importance of the frozen model
mall = lgb.Booster(model_file=str(OUT / "models/M1_all.txt"))
imp = {"gain_share": dict(zip(names, (lambda g: (g / g.sum()).round(4).tolist())(mall.feature_importance("gain"))))}
for cid, c in (("alqueva_olive", A), ("alentejo_box2", B)):
    idx = np.sort(np.random.default_rng(SEED).choice(np.flatnonzero(c["D"].ravel()), 50_000, replace=False))
    sh = mall.predict(c["X"][idx], pred_contrib=True)[:, :-1]
    ms = np.abs(sh).mean(0)
    imp[f"mean_abs_shap_{cid}"] = dict(sorted(zip(names, (ms / ms.sum()).round(4).tolist()), key=lambda t: -t[1]))
    imp[f"mean_abs_shap_by_group_{cid}"] = {g: round(float(ms[group_cols(names, g)].sum() / ms.sum()), 4)
                                           for g in ("ANN", "GAIN", "PAIR", "SEASON", "NDMI", "BSI", "NDVI")}
pB0 = mall.predict(B["X"]).astype("float32")
f0 = T["finish"](B, pB0.reshape(B["H"], B["W"]) > 0.5)
s0 = {tn: T["prf"](f0, B[tg], B["D"])["F1"] for tn, tg in (("cos", "c25perm"), ("osm", "osm_perm"))}
perm = {}
rng = np.random.default_rng(SEED)
Dix = np.flatnonzero(B["D"].ravel())
for g in ("ANN", "GAIN", "PAIR", "SEASON", "NDMI", "BSI"):
    cols = group_cols(names, g)
    dr = {"cos": [], "osm": []}
    for rep in range(3):
        X = B["X"].copy()
        sh = rng.permutation(Dix)
        X[np.ix_(Dix, cols)] = B["X"][np.ix_(sh, cols)]
        f = T["finish"](B, mall.predict(X).reshape(B["H"], B["W"]) > 0.5)
        for tn, tg in (("cos", "c25perm"), ("osm", "osm_perm")):
            dr[tn].append(s0[tn] - T["prf"](f, B[tg], B["D"])["F1"])
    perm[g] = {tn: round(float(np.mean(v)), 4) for tn, v in dr.items()}
imp["box2_group_permutation_F1_drop"] = perm
imp["box2_F1_unpermuted"] = s0
imp.update(extra_out)
imp["runtime_s"] = round(time.time() - T0)
(OUT / "T50_importance.json").write_text(json.dumps(imp, indent=1))
print(json.dumps({k: v for k, v in imp.items() if k != "gain_share" and not k.startswith("mean_abs_shap_a")}, indent=1)[:4000])
