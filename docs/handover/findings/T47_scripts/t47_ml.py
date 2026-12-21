"""T47 step 6: the frozen T45 M1 LightGBM model applied unchanged to the pilot window W.

Frozen model = M1 exactly as in T45's box-2 transfer: hyper-parameters of T45_rule.md, trained on all of the
Alqueva box (domain D = T36 D, target = COS 2025 permanent crop from T34_masks.npz), 200,000 pixels drawn with
numpy default_rng(45). The fitted booster is saved (model file + sha256) so the Alentejo-wide run uses the same model.
Features: copied unchanged from T45_scripts/t45_model.py features() (F1 set, 44 values).

Usage: python -I -W ignore t47_ml.py <repo> <sentinel-handover dir> <alqueva_olive_bands.npz> <work dir with cosW/> <outdir>
"""
import hashlib, json, sys, time
from pathlib import Path
import lightgbm as lgb
import numpy as np
import rasterio
from rasterio.transform import Affine

REPO = Path(sys.argv[1]).resolve(); SH = Path(sys.argv[2]).resolve(); ALQ = Path(sys.argv[3]); WORK = Path(sys.argv[4]); OUT = Path(sys.argv[5])
OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(REPO / "pipeline" / "src"))
import case_study as cs  # noqa: E402

SEED = 45; YEARS = list(range(2018, 2026)); T0 = time.time()


def nd(a, b):
    with np.errstate(invalid="ignore", divide="ignore"):
        return (a - b) / (a + b)


def features(S):  # == T45 features(S, context=False)
    L = {}; names, cols = [], []
    def add(n, a):
        names.append(n); cols.append(a.astype("float32"))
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
    d_pub = L["pub2025"]["ndvi"] - L["pub2018"]["ndvi"]; amp = L["pub2025"]["ndvi"] - L["may2025"]["ndvi"]
    add("pub_ndvi_2018", L["pub2018"]["ndvi"]); add("pub_ndvi_2025", L["pub2025"]["ndvi"]); add("d_pub", d_pub)
    add("d_pub_ndmi", L["pub2025"]["ndmi"] - L["pub2018"]["ndmi"]); add("may2025_ndvi", L["may2025"]["ndvi"])
    add("amp", amp); add("abs_amp", np.abs(amp))
    stack = np.stack([L[f"ann{y}"]["ndvi"] for y in YEARS], 0); ok = np.isfinite(stack); n = ok.sum(0)
    x = np.array(YEARS, "float64")[:, None, None]
    with np.errstate(invalid="ignore", divide="ignore"):
        xm = np.where(ok, x, 0).sum(0) / n; ym = np.nansum(stack, 0) / n
        sxy = np.where(ok, (x - xm) * (np.nan_to_num(stack) - ym), 0).sum(0); sxx = np.where(ok, (x - xm) ** 2, 0).sum(0)
        slope = np.where(n >= 3, sxy / sxx, np.nan)
    allnan = n == 0
    add("ndvi_slope", slope)
    add("ndvi_std", np.where(n >= 3, np.nanstd(np.where(ok, stack, np.nan), 0), np.nan))
    add("ndvi_max", np.where(allnan, np.nan, np.nanmax(np.where(ok, stack, -9), 0)))
    add("min_g2024_g2025", np.minimum(g[2024], g[2025]))
    add("n_years_gain_gt_012", sum(np.nan_to_num(g[y], nan=-9) > 0.12 for y in YEARS[1:]).astype("float32"))
    add("year_of_max_ndvi", np.where(allnan, np.nan, np.argmax(np.where(ok, stack, -9), 0) + 2018.0))
    return names, np.stack(cols, -1)


# ---------------- train the frozen model (T45 transfer fit)
A = np.load(ALQ)
names, XA = features(A); XA = XA.reshape(-1, len(names))
DA = np.load(SH / "T36_data/T36_masks.npz")["D"].ravel(); yA = np.load(SH / "T34_data/T34_masks.npz")["c25perm"].ravel()
idx = np.flatnonzero(DA); idx = np.sort(np.random.default_rng(SEED).choice(idx, 200_000, replace=False))
mdl = lgb.LGBMClassifier(n_estimators=400, learning_rate=0.05, num_leaves=31, min_child_samples=100,
                         colsample_bytree=0.8, subsample=0.8, subsample_freq=1, reg_lambda=1.0,
                         random_state=SEED, n_jobs=4, verbose=-1).fit(XA[idx], yA[idx])
