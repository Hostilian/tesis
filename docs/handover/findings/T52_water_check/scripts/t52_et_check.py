"""T52: independent check of the T46 irrigation-water estimate with open satellite ET.

Source: MODIS MOD16A3GF / MYD16A3GF yearly ET (500 m, Terra + Aqua), 2018 and 2025,
read as clipped GeoTIFFs from the Planetary Computer Data API (crop endpoint).
Masks: T45 frozen LightGBM M1 (alq_M1_lgbm_F1, box2_M1_lgbm_F1) and the T46 pixel
classes (inc, dec, cchg, green18). Run with -I.
"""
import json, sys
from pathlib import Path
import numpy as np
import rasterio
from pyproj import Transformer

HO = Path(sys.argv[1])            # sentinel-handover folder (read-only)
CROPS = Path(sys.argv[2])         # folder with <case>_<PRODUCT><YEAR>.tif
OUT = Path(sys.argv[3])
OUT.mkdir(parents=True, exist_ok=True)
RNG = np.random.default_rng(52)
NBOOT = 2000
MIN_PX = 100                      # 10 m pixels per MODIS-scale cell, to drop cells cut by the box edge
CASES = {
    "alqueva_olive": dict(mask="alq_M1_lgbm_F1", pix="T46_data/T46_alqueva_olive_pixels.npz",
                          bbox=(-8.042, 37.907, -7.928, 37.997), crop="alq"),
    "alentejo_box2": dict(mask="box2_M1_lgbm_F1", pix="T46_data/T46_alentejo_box2_pixels.npz",
                          bbox=(-8.384, 37.907, -8.270, 37.997), crop="box2"),
}
M1_NETNEW_HA = {"alqueva_olive": 1960.12, "alentejo_box2": 1167.10}   # T46_M1_area_split.json
EDIA_NETNEW_HM3 = {"alqueva_olive": 9.7, "alentejo_box2": 6.1}         # T46 section 12
TILE_X0, TILE_Y0 = 499980.0, 4300020.0                                  # S2 tile 29SNC origin, 10 m
to_utm = Transformer.from_crs(4326, 32629, always_xy=True)
to_ll = Transformer.from_crs(32629, 4326, always_xy=True)


def read_crop(path):
    with rasterio.open(path) as r:
        a = r.read(1).astype(float)
        t = r.transform
        left, top, rx, ry = t.c, t.f, t.a, -t.e
    a[(a > 15000) | (a < 0)] = np.nan          # fill / invalid
    return a * 0.1, left, top, rx, ry            # mm/yr (MOD16 scale 0.1)


def ll_to_cell(lon, lat, left, top, rx, ry):
    return np.floor((lon - left) / rx).astype(int), np.floor((top - lat) / ry).astype(int)


def case_grid(case):
    cfg = CASES[case]
    lon0, lat0, lon1, lat1 = cfg["bbox"]
    xmin, ymax = to_utm.transform(lon0, lat1)
    xmax, ymin = to_utm.transform(lon1, lat0)
    return xmin, ymax, xmax, ymin


