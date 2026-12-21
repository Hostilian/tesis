"""T03: alternative spectral indices vs NDVI, Alqueva pair, same control_p99 rule."""
import json, sys, time, csv, math, platform, subprocess
from pathlib import Path
import numpy as np
REPO = Path(sys.argv[1]); OUT = Path(sys.argv[2])
sys.path.insert(0, str(REPO))
from pipeline.src import case_study as cs

t0 = time.time()
cfg = json.loads((REPO/"pipeline/case_studies/alqueva_olive.json").read_text())
man = json.loads((REPO/"docs/case-study/data/alqueva_olive/manifest.json").read_text())
meta = {i["id"]: i for i in man["inputs"]}
ids = {"before": cfg["before_item"], "after": cfg["after_item"], "cb": cfg["control_before_item"], "ca": cfg["control_after_item"]}
grid = cs.reference_grid(meta[ids["before"]], cfg["bbox"])
print("grid", grid.as_dict(), flush=True)
cache = {}
def load(iid):
    if iid in cache: return cache[iid]
    m = meta[iid]; bands = {}
    for k in ("blue", "green", "red", "nir", "swir16"):
        a = m["assets"][k]
        bands[k] = cs.to_reflectance(cs.read_band(a, grid, "nearest"), a["scale"], a["offset"], a.get("nodata", 0))
    scl = cs.read_band(m["assets"]["scl"], grid, "nearest")
    valid = cs.scl_valid_mask(scl, cfg["valid_scl"])
    for arr in bands.values(): valid &= np.isfinite(arr)
    cache[iid] = (bands, scl, valid); print("loaded", iid, round(time.time()-t0,1), flush=True)
    return cache[iid]

def savi(b, L=0.5):
    nir, red = b["nir"], b["red"]; den = nir + red + L
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(np.abs(den) > 1e-6, (1+L)*(nir-red)/den, np.nan).astype("float32")
IDX = {
 "ndvi": ("(B08 - B04) / (B08 + B04)", lambda b: cs.compute_index("ndvi", b)),
 "evi":  ("2.5 (B08 - B04) / (B08 + 6 B04 - 7.5 B02 + 1)  [Huete et al. 2002; repo compute_index]", lambda b: cs.compute_index("evi", b)),
 "savi": ("1.5 (B08 - B04) / (B08 + B04 + 0.5)  [Huete 1988, L = 0.5]", savi),
 "ndwi": ("(B03 - B08) / (B03 + B08)  [McFeeters 1996]", lambda b: cs.normalized_difference(b["green"], b["nir"])),
 "ndmi": ("(B08 - B11) / (B08 + B11)  [Gao 1996 form; B11 20 m nearest-resampled; repo compute_index]", lambda b: cs.compute_index("ndmi", b)),
 "bsi":  ("((B11 + B04) - (B08 + B02)) / ((B11 + B04) + (B08 + B02))  [repo compute_index]", lambda b: cs.compute_index("bsi", b)),
}
# direction: +1 if an index increase means "greener" like NDVI, -1 if it means less vegetation
SIGN = {"ndvi": 1, "evi": 1, "savi": 1, "ndmi": 1, "ndwi": -1, "bsi": -1}
B, A, CB, CA = (load(ids[k]) for k in ("before", "after", "cb", "ca"))
px_area = grid.pixel_size**2; min_px = max(1, math.ceil(cfg["min_patch_ha"]*1e4/px_area))
water_either = (B[1] == 6) | (A[1] == 6)
res = {}
for name, (formula, f) in IDX.items():
    ib, ia, icb, ica = f(B[0]), f(A[0]), f(CB[0]), f(CA[0])
    vb = B[2] & np.isfinite(ib); va = A[2] & np.isfinite(ia)
    delta, joint = cs.difference(ib, ia, vb, va)
    ctrl, cjoint = cs.difference(icb, ica, CB[2] & np.isfinite(icb), CA[2] & np.isfinite(ica))
    p99 = float(np.percentile(np.abs(ctrl[cjoint]), 99))
    grid_t = list(cfg["thresholds"]); note = "config grid"
    try:
        thr, reason = cs.resolve_threshold("control_p99", grid_t, ctrl)
    except ValueError:
        grid_t = sorted(set(grid_t + [round(0.05*k, 2) for k in range(1, 41)])); note = "config grid extended to 0.05..2.00 step 0.05 (p99 above config grid)"
        thr, reason = cs.resolve_threshold("control_p99", grid_t, ctrl)
    inc, dec = cs.flag_changes(delta, thr)
    water_flag = int(((inc | dec) & water_either).sum())
    inc &= ~water_either; dec &= ~water_either
    inc_k, dec_k = cs.keep_patches_ge(inc, min_px), cs.keep_patches_ge(dec, min_px)
    ctrl_share = float((np.abs(ctrl[cjoint]) > thr).mean())
    ie, de = cs.flag_changes(delta, p99); ie &= ~water_either; de &= ~water_either
    ie, de = cs.keep_patches_ge(ie, min_px), cs.keep_patches_ge(de, min_px)
    res[name] = dict(formula=formula, delta=delta, joint=joint, inc=inc_k, dec=dec_k, thr=thr, reason=reason, note=note, p99=p99,
        valid_before=int(vb.sum()), valid_after=int(va.sum()), joint_valid=int(joint.sum()), control_joint_valid=int(cjoint.sum()),
        inc_e=ie, dec_e=de, inc_raw=int(inc.sum()), dec_raw=int(dec.sum()), water_flagged=water_flag, ctrl_share=ctrl_share)
    print(name, thr, int(inc_k.sum()), int(dec_k.sum()), flush=True)

