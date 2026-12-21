"""T47b step 1: frozen M1 on dryland window W2 (29SNB). Same code path as pipeline/regional/alentejo_run.py.

Usage: python -I -W ignore t47b_predict.py <repo on branch claude/alentejo-orchard-run> <plan.json> <outdir>
"""
import json, sys, time
from pathlib import Path
import numpy as np
import rasterio
from rasterio.transform import Affine

REPO = Path(sys.argv[1]).resolve(); PLAN = json.loads(Path(sys.argv[2]).read_text()); OUT = Path(sys.argv[3]); OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(REPO / "pipeline" / "regional"))
import alentejo_run as ar  # noqa: E402
cs = ar.cs
X0, X1, Y0, Y1 = 540000.0, 590000.0, 4130000.0, 4190000.0
W, H = int((X1 - X0) / 10), int((Y1 - Y0) / 10)
T0 = time.time()
booster, msha = ar.load_model()
ids = {k: v["id"] for k, v in PLAN["tiles"]["29SNB"]["layers"].items()}
items = cs.fetch_items(sorted(set(ids.values()))); meta = {k: cs.item_metadata(v) for k, v in items.items()}
with cs._gdal_env(), rasterio.open(meta[ids["ann2018"]]["assets"]["red"]["href"]) as ds:
    crs = ds.crs
prob = np.zeros((H, W), "uint8"); joint = np.zeros((H, W), bool); water = np.zeros((H, W), bool)
ndvi = {y: np.full((H, W), -32768, "int16") for y in ar.YEARS}
for r0 in range(0, H, 1000):
    h = min(1000, H - r0); yt = Y1 - 10 * r0
    grid = cs.Grid(crs, Affine(10, 0, X0, 0, -10, yt), W, h, (X0, yt - 10 * h, X1, yt))
    S = {}
    for name, iid in ids.items():
        obs = cs.load_observation(meta[iid], grid, "bsi", [4, 5, 6])
        for b in ("blue", "red", "nir", "swir16"):
            S[f"{name}_{b}"] = np.where(obs.valid, obs.bands[b], np.nan).astype("float32")
        if name in ("pub2018", "pub2025"):
            S[f"{name}_valid"] = obs.valid; S[f"water_{name}"] = obs.scl == 6
    names, X, nd = ar.features(S); X = X.reshape(-1, len(names))
    p = np.concatenate([booster.predict(X[s:s + 500_000]) for s in range(0, len(X), 500_000)])
    prob[r0:r0 + h] = np.round(p.reshape(h, W) * 250).astype("uint8")
    joint[r0:r0 + h] = S["pub2018_valid"] & S["pub2025_valid"]; water[r0:r0 + h] = S["water_pub2018"] | S["water_pub2025"]
    for y in ar.YEARS:
        ndvi[y][r0:r0 + h] = np.where(np.isfinite(nd[y]), np.round(np.clip(nd[y], -1, 1) * 10000), -32768)
    print("strip", r0, round(time.time() - T0, 1), flush=True)
    del S, X
flag = cs.keep_patches_ge((prob > 125) & joint & ~water, 100)
np.savez_compressed(OUT / "T47b_pred.npz", prob=prob, joint=joint, water=water, flag=flag, **{f"ndvi{y}": ndvi[y] for y in ar.YEARS})
(OUT / "T47b_predict.json").write_text(json.dumps({"window": [X0, Y0, X1, Y1], "layers": ids, "model_sha256": msha,
                                                    "runtime_s": round(time.time() - T0, 1), "env": cs.environment_versions()}, indent=1, default=str))
print("done", round(time.time() - T0, 1))
