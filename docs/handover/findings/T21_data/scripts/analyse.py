"""T21: why Landsat BSI change at Neves-Corvo points the other way from Sentinel-2. Tests each cause separately."""
import json, sys
from pathlib import Path
import numpy as np
REPO = Path(sys.argv[1]); D = Path(sys.argv[2])
sys.path.insert(0, str(REPO))
from pipeline.src import case_study as cs
from pipeline.src import landsat_check as lc
import rasterio
from rasterio.warp import reproject, Resampling, transform_geom
from rasterio.features import rasterize
from affine import Affine

T = 0.05
CASE = REPO/"docs/case-study/data/neves_corvo_mine"
cfg = json.loads((REPO/"pipeline/case_studies/neves_corvo_mine.json").read_text())
B, A, C = cfg["before_item"], cfg["after_item"], cfg["control_before_item"]
info = json.loads((D/"fetch_info.json").read_text())
s2 = np.load(D/"s2.npz"); L = np.load(D/"landsat.npz")
out = {}

def counts(d, t=T, px_ha=None):
    d = d[np.isfinite(d)]
    r = {"n": int(d.size), "median": float(np.median(d)), "mean": float(d.mean()),
         "increase_px": int((d >= t).sum()), "decrease_px": int((d <= -t).sum())}
    if px_ha:
        r["increase_ha_unfiltered"] = round(r["increase_px"] * px_ha, 2)
        r["decrease_ha_unfiltered"] = round(r["decrease_px"] * px_ha, 2)
    return r

def patch_ha(d, t=T):
    m = np.isfinite(d)
    inc = cs.patch_statistics(m & (np.nan_to_num(d) >= t), 100.0, 1.0)["area_ge_min_ha"]
    dec = cs.patch_statistics(m & (np.nan_to_num(d) <= -t), 100.0, 1.0)["area_ge_min_ha"]
    return {"increase_ha_patches_ge_1ha": round(inc, 2), "decrease_ha_patches_ge_1ha": round(dec, 2)}

# ---------- Sentinel-2 (10 m, repo loader) ----------
dS, jS = cs.difference(s2[f"{B}__bsi"], s2[f"{A}__bsi"], s2[f"{B}__valid"], s2[f"{A}__valid"])
dC, jC = cs.difference(s2[f"{C}__bsi"], s2[f"{A}__bsi"], s2[f"{C}__valid"], s2[f"{A}__valid"])
medS = float(np.nanmedian(dS))
out["s2_reproduce"] = {"joint_valid": int(jS.sum()), "raw_median_delta": medS,
                       "published_raw_median_delta": -0.054017648100852966,
                       "centred": {**counts(dS - np.float32(medS)), **patch_ha(dS - np.float32(medS))},
                       "published_centred": {"increase_px": 51844, "decrease_px": 49755, "increase_ha": 326.99, "decrease_ha": 284.22}}
out["s2_control_pair_raw_median"] = float(np.nanmedian(dC))

# ---------- Landsat (30 m, repo functions) ----------
def lband(name, key): return lc.to_reflectance(L[f"{name}__{key}"])
def lbsi(name): return lc.bsi(lband(name, "red"), lband(name, "nir08"), lband(name, "swir16"), lband(name, "blue"))
qb, qa = L["before__qa_pixel"], L["after__qa_pixel"]
bL, aL = lbsi("before"), lbsi("after")
vL = lc.clear_mask(qb) & lc.clear_mask(qa) & np.isfinite(bL) & np.isfinite(aL)
dL = np.where(vL, aL - bL, np.nan)
medL = float(np.nanmedian(dL))
out["landsat_reproduce"] = counts(dL, px_ha=0.09)
out["landsat_reproduce"]["published"] = {"n": 51912, "median": -0.05473679193278708, "increase_px": 1604, "decrease_px": 28995}

# ---------- Test 1: centring ----------
out["test1_centring"] = {
    "landsat_median_centred": counts(dL - medL, px_ha=0.09),
    "s2_uncentred": {**counts(dS, px_ha=0.01), **patch_ha(dS)},
    "s2_centred": {**counts(dS - medS, px_ha=0.01), **patch_ha(dS - np.float32(medS))},
    "landsat_uncentred": counts(dL, px_ha=0.09),
    "raw_median_gap_landsat_minus_s2": medL - medS,
}

