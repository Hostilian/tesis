"""T44 step 2: why the Neves-Corvo BSI method flags so little of COS mining at Aljustrel.
Usage: python -I t44_analyse.py <data_dir> <out_json>
Reads <case>.npz / <case>.json written by t44_fetch.py for neves_corvo_mine and aljustrel_mine."""
import json, sys
from pathlib import Path
import numpy as np
from scipy import ndimage

d_dir, out = Path(sys.argv[1]), Path(sys.argv[2])
CASES = {"neves_corvo_mine": 0.05, "aljustrel_mine": 0.075}  # run thresholds (published / T32)
GRID = [0.03, 0.05, 0.075, 0.1, 0.15, 0.2]
Q = [0.05, 0.25, 0.5, 0.75, 0.95]

def qs(v):
    return {f"q{int(q*100):02d}": round(float(np.quantile(v, q)), 4) for q in Q} if v.size else {}

def patches_ge(mask, min_px=100):
    lab, n = ndimage.label(mask, structure=np.ones((3, 3)))  # 8-connectivity as repo
    if n == 0: return mask
    sz = np.bincount(lab.ravel()); keep = sz >= min_px; keep[0] = False
    return keep[lab]

res = {}
for case, t_run in CASES.items():
    a = np.load(d_dir / f"{case}.npz"); meta = json.loads((d_dir / f"{case}.json").read_text())
    c18, c25 = meta["cos"]["2018"]["codes"], meta["cos"]["2025"]["codes"]
    code18 = np.array([""] + c18, dtype=object)[a["cos2018"]]
    code25 = np.array([""] + c25, dtype=object)[a["cos2025"]]
    valid = a["valid_before"] & a["valid_after"]
    raw = a["bsi_after"] - a["bsi_before"]
    med = float(np.median(raw[valid])); cen = raw - med
    cvalid = a["valid_control_before"] & a["valid_after"]
    ctrl = a["bsi_after"] - a["bsi_control_before"]
    ctrl_c = ctrl - np.median(ctrl[cvalid])
    p99 = float(np.quantile(np.abs(ctrl_c[cvalid]), 0.99))
    mine25 = np.vectorize(lambda c: c.startswith("1.6"))(code25)
    mine18 = np.vectorize(lambda c: c.startswith("1.6"))(code18)
    incos = a["cos2025"] > 0
    R = {"raw_median_delta": round(med, 4), "control_p99_recomputed": round(p99, 4), "run_threshold": t_run,
         "grid_px": int(valid.size), "joint_valid_px": int(valid.sum())}
    # --- 1. COS class mix
    def mix(codes, sel, level):
        cc = np.vectorize(lambda c: ".".join(c.split(".")[:level]) if c else "none")(codes[sel])
        u, n = np.unique(cc, return_counts=True); o = np.argsort(-n)
        return {str(u[i]): round(n[i] / 100, 1) for i in o}
    allpx = np.ones_like(valid)
    R["cos2025_level2_ha_box"] = mix(code25, allpx, 2)
    R["cos2025_level4_ha_box_top12"] = dict(list(mix(code25, allpx, 4).items())[:12])
    R["mining_2025_level4_ha"] = mix(code25, mine25, 4)
    R["mining_2018_level4_ha"] = mix(code18, mine18, 4)
    R["mining_area_ha"] = {"2018": round(mine18.sum() / 100, 2), "2025": round(mine25.sum() / 100, 2),
                           "both": round((mine18 & mine25).sum() / 100, 2),
                           "new_2025": round((mine25 & ~mine18).sum() / 100, 2),
                           "lost_2018_only": round((mine18 & ~mine25).sum() / 100, 2)}
    # COS 2018 class of land that is mining in 2025, and transitions inside mining
    R["cos2018_class_of_mining2025_ha"] = mix(code18, mine25, 4)
    # --- 2. validity and SCL inside mining (water/dark pixels are dropped by SCL 4/5/6)
    def scl_mix(sel):
        out = {}
        for role in ("before", "after"):
            u, n = np.unique(a[f"scl_{role}"][sel], return_counts=True)
            out[role] = {int(k): round(v / sel.sum(), 4) for k, v in zip(u, n)}
        return out
    R["mining2025_scl_share"] = scl_mix(mine25)
    R["mining2025_joint_valid_share"] = round(float(valid[mine25].mean()), 4)
    # --- 3. distributions
    groups = {"mining2025": mine25 & valid, "mining_both_years": mine18 & mine25 & valid,
              "new_mining": mine25 & ~mine18 & valid,
              "not_mining_in_cos": ~mine25 & ~mine18 & valid & incos}
    D = {}
    for g, s in groups.items():
        D[g] = {"px": int(s.sum()),
                "bsi_2018": qs(a["bsi_before"][s]), "bsi_2025": qs(a["bsi_after"][s]),
                "ndvi_2018": qs(a["ndvi_before"][s]), "ndvi_2025": qs(a["ndvi_after"][s]),
                "delta_raw": qs(raw[s]), "delta_centred": qs(cen[s])}
    R["distributions"] = D
    # baseline saturation: share of mining pixels already in the top decile of box BSI in 2018
    p90 = float(np.quantile(a["bsi_before"][valid], 0.9))
    R["box_bsi2018_p90"] = round(p90, 4)
    R["mining2025_share_bsi2018_above_box_p90"] = round(float((a["bsi_before"][groups["mining2025"]] > p90).mean()), 4)
    # delta by 2018 baseline tercile of the whole box, inside mining
    edges = np.quantile(a["bsi_before"][valid], [0, 1/3, 2/3, 1])
    s = groups["mining2025"]; bt = np.digitize(a["bsi_before"][s], edges[1:-1])
    R["mining_centred_delta_by_box_bsi2018_tercile"] = {
        ["low", "mid", "high"][k]: {"share_px": round(float((bt == k).mean()), 3),
                                     "median_centred": round(float(np.median(cen[s][bt == k])), 4) if (bt == k).any() else None,
                                     "share_gt_0.05": round(float((cen[s][bt == k] > 0.05).mean()), 3) if (bt == k).any() else None}
        for k in range(3)}
    R["box_bsi2018_tercile_edges"] = [round(float(e), 4) for e in edges]
    # --- 4. threshold x centring curve, pixel level and >=1 ha patch level (share of mining2025 area)
    curve = []
    nmine = mine25.sum()
    for t in GRID:
        row = {"t": t}
        for lab, arr in (("centred", cen), ("raw", raw)):
            inc = (arr > t) & valid; dec = (arr < -t) & valid
            row[f"{lab}_px_inc"] = round(float(inc[mine25].sum() / nmine), 4)
            row[f"{lab}_px_dec"] = round(float(dec[mine25].sum() / nmine), 4)
            row[f"{lab}_patch_inc"] = round(float(patches_ge(inc)[mine25].sum() / nmine), 4)
            row[f"{lab}_patch_dec"] = round(float(patches_ge(dec)[mine25].sum() / nmine), 4)
            row[f"{lab}_patch_inc_box_ha"] = round(float(patches_ge(inc).sum() / 100), 1)
        curve.append(row)
    R["mining2025_flag_curve"] = curve
    # threshold that would flag 46.1 % of Aljustrel mining pixels (Neves patch share), centred
    v = cen[groups["mining2025"]]
    R["centred_threshold_giving_px_share"] = {str(s_): round(float(np.quantile(v, 1 - s_)), 4) for s_ in (0.461, 0.507, 0.306)}
    # --- 5. how much changed: index-free change vector, centred per band, vs control-pair noise
    bands = ("blue", "red", "nir", "swir16")
    def cv(b_after, b_before, sel_med):
        comps = []
        for k in bands:
            dd = a[f"{k}_{b_after}"] - a[f"{k}_{b_before}"]
            comps.append(dd - np.median(dd[sel_med]))
        return np.sqrt(sum(c * c for c in comps))
    cvm = cv("after", "before", valid); cvc = cv("after", "control_before", cvalid)
    cv99 = float(np.quantile(cvc[cvalid], 0.99))
    def cvshare(sel): return round(float((cvm[sel & valid] > cv99).mean()), 4)
    R["change_vector"] = {"control_p99_reflectance": round(cv99, 4),
                          "share_above_control_p99": {g: cvshare(s) for g, s in groups.items()},
                          "box": cvshare(np.ones_like(valid))}
    # NDVI change inside mining (vegetation cleared or regrown)
    nd = a["ndvi_after"] - a["ndvi_before"]; nd_c = nd - np.median(nd[valid])
    R["ndvi_delta_centred_mining2025"] = qs(nd_c[groups["mining2025"]])
    # --- 6. per mining polygon 2025 (connected COS mining blobs on grid)
    lab, n = ndimage.label(mine25)
    per = []
    for i in range(1, n + 1):
        s = (lab == i)
        if s.sum() < 200: continue
        sv = s & valid
        ys, xs = np.nonzero(s)
        per.append({"blob": i, "area_ha": round(s.sum() / 100, 1), "valid_share": round(float(sv.sum() / s.sum()), 3),
                    "row_col_centre": [int(ys.mean()), int(xs.mean())],
                    "bsi2018_median": round(float(np.median(a["bsi_before"][sv])), 4),
                    "bsi2025_median": round(float(np.median(a["bsi_after"][sv])), 4),
                    "median_raw": round(float(np.median(raw[sv])), 4),
                    "median_centred": round(float(np.median(cen[sv])), 4),
                    "share_centred_gt_t_run": round(float((cen[sv] > t_run).mean()), 3),
                    "share_cv_gt_ctrl_p99": round(float((cvm[sv] > cv99).mean()), 3),
                    "cos2018_mining_share": round(float(mine18[s].mean()), 3)})
    R["mining_blobs_ge_2ha"] = sorted(per, key=lambda r: -r["area_ha"])
    res[case] = R
    np.savez_compressed(d_dir / f"{case}_derived.npz", raw=raw.astype("float32"), cen=cen.astype("float32"),
                        valid=valid, mine25=mine25, mine18=mine18, cvm=cvm.astype("float32"))
json.dump(res, open(out, "w"), indent=1)
print(json.dumps(res, indent=1)[:200])