def kappa(x, y):
    """Cohen's kappa for two label arrays (any number of classes)."""
    labs = np.union1d(np.unique(x), np.unique(y)); n = x.size
    po = float((x == y).mean())
    pe = sum(float((x == l).mean()) * float((y == l).mean()) for l in labs)
    return (po - pe) / (1 - pe) if pe < 1 else float("nan"), po, n

ref = res["ndvi"]
rows = []
for name, r in res.items():
    jj = r["joint"] & ref["joint"]
    chg_i = (r["inc"] | r["dec"])[jj]; chg_n = (ref["inc"] | ref["dec"])[jj]
    k_bin, po_bin, n = kappa(chg_i.astype(np.int8), chg_n.astype(np.int8))
    # 3-class, index direction aligned to NDVI (greener = +1)
    gi = np.zeros(jj.sum(), np.int8); s = SIGN[name]
    gi[(r["inc"] if s > 0 else r["dec"])[jj]] = 1; gi[(r["dec"] if s > 0 else r["inc"])[jj]] = -1
    gn = np.zeros(jj.sum(), np.int8); gn[ref["inc"][jj]] = 1; gn[ref["dec"][jj]] = -1
    k3, po3, _ = kappa(gi, gn)
    flagged = int((r["inc"] | r["dec"])[r["joint"]].sum())
    ke, _, _ = kappa((r["inc_e"] | r["dec_e"])[jj].astype(np.int8), ((ref["inc_e"] | ref["dec_e"])[jj]).astype(np.int8))
    greener = r["inc"] if s > 0 else r["dec"]
    rows.append(dict(index=name, formula=r["formula"],
        threshold=r["thr"], control_abs_delta_p99=round(r["p99"], 4), threshold_grid=r["note"],
        valid_pixels_before=r["valid_before"], valid_pixels_after=r["valid_after"], joint_valid_pixels=r["joint_valid"],
        flagged_share=round(flagged / r["joint_valid"], 6),
        increase_ha=round(int(r["inc"].sum())*px_area/1e4, 2), decrease_ha=round(int(r["dec"].sum())*px_area/1e4, 2),
        greener_direction_ha=round(int(greener.sum())*px_area/1e4, 2),
        control_flagged_share=round(r["ctrl_share"], 6),
        kappa_vs_ndvi_change=round(k_bin, 4), kappa_vs_ndvi_3class_aligned=round(k3, 4),
        agreement_vs_ndvi=round(po_bin, 6), kappa_joint_valid_pixels=n, water_pixels_flagged_before_exclusion=r["water_flagged"],
        exactp99_flagged_share=round(int((r["inc_e"] | r["dec_e"])[r["joint"]].sum())/r["joint_valid"], 6),
        exactp99_increase_ha=round(int(r["inc_e"].sum())*px_area/1e4, 2), exactp99_decrease_ha=round(int(r["dec_e"].sum())*px_area/1e4, 2),
        exactp99_kappa_vs_ndvi_exactp99_change=round(ke, 4)))
OUT.mkdir(parents=True, exist_ok=True)
with open(OUT/"T03_indices.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)
import rasterio
info = dict(commit=subprocess.check_output(["git","-C",str(REPO),"rev-parse","HEAD"]).decode().strip(),
    python=platform.python_version(), numpy=np.__version__, rasterio=rasterio.__version__, gdal=rasterio.__gdal_version__,
    runtime_s=round(time.time()-t0, 1), grid=grid.as_dict(), min_patch_pixels=min_px,
    items=ids, hrefs={k: meta[v]["assets"]["red"]["href"] for k, v in ids.items()},
    reasons={n: r["reason"] for n, r in res.items()}, rows=rows)
(OUT/"T03_run.json").write_text(json.dumps(info, indent=2) + "\n")
np.savez_compressed(OUT/"ndvi_mask.npz", inc=ref["inc"], dec=ref["dec"], joint=ref["joint"], transform=np.array(list(grid.transform)[:6]), crs=str(grid.crs))
print(json.dumps(rows, indent=1))
