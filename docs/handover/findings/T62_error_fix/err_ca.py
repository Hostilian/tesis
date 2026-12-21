"""T62 step 1c: frozen M1 errors on the four California boxes by CDL 2025 class and canopy/change proxies."""
import json, sys
from pathlib import Path
import numpy as np, lightgbm as lgb
from scipy import ndimage
sys.path.insert(0, "/tmp/nn/scripts"); sys.path.insert(0, "/tmp/nn/scripts/..")
import importlib.util
spec = importlib.util.spec_from_file_location("nn_ca_mod", "/mnt/project-files/sentinel-handover/T52b_neural/scripts/nn_ca.py")
src = open(spec.origin).read().split("def main():")[0]
ns = {}; exec(compile(src, spec.origin, "exec"), ns)  # helper functions only (load_box, cdl_on_grid, patch_filter, BOXES)
from nn_run import M1_FILE, prf
import lightgbm as lgb
OUT = Path("/tmp/t62/err/out"); OUT.mkdir(parents=True, exist_ok=True)
m1 = lgb.Booster(model_file=M1_FILE)
cdl_name = {}
import rasterio
per_box = {}; pooled = {"D": [], "T": [], "pix": [], "pat": []}
rec = {"codes_FN": {}, "codes_FP": {}, "codes_TP": {}}
causes_FN = {}; causes_FP = {}
for cid in ns["BOXES"]:
    B = ns["load_box"](cid)
    H, W = B["shape"]; X = B["X"]; names = B["names"]
    col = lambda n: X[:, names.index(n)]
    p = m1.predict(X)
    ok = B["joint"] & ~B["water"]
    flag = ((p > 0.5) & ok).reshape(H, W)
    pf = ns["patch_filter"](flag).ravel()
    D = B["D"]; T = B["tgt"]
    fl = flag.ravel()
    pooled["D"].append(D); pooled["T"].append(T); pooled["pix"].append(fl); pooled["pat"].append(pf)
    c25 = ns["cdl_on_grid"](cid, 2025, {"transform": None, "crs": None, "shape": (H, W)}) if False else None
    per_box[cid] = {"n_D": int(D.sum()), "pix_F1": round(prf(fl, T, D)["f1"], 3), "patch_F1": round(prf(pf, T, D)["f1"], 3)}
    # per-pixel CDL 2025 class (re-read from the clip, same grid as load_box)
    import json as _j
    g = _j.load(open(f"/tmp/nn/ca/bands/ca_{cid}_fetch.json"))["grid"]
    from rasterio.transform import Affine
    grid = {"transform": Affine(*g["transform"][:6]), "crs": g["crs"], "shape": (g["height"], g["width"])}
    cdl = ns["cdl_on_grid"](cid, 2025, grid).ravel()
    fn = D & T & ~pf; fp = D & ~T & pf
    ndvi25 = col("ndvi_2025"); ndvimax = col("ndvi_max"); dpub = col("d_pub")
    edge = np.zeros((H, W), bool); c2 = cdl.reshape(H, W)
    for dy, dx in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
        edge |= np.roll(np.roll(c2, dy, 0), dx, 1) != c2
    edge = edge.ravel()
    for code in np.unique(cdl[fn]):
        causes_FN[f"{cid}:{code}"] = int((fn & (cdl == code)).sum())
    for code in np.unique(cdl[fp]):
        causes_FP[f"{cid}:{code}"] = int((fp & (cdl == code)).sum())
    # FN cause hierarchy (first match wins) on patch-filtered errors
    for name, m in [("FN", fn), ("FP", fp)]:
        tgt_cause = {}
        tgt_cause["field edge (CDL neighbour differs)"] = int((m & edge).sum())
        rest = m & ~edge
        if name == "FN":
            tgt_cause["young or sparse canopy (max NDVI<0.30)"] = int((rest & (ndvimax < 0.30)).sum())
            rest2 = rest & ~(ndvimax < 0.30)
            tgt_cause["NDVI decline d_pub<-0.10"] = int((rest2 & (dpub < -0.10)).sum())
            tgt_cause["small change |d_pub|<=0.10"] = int((rest2 & (np.abs(dpub) <= 0.10)).sum())
            tgt_cause["other (gain d_pub>0.10 but not flagged)"] = int((rest2 & (dpub > 0.10)).sum())
        else:
            tgt_cause["greening d_pub>0.10 (not perm 2018)"] = int((rest & (dpub > 0.10)).sum())
            tgt_cause["small change |d_pub|<=0.10"] = int((rest & (np.abs(dpub) <= 0.10)).sum())
            tgt_cause["decline d_pub<-0.10"] = int((rest & (dpub < -0.10)).sum())
        per_box[cid]["cause_" + name] = tgt_cause
    per_box[cid]["FN_px"] = int(fn.sum()); per_box[cid]["FP_px"] = int(fp.sum())
    print(cid, per_box[cid], flush=True)
D = np.concatenate(pooled["D"]); T = np.concatenate(pooled["T"])
pix = np.concatenate(pooled["pix"]); pat = np.concatenate(pooled["pat"])
res = {"boxes": per_box, "pooled_patch": prf(pat, T, D), "pooled_pixel": prf(pix, T, D),
       "FN_by_CDL_code_pixels": dict(sorted(causes_FN.items(), key=lambda kv: -kv[1])[:25]),
       "FP_by_CDL_code_pixels": dict(sorted(causes_FP.items(), key=lambda kv: -kv[1])[:25])}
(OUT / "ca_error_causes.json").write_text(json.dumps(res, indent=1, default=float))
print(json.dumps({k: res[k] for k in ("pooled_patch",)}, default=float))
print(json.dumps(res["FN_by_CDL_code_pixels"])); print(json.dumps(res["FP_by_CDL_code_pixels"]))
