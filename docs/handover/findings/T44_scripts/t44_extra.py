"""T44 step 4: per-blob increase/decrease/invalid shares and COS level-2 mix of the run's increase patches.
Usage: python -I t44_extra.py <data_dir> <out_json>"""
import json, sys
from pathlib import Path
import numpy as np
from scipy import ndimage
d_dir, out = Path(sys.argv[1]), Path(sys.argv[2])
res = {}
for case, t in (("neves_corvo_mine", 0.05), ("aljustrel_mine", 0.075)):
    a = np.load(d_dir / f"{case}.npz"); dd = np.load(d_dir / f"{case}_derived.npz")
    meta = json.loads((d_dir / f"{case}.json").read_text())
    v, m, cen, raw = dd["valid"], dd["mine25"], dd["cen"], dd["raw"]
    lab, n = ndimage.label(m); blobs = []
    for i in range(1, n + 1):
        s = lab == i
        if s.sum() < 1000: continue
        sv = s & v; ys, xs = np.nonzero(s)
        wb, wa = a["scl_before"][s] == 6, a["scl_after"][s] == 6
        blobs.append({"area_ha": round(s.sum() / 100, 1), "row_col_centre": [int(ys.mean()), int(xs.mean())],
                      "invalid_share": round(1 - sv.sum() / s.sum(), 3),
                      "scl_water_2018": round(float(wb.mean()), 3), "scl_water_2025": round(float(wa.mean()), 3),
                      "centred_inc_share": round(float(((cen > t) & sv).sum() / s.sum()), 3),
                      "centred_dec_share": round(float(((cen < -t) & sv).sum() / s.sum()), 3),
                      "raw_inc_share": round(float(((raw > t) & sv).sum() / s.sum()), 3),
                      "raw_dec_share": round(float(((raw < -t) & sv).sum() / s.sum()), 3),
                      "ndvi2018_median": round(float(np.median(a["ndvi_before"][sv])), 3),
                      "ndvi2025_median": round(float(np.median(a["ndvi_after"][sv])), 3)})
    # increase patches (>=1 ha, 8-conn) of the run, by COS 2025 level-2 class
    inc = (cen > t) & v
    l2, k = ndimage.label(inc, structure=np.ones((3, 3))); sz = np.bincount(l2.ravel()); keep = sz >= 100; keep[0] = False
    pm = keep[l2]
    codes = np.array(["none"] + [".".join(c.split(".")[:2]) for c in meta["cos"]["2025"]["codes"]], dtype=object)[a["cos2025"]]
    u, c = np.unique(codes[pm], return_counts=True); o = np.argsort(-c)
    res[case] = {"threshold": t, "mining_blobs_ge_10ha": sorted(blobs, key=lambda r: -r["area_ha"]),
                 "increase_patch_ha": round(pm.sum() / 100, 2),
                 "increase_patch_ha_by_cos2025_level2": {str(u[i]): round(c[i] / 100, 2) for i in o}}
json.dump(res, open(out, "w"), indent=1); print(json.dumps(res, indent=1))