def run_case(case):
    cfg = CASES[case]
    Z = np.load(HO / "T45_data" / "T45_masks.npz")
    P = np.load(HO / cfg["pix"])
    M1 = Z[cfg["mask"]]
    inc, dec, cchg, green18 = P["inc"], P["dec"], P["cchg"], P["green18"]
    H, W = M1.shape
    xmin, ymax, xmax, ymin = case_grid(case)
    col0 = int(round((xmin - TILE_X0) / 10.0))
    row0 = int(round((TILE_Y0 - ymax) / 10.0))
    # 10 m pixel centres in UTM, then lon/lat
    cc, rr = np.meshgrid(np.arange(W), np.arange(H))
    x = TILE_X0 + (col0 + cc + 0.5) * 10.0
    y = TILE_Y0 - (row0 + rr + 0.5) * 10.0
    lon, lat = to_ll.transform(x, y)
    info = dict(case=case, shape=[H, W], utm_window_m=[round(xmax - xmin), round(ymax - ymin)],
                col0=col0, row0=row0)

    # class masks at 10 m
    new = M1 & (cchg == 0) & ~green18                                # M1 new orchard on land dry in Aug 2018
    new_all = M1 & (cchg == 0)
    stable = (cchg == 1)                                             # orchard already present in 2018
    unch = (~M1) & (~inc) & (~dec) & (cchg == 3)                     # no change flag and no permanent crop either year
    info["px_new_dry2018"] = int(new.sum())
    info["px_unchanged"] = int(unch.sum())

    res = {}
    cells_all = None
    for prod in ["MOD", "MYD"]:
        for yr in [2018, 2025]:
            f = CROPS / f"{cfg['crop']}_{prod}{yr}.tif"
            et, left, top, rx, ry = read_crop(f)
            res.setdefault("grid", (et.shape, left, top, rx, ry))
            res[(prod, yr)] = et
    et_shape, left, top, rx, ry = res.pop("grid")
    ci, ri = ll_to_cell(lon.ravel(), lat.ravel(), left, top, rx, ry)
    ok = (ci >= 0) & (ci < et_shape[1]) & (ri >= 0) & (ri < et_shape[0])
    cell_id = np.where(ok, ri * et_shape[1] + ci, -1)
    cell_id = cell_id.ravel()
    n = np.bincount(cell_id[cell_id >= 0], minlength=et_shape[0] * et_shape[1])
    def frac(mask2d):
        return np.bincount(cell_id[cell_id >= 0], weights=mask2d.ravel()[cell_id >= 0].astype(float),
                           minlength=et_shape[0] * et_shape[1]) / np.maximum(n, 1)
    f_new, f_all, f_stable, f_unch = frac(new), frac(new_all), frac(stable), frac(unch)
    valid = n >= MIN_PX
    info["cells_valid"] = int(valid.sum())

    rows = []
    for prod in ["MOD", "MYD"]:
        e18 = res[(prod, 2018)].ravel()
        e25 = res[(prod, 2025)].ravel()
        d = e25 - e18
        keep = valid & np.isfinite(d)
        # cells that are pure dry land or pure unchanged land, for a plain two-group contrast
        g_new = keep & (f_new >= 0.6)
        g_unch = keep & (f_unch >= 0.9) & (f_new == 0)
        # water-trim: drop unchanged cells above the 95th percentile of their own 2018 ET (reservoir not masked)
        thr = np.nanpercentile(e18[g_unch], 95) if g_unch.any() else np.nan
        g_unch_trim = g_unch & (e18 <= thr)
        def stat(g):
            return float(np.nanmean(d[g])) if g.any() else float("nan")
        contrast = stat(g_new) - stat(g_unch_trim)
        # regression: d = a + b*f_new + c*f_stable, over all valid cells, to get ET change for a fully converted cell
        X = np.column_stack([np.ones(keep.sum()), f_new[keep], f_stable[keep]])
        y = d[keep]
        beta = np.linalg.lstsq(X, y, rcond=None)[0]
        # block-free bootstrap over cells (cells are spatially adjacent, so this is optimistic)
        idx_new = np.where(g_new)[0]; idx_un = np.where(g_unch_trim)[0]
        boots = []
        for _ in range(NBOOT):
            a = RNG.choice(idx_new, idx_new.size); b = RNG.choice(idx_un, idx_un.size)
            boots.append(d[a].mean() - d[b].mean())
        bl, bh = np.percentile(boots, [2.5, 97.5])
        # regression bootstrap
        kidx = np.where(keep)[0]
        rb = []
        for _ in range(NBOOT):
            s = RNG.choice(kidx.size, kidx.size)
            Xs = X[s]; ys = y[s]
            rb.append(np.linalg.lstsq(Xs, ys, rcond=None)[0][1])
        rl, rh = np.percentile(rb, [2.5, 97.5])
        rows.append(dict(
            product=prod,
            e2018_new_mm=round(stat(g_new) if False else float(np.nanmean(e18[g_new])), 1),
            e2018_unch_mm=round(float(np.nanmean(e18[g_unch_trim])), 1),
            e2025_new_mm=round(float(np.nanmean(e25[g_new])), 1),
            e2025_unch_mm=round(float(np.nanmean(e25[g_unch_trim])), 1),
            n_cells_new=int(g_new.sum()), n_cells_unch=int(g_unch_trim.sum()),
            d_new_mm=round(stat(g_new), 1), d_unch_mm=round(stat(g_unch_trim), 1),
            contrast_mm=round(contrast, 1), contrast_ci95=[round(bl, 1), round(bh, 1)],
            contrast_m3_per_ha=round(contrast * 10, 0),
            contrast_ci95_m3_per_ha=[round(bl * 10, 0), round(bh * 10, 0)],
            regression_b_mm_per_full_cell=round(float(beta[1]), 1),
            regression_b_ci95_mm=[round(rl, 1), round(rh, 1)],
            regression_b_m3_per_ha=round(float(beta[1]) * 10, 0),
            regression_b_ci95_m3_per_ha=[round(rl * 10, 0), round(rh * 10, 0)],
            regression_a_mm=round(float(beta[0]), 1),
        ))
        cells_all = dict(e18=e18, e25=e25, d=d, f_new=f_new, f_unch=f_unch, f_stable=f_stable, valid=valid)

    # Implied volume if the cell contrast applied to the whole M1 net-new area (context only)
    for r in rows:
        ha = M1_NETNEW_HA[case]
        r["implied_hm3_contrast_on_M1_netnew_area"] = round(r["contrast_m3_per_ha"] * ha / 1e6, 2)
        r["implied_hm3_regression_on_M1_netnew_area"] = round(r["regression_b_m3_per_ha"] * ha / 1e6, 2)
    out = dict(case=case, info=info, rows=rows,
               edia_netnew_hm3=EDIA_NETNEW_HM3[case], m1_netnew_ha=M1_NETNEW_HA[case])
    # save cell table
    import csv
    with open(OUT / f"T52_{case}_cells.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["cell_row", "cell_col", "px", "f_new_dry2018", "f_unchanged", "f_stable_perm",
                    "MOD_ET2018", "MOD_ET2025", "MYD_ET2018", "MYD_ET2025"])
        nrow, ncol = et_shape
        for k in np.where(valid)[0]:
            w.writerow([k // ncol, k % ncol, int(n[k]), round(float(f_new[k]), 3),
                        round(float(f_unch[k]), 3), round(float(f_stable[k]), 3),
                        round(float(res[("MOD", 2018)].ravel()[k]), 1), round(float(res[("MOD", 2025)].ravel()[k]), 1),
                        round(float(res[("MYD", 2018)].ravel()[k]), 1), round(float(res[("MYD", 2025)].ravel()[k]), 1)])
    return out


results = {c: run_case(c) for c in CASES}
(OUT / "T52_et_check.json").write_text(json.dumps(results, indent=2, default=float))
for c, r in results.items():
    print(c, json.dumps(r["info"]))
    for row in r["rows"]:
        print(" ", {k: row[k] for k in ["product", "n_cells_new", "n_cells_unch", "e2018_new_mm", "e2018_unch_mm",
                                        "e2025_new_mm", "e2025_unch_mm", "contrast_mm", "contrast_ci95",
                                        "regression_b_mm_per_full_cell", "regression_b_ci95_mm",
                                        "regression_b_m3_per_ha", "implied_hm3_regression_on_M1_netnew_area"]})
