"""T62 step 1: break M1 false positives and false negatives in box 2 by cause (frozen M1, no retraining, no tuning)."""
import json, sys
from pathlib import Path
import numpy as np, lightgbm as lgb
from scipy import ndimage
sys.path.insert(0, "/tmp/nn/scripts")
import nn_run as nr

OUT = Path("/tmp/t62/err/out"); OUT.mkdir(parents=True, exist_ok=True)
B = nr.load("box2")
names = B["names"]; X = B["X"]; H, W = B["shape"]
col = lambda n: X[:, names.index(n)]
cls = np.load("/tmp/t62/err/box2_cos25_code.npy").ravel()
codes = json.load(open("/tmp/t62/err/box2_codes.json"))
lab_by_code = {}  # n2 label from the COS file
fc = json.load(open("/mnt/project-files/sentinel-handover/T46_data/T46_alentejo_box2_cos2025v1.geojson"))["features"]
for f in fc:
    p = f["properties"]; lab_by_code[p["cos25v1_n4_c"]] = (p["cos25v1_n2_c"], p["cos25v1_n2_l"], p["cos25v1_n3_c"], p["cos25v1_n3_l"])
code_of = {int(k): v for k, v in codes["index"].items()}
n3 = np.array(["none"] * cls.size, dtype=object)
n2 = np.array(["none"] * cls.size, dtype=object)
for k, c in code_of.items():
    m = cls == k
    n2[m] = lab_by_code[c][1]; n3[m] = lab_by_code[c][3]

m1 = lgb.Booster(model_file=nr.M1_FILE)
p = m1.predict(X)
dom = B["joint"] & ~B["c18"]
flag = (p > 0.5) & B["joint"] & ~B["water"]
tgt = B["c25"]
d = dom.ravel() if dom.ndim > 1 else dom
flag = flag.ravel(); tgt = tgt.ravel(); dom = dom.ravel(); water = B["water"].ravel()
tp = (flag & tgt & dom).sum(); fp = (flag & ~tgt & dom).sum(); fn = (~flag & tgt & dom).sum()
P = tp / (tp + fp); R = tp / (tp + fn); F1 = 2 * P * R / (P + R)
print(f"M1 box2 pixel: P {P:.3f} R {R:.3f} F1 {F1:.3f} (T52b reports 0.870)")

# Edge: pixel whose 4-neighbour is in another COS class (mixed-pixel / field-edge proxy)
c2 = cls.reshape(H, W)
edge = np.zeros((H, W), bool)
for dy, dx in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
    sh = np.roll(np.roll(c2, dy, 0), dx, 1)
    edge |= sh != c2
edge = edge.ravel()
# Connected components of the error maps (4-connectivity), size in ha
def comp_ha(mask):
    lab, n = ndimage.label(mask.reshape(H, W))
    sizes = np.bincount(lab.ravel()); sizes[0] = 0
    return sizes[lab.ravel()] * 0.01

fp_m = flag & ~tgt & dom; fn_m = ~flag & tgt & dom
ndvi25 = col("ndvi_2025"); ndvi18 = col("ndvi_2018"); ndvimax = col("ndvi_max"); dpub = col("d_pub")

rows = {"fp": [], "fn": []}
def tabulate(kind, mask, cause_of):
    total = int(mask.sum()); out = {}
    for cname in np.unique(cause_of[mask]):
        sel = mask & (cause_of == cname)
        out[str(cname)] = int(sel.sum())
    return total, dict(sorted(out.items(), key=lambda kv: -kv[1]))

# FP causes: COS 2025 class of the flagged pixel (mutually exclusive, level 2)
fp_cause = np.where(n2 == "Florestas", "forest", np.where(n2 == "Matos", "scrub",
          np.where(np.isin(n2, ["Agricultura"]), "annual/other agriculture",
          np.where(np.isin(n2, ["Pastagens"]), "pasture", "other"))))
# refine FP with the actual labels present
fp_cause = np.array(fp_cause, dtype=object)
fp_cause[edge & fp_m] = "field edge (any class)"
res = {}
res["n2_labels_present"] = sorted({str(v) for v in n2.ravel()})
res["M1_box2"] = {"precision": round(float(P), 3), "recall": round(float(R), 3), "F1": round(float(F1), 3),
                  "FP_px": int(fp_m.sum()), "FN_px": int(fn_m.sum()), "TP_px": int(tp)}

res["FP_by_COS2025_n2"] = dict(sorted({str(v): int((fp_m & (n2 == v)).sum()) for v in np.unique(n2[fp_m])}.items(), key=lambda kv: -kv[1]))
res["FP_by_COS2025_n3"] = dict(sorted({str(v): int((fp_m & (n3 == v)).sum()) for v in np.unique(n3[fp_m])}.items(), key=lambda kv: -kv[1])[:12])
res["FP_edge_share"] = round(float((fp_m & edge).sum() / max(fp_m.sum(), 1)), 3)
res["FP_green_2018_ndvi_ge_0.5_px"] = int((fp_m & (ndvi18 >= 0.5)).sum())
res["FP_component_ha_median"] = float(np.median(comp_ha(fp_m)[fp_m])) if fp_m.any() else None

# FN causes by COS 2025 olive / vine / fruit and by canopy and change proxies (first match wins)
fn_cause = np.full(fn_m.shape, "other (NDVI change large, not flagged)", dtype=object)
fn_cause[fn_m & (dpub < 0.10)] = "small NDVI change 2018-2025 (d_pub<0.10)"
fn_cause[fn_m & edge] = "field edge (any class)"
fn_cause[fn_m & (ndvimax < 0.30)] = "young or sparse canopy (max NDVI<0.30)"
res["FN_by_cause_hierarchy"] = dict(sorted({str(v): int((fn_m & (fn_cause == v)).sum()) for v in np.unique(fn_cause[fn_m])}.items(), key=lambda kv: -kv[1]))
res["FN_by_COS2025_n3"] = dict(sorted({str(v): int((fn_m & (n3 == v)).sum()) for v in np.unique(n3[fn_m])}.items(), key=lambda kv: -kv[1]))
res["FN_ndvi2025_median"] = round(float(np.nanmedian(ndvi25[fn_m])), 3)
res["FN_dpub_median"] = round(float(np.nanmedian(dpub[fn_m])), 3)
res["TP_ndvi2025_median"] = round(float(np.nanmedian(ndvi25[flag & tgt & dom])), 3)
res["FN_component_ha_median"] = float(np.median(comp_ha(fn_m)[fn_m])) if fn_m.any() else None
res["FN_edge_share"] = round(float((fn_m & edge).sum() / max(fn_m.sum(), 1)), 3)
res["FN_young_share_ndvimax<0.3"] = round(float((fn_m & (ndvimax < 0.30)).sum() / max(fn_m.sum(), 1)), 3)

np.savez_compressed(OUT / "box2_M1_error_maps.npz", fp=fp_m.reshape(H, W), fn=fn_m.reshape(H, W), flag=flag.reshape(H, W), p=p.reshape(H, W).astype("float32"))
(OUT / "box2_error_causes.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
print(json.dumps(res, indent=1, ensure_ascii=False))