# ---------- common 30 m grid (Landsat grid) ----------
trL = Affine(*info["landsat"]["before"]["transform"]); trS = Affine(*info["s2_grid"]["transform"])
crs = "EPSG:32629"
def to30(arr, how=Resampling.average):
    dst = np.full(dL.shape, np.nan, dtype="float32")
    reproject(arr.astype("float32"), dst, src_transform=trS, src_crs=crs, dst_transform=trL, dst_crs=crs,
              src_nodata=np.nan, dst_nodata=np.nan, resampling=how)
    return dst
cover = to30(np.where(jS, 1.0, 0.0).astype("float32"))           # share of joint-valid S2 px in each 30 m cell
cellS = to30(np.where(np.isfinite(s2[f"{B}__bsi"]), 1.0, 0.0).astype("float32"))
waterS = ((s2[f"{B}__scl"] == 6) | (s2[f"{A}__scl"] == 6)).astype("float32")
water30 = to30(waterS)
dS30 = to30(dS)  # NaN-aware average of 10 m delta (pixels fully inside AOI grid)
bS30, aS30 = to30(np.where(s2[f"{B}__valid"], s2[f"{B}__bsi"], np.nan)), to30(np.where(s2[f"{A}__valid"], s2[f"{A}__bsi"], np.nan))
inside = cellS >= 0.999           # 30 m cell fully covered by the S2 AOI grid
common = inside & vL & (cover >= 0.999) & np.isfinite(dS30)
out["common_grid"] = {"landsat_px": int(vL.sum()), "cells_fully_inside_s2_grid": int(inside.sum()), "common_px": int(common.sum())}

# ---------- Test 2: bands, scale, resolution ----------
# 2a S2 with B8A (nir08, 865 nm, closest to OLI B5) instead of B08
def s2bsi(i, nir_key):
    b = {k: s2[f"{i}__{k}"] for k in ("blue", "red", "swir16")}; b["nir"] = s2[f"{i}__{nir_key}"]
    return cs.compute_index("bsi", b)
vB8A_b = s2[f"{B}__valid"] & np.isfinite(s2[f"{B}__nir08"]); vB8A_a = s2[f"{A}__valid"] & np.isfinite(s2[f"{A}__nir08"])
dS8A, _ = cs.difference(s2bsi(B, "nir08"), s2bsi(A, "nir08"), vB8A_b, vB8A_a)
# 2b per-date levels on the common grid, and Landsat ~ S2 fit
def fit(x, y):
    m = np.isfinite(x) & np.isfinite(y); x, y = x[m], y[m]
    s, i = np.polyfit(x, y, 1); return {"slope": float(s), "intercept": float(i), "r": float(np.corrcoef(x, y)[0, 1]), "n": int(m.sum())}
c = common
out["test2_bands_scale"] = {
    "s2_offsets_applied": {k: v["offsets"] for k, v in info["s2"].items()},
    "s2_processing_baselines": {k: v["processing_baseline"] for k, v in info["s2"].items()},
    "s2_B8A_raw_median_delta": float(np.nanmedian(dS8A)),
    "s2_B8A_uncentred": counts(dS8A),
    "s2_B8A_centred": counts(dS8A - np.nanmedian(dS8A)),
    "level_2018": {"s2_median": float(np.median(bS30[c])), "landsat_median": float(np.median(bL[c])), "fit_landsat_on_s2": fit(bS30[c], bL[c])},
    "level_2025": {"s2_median": float(np.median(aS30[c])), "landsat_median": float(np.median(aL[c])), "fit_landsat_on_s2": fit(aS30[c], aL[c])},
    "delta_fit_landsat_on_s2_30m": fit(dS30[c], dL[c]),
    "s2_delta_at_30m": {"uncentred": counts(dS30[c]), "centred": counts(dS30[c] - np.median(dS30[c]))},
    "landsat_on_common": {"uncentred": counts(dL[c]), "centred": counts(dL[c] - np.median(dL[c]))},
}
# reflectance level per band (common grid, medians) - scale sanity check
bandmap = {"blue": "blue", "red": "red", "nir": "nir08", "swir16": "swir16"}
lev = {}
for tag, i, n in (("2018", B, "before"), ("2025", A, "after")):
    for k, lk in bandmap.items():
        sv = to30(np.where(s2[f"{i}__valid"], s2[f"{i}__{k}"], np.nan))
        lv = lband(n, lk)
        lev[f"{tag}_{k}"] = {"s2": float(np.nanmedian(sv[c])), "landsat": float(np.nanmedian(lv[c]))}
out["test2_bands_scale"]["band_medians_common_grid"] = lev

