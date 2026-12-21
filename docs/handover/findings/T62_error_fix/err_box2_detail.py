"""T62 step 1b: finer cause splits for box 2 M1 errors (same frozen M1, same domain, no tuning)."""
import json, sys
import numpy as np
sys.argv = sys.argv[:1]
exec(open("/tmp/t62/err/err_box2.py").read().split('res = {}')[0])  # reuse loaded arrays and masks
out = {}
tg3 = {}
for v in np.unique(n3[tgt & dom]):
    m = tgt & dom & (n3 == v)
    if m.sum() < 500: continue
    tg3[str(v)] = {"target_px": int(m.sum()), "recall": round(float((flag & m).sum() / m.sum()), 3),
                   "FN_px": int((fn_m & (n3 == v)).sum()), "median_ndvi2025_FN": round(float(np.nanmedian(ndvi25[fn_m & (n3 == v)])), 3) if (fn_m & (n3 == v)).any() else None,
                   "median_dpub_FN": round(float(np.nanmedian(dpub[fn_m & (n3 == v)])), 3) if (fn_m & (n3 == v)).any() else None}
out["recall_by_COS2025_n3_target"] = tg3
bins_d = [-9, -0.10, 0.10, 9]; lab_d = ["decline d_pub<-0.10", "small change |d_pub|<=0.10", "gain d_pub>0.10"]
out["FN_by_dpub_bin"] = {lab_d[i]: int((fn_m & (dpub > bins_d[i]) & (dpub <= bins_d[i + 1])).sum()) for i in range(3)}
bins_n = [-9, 0.30, 0.50, 9]; lab_n = ["ndvi2025<0.30", "0.30-0.50", ">=0.50"]
out["FN_by_ndvi2025_bin"] = {lab_n[i]: int((fn_m & (ndvi25 > bins_n[i]) & (ndvi25 <= bins_n[i + 1])).sum()) for i in range(3)}
out["FN_by_ndvi2025_bin_all_target"] = {lab_n[i]: round(float((tgt & dom & (ndvi25 > bins_n[i]) & (ndvi25 <= bins_n[i + 1]) & ~flag).sum() / max((tgt & dom & (ndvi25 > bins_n[i]) & (ndvi25 <= bins_n[i + 1])).sum(), 1)), 3) for i in range(3)}
out["recall_by_ndvi2025_bin"] = {lab_n[i]: round(float((flag & tgt & dom & (ndvi25 > bins_n[i]) & (ndvi25 <= bins_n[i + 1])).sum() / max((tgt & dom & (ndvi25 > bins_n[i]) & (ndvi25 <= bins_n[i + 1])).sum(), 1)), 3) for i in range(3)}
fpc = {}
for v in np.unique(n2[fp_m]):
    m = fp_m & (n2 == v)
    if m.sum() < 200: continue
    fpc[str(v)] = {"FP_px": int(m.sum()), "median_ndvi2025": round(float(np.nanmedian(ndvi25[m])), 3), "median_ndvi2018": round(float(np.nanmedian(ndvi18[m])), 3), "median_dpub": round(float(np.nanmedian(dpub[m])), 3), "share_edge": round(float((edge[m]).mean()), 3)}
out["FP_profile_by_COS2025_n2"] = fpc
out["FP_by_ndvi2025_bin"] = {lab_n[i]: int((fp_m & (ndvi25 > bins_n[i]) & (ndvi25 <= bins_n[i + 1])).sum()) for i in range(3)}
print(json.dumps(out, indent=1, ensure_ascii=False))
(Path := None)
json.dump(out, open("/tmp/t62/err/out/box2_error_detail.json", "w"), indent=1, ensure_ascii=False)