mf = OUT / "T47_M1_frozen_lgbm.txt"; mdl.booster_.save_model(str(mf))
log = {"model_file": mf.name, "model_sha256": hashlib.sha256(mf.read_bytes()).hexdigest(), "feature_names": names,
       "train_pixels": int(len(idx)), "train_positive_share": float(yA[idx].mean()), "lightgbm": lgb.__version__}
del XA, A
print("trained", round(time.time() - T0, 1), flush=True)

# ---------------- apply on W in row strips
X0, X1, Y0, Y1 = 560000.0, 609780.0, 4190220.0, 4250000.0
W, H = int((X1 - X0) / 10), int((Y1 - Y0) / 10)
cfg = json.loads((REPO / "pipeline/case_studies/alqueva_olive.json").read_text())
t20 = json.loads((SH / "T20_data/T20_run.json").read_text())
layers = {"pub2018": cfg["before_item"], "pub2025": cfg["after_item"], "may2025": cfg["seasonal_item"]}
layers.update({f"ann{y}": p["id"] for y, p in t20["picked"].items()})
items = cs.fetch_items(sorted(set(layers.values()))); meta = {k: cs.item_metadata(v) for k, v in items.items()}
with cs._gdal_env(), rasterio.open(meta[cfg["before_item"]]["assets"]["red"]["href"]) as ds:
    crs = ds.crs
prob = np.zeros((H, W), "uint8"); joint = np.zeros((H, W), bool); water = np.zeros((H, W), bool)
STRIP = 1000
for r0 in range(0, H, STRIP):
    h = min(STRIP, H - r0); yt = Y1 - 10 * r0
    grid = cs.Grid(crs, Affine(10, 0, X0, 0, -10, yt), W, h, (X0, yt - 10 * h, X1, yt))
    S = {}
    for name, iid in layers.items():
        obs = cs.load_observation(meta[iid], grid, "bsi", [4, 5, 6])
        for b in ("blue", "red", "nir", "swir16"):
            S[f"{name}_{b}"] = np.where(obs.valid, obs.bands[b], np.nan).astype("float32")
        if name in ("pub2018", "pub2025"):
            S[f"{name}_valid"] = obs.valid; S[f"water_{name}"] = obs.scl == 6
    _, X = features(S); X = X.reshape(-1, len(names))
    p = np.zeros(len(X), "float32")
    for s in range(0, len(X), 500_000):
        p[s:s + 500_000] = mdl.predict_proba(X[s:s + 500_000])[:, 1]
    prob[r0:r0 + h] = np.round(p.reshape(h, W) * 250).astype("uint8")
    joint[r0:r0 + h] = S["pub2018_valid"] & S["pub2025_valid"]; water[r0:r0 + h] = S["water_pub2018"] | S["water_pub2025"]
    print("strip", r0, round(time.time() - T0, 1), flush=True)
    del S, X
flag = cs.keep_patches_ge((prob > 125) & joint & ~water, 100)
log["layers"] = layers; log["runtime_s"] = round(time.time() - T0, 1)
np.savez_compressed(OUT / "T47_ml_W.npz", prob=prob, joint=joint, water=water, flag=flag)
prof = dict(driver="GTiff", height=H, width=W, count=1, dtype="uint8", crs="EPSG:32629", transform=Affine(10, 0, X0, 0, -10, Y1),
            compress="deflate", tiled=True, blockxsize=512, blockysize=512)
with rasterio.open(OUT / "T47_M1_probability_x250.tif", "w", **prof) as ds:
    ds.write(prob, 1)
(OUT / "T47_ml_run.json").write_text(json.dumps(log, indent=1, default=str))
print("done", log["runtime_s"])