# ---------- Test 3: masking ----------
noWater = c & (water30 == 0)
qa_water = (((qb >> 7) & 1) | ((qa >> 7) & 1)).astype(bool)
out["test3_masking"] = {
    "landsat_all_clear": counts(dL),
    "landsat_on_s2_joint_valid_cells": counts(dL[c]),
    "landsat_on_s2_joint_valid_no_water": counts(dL[noWater]),
    "landsat_no_qa_water": counts(dL[vL & ~qa_water]),
    "s2_30m_no_water": counts(dS30[noWater]),
    "s2_10m_no_water": counts(np.where(waterS > 0, np.nan, dS)),
    "landsat_clear_fraction": float(vL.mean()),
    "s2_joint_valid_fraction": float(jS.mean()),
}
for k in ("landsat_on_s2_joint_valid_no_water", "s2_30m_no_water"):
    pass
dLc = dL[noWater] - np.median(dL[noWater]); dSc = dS30[noWater] - np.median(dS30[noWater])
out["test3_masking"]["landsat_no_water_centred"] = counts(dLc + 0)
out["test3_masking"]["s2_30m_no_water_centred"] = counts(dSc + 0)

# ---------- Test 4: real differences (both centred, common grid) ----------
Lc = dL - np.median(dL[c]); Sc = dS30 - np.median(dS30[c])
def flags(x): return np.where(x >= T, 1, np.where(x <= -T, -1, 0))
fL, fS = flags(Lc[c]), flags(Sc[c])
xt = {f"s2_{a}_landsat_{b}": int(((fS == ia) & (fL == ib)).sum())
      for a, ia in (("inc", 1), ("none", 0), ("dec", -1)) for b, ib in (("inc", 1), ("none", 0), ("dec", -1))}
# COS classes on the 30 m grid
def cos_mask(fname, field, pred):
    g = json.loads((CASE/fname).read_text())
    shapes = [(transform_geom("EPSG:4326", crs, f["geometry"]), 1) for f in g["features"] if pred(str(f["properties"][field]))]
    return rasterize(shapes, out_shape=dL.shape, transform=trL, fill=0, all_touched=False).astype(bool) if shapes else np.zeros(dL.shape, bool)
mine25 = cos_mask("reference_cos2025v1.geojson", "cos25v1_n4_c", lambda s: s.startswith("1.6"))
mine18 = cos_mask("reference_cos2018v4.geojson", "cos18v4_n4_c", lambda s: s.startswith("1.6"))
water25 = cos_mask("reference_cos2025v1.geojson", "cos25v1_n4_c", lambda s: s.startswith("5"))
art = cos_mask("reference_cos2025v1.geojson", "cos25v1_n4_c", lambda s: s.startswith("1"))
stable_open = c & ~art & ~water25
def cls(m):
    m = m & c
    return {"cells": int(m.sum()),
            "landsat_raw_median": float(np.median(dL[m])), "s2_raw_median": float(np.median(dS30[m])),
            "landsat_centred_median": float(np.median(Lc[m])), "s2_centred_median": float(np.median(Sc[m])),
            "landsat_centred_inc_share": float((Lc[m] >= T).mean()), "landsat_centred_dec_share": float((Lc[m] <= -T).mean()),
            "s2_centred_inc_share": float((Sc[m] >= T).mean()), "s2_centred_dec_share": float((Sc[m] <= -T).mean())}
out["test4_real"] = {
    "pearson_r_raw_delta": float(np.corrcoef(dL[c], dS30[c])[0, 1]),
    "spearman_rho_raw_delta": float(np.corrcoef(np.argsort(np.argsort(dL[c])), np.argsort(np.argsort(dS30[c])))[0, 1]),
    "median_landsat_minus_s2_delta": float(np.median(dL[c] - dS30[c])),
    "sign_agreement_centred_all": float((np.sign(Lc[c]) == np.sign(Sc[c])).mean()),
    "flag_crosstab_centred_t005": xt,
    "agreement_on_s2_flagged": {
        "s2_inc_landsat_inc_share": xt["s2_inc_landsat_inc"] / max(1, sum(v for k, v in xt.items() if k.startswith("s2_inc"))),
        "s2_dec_landsat_dec_share": xt["s2_dec_landsat_dec"] / max(1, sum(v for k, v in xt.items() if k.startswith("s2_dec")))},
    "cos2025_mining_1_6": cls(mine25),
    "new_mining_not_1_6_in_2018": cls(mine25 & ~mine18),
    "cos2025_water_5": cls(water25),
    "open_land_not_artificial_not_water": cls(stable_open),
}
(D/"T21_results.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
