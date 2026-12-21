"""T16: area-adjusted accuracy and area estimates from the filled labelling sheet.

Stratified estimators of Olofsson et al. (2014, RSE 148:42-57, eqs. 2-11).
Every quantity is written as a ratio of two stratified totals and its variance
uses the general ratio-estimator formula for stratified random sampling
(Stehman 2014, RSE 35:4923-4939, eq. 27), which reproduces Olofsson's
equations exactly when strata = map classes. Normal 95 % CIs (+-1.96 SE).

Usage:
    python T16_estimate.py <T16_labelling_sheet.csv (filled)> <T16_sample_points.geojson>
                           <T16_design.json> [--out T16_estimates.json] [--fpc]
                           [--allow-missing]
    python T16_estimate.py --selftest     # Olofsson 2014 worked example

ref_class must be one of: increase, decrease, no_change.
Blank labels stop the run unless --allow-missing is given; dropping points
that are hard to label can bias the estimates, so report how many were dropped.
"""
import argparse, csv, json, sys
import numpy as np

CLASSES = ["increase", "decrease", "no_change"]
Z = 1.96


def ratio(y, x, h, N, fpc=False):
    """Stratified ratio R = Y/X with SE. y, x per sample unit; h stratum index; N stratum sizes."""
    y, x, h = map(np.asarray, (y, x, h))
    Y = sum(N[k] * y[h == k].mean() for k in range(len(N)))
    X = sum(N[k] * x[h == k].mean() for k in range(len(N)))
    R = Y / X if X > 0 else float("nan")
    v = 0.0
    for k, Nk in enumerate(N):
        yk, xk = y[h == k].astype(float), x[h == k].astype(float); nk = len(yk)
        if nk < 2:
            raise ValueError(f"stratum {k} has fewer than 2 labelled points")
        syy = yk.var(ddof=1); sxx = xk.var(ddof=1); sxy = np.cov(yk, xk, ddof=1)[0, 1]
        f = (1 - nk / Nk) if fpc else 1.0
        v += Nk**2 * f * (syy + R**2 * sxx - 2 * R * sxy) / nk
    se = np.sqrt(max(v, 0.0)) / X if X > 0 else float("nan")
    return float(R), float(se)


def estimate(map_idx, ref_idx, N, classes, pixel_area, fpc=False):
    map_idx, ref_idx = np.asarray(map_idx), np.asarray(ref_idx)
    N = [float(v) for v in N]; Ntot = sum(N); K = len(classes)
    one = np.ones(len(map_idx))
    counts = np.zeros((K, K), int)
    for i, j in zip(map_idx, ref_idx):
        counts[i, j] += 1
    res = {"classes": classes, "sample_counts_rows_map_cols_ref": counts.tolist(),
           "n_per_stratum": counts.sum(1).tolist(), "N_per_stratum": N,
           "total_area": Ntot * pixel_area}
    agree = (map_idx == ref_idx).astype(float)
    oa, se = ratio(agree, one, map_idx, N, fpc)
    res["overall_accuracy"] = {"est": oa, "se": se, "ci95": [oa - Z * se, oa + Z * se]}
    p = np.zeros((K, K))
    for i in range(K):
        for j in range(K):
            p[i, j] = N[i] / Ntot * counts[i, j] / counts[i].sum()
    res["estimated_area_proportions_rows_map_cols_ref"] = p.tolist()
    res["per_class"] = {}
    for k, c in enumerate(classes):
        is_ref = (ref_idx == k).astype(float); is_map = (map_idx == k).astype(float)
        prop, se_p = ratio(is_ref, one, map_idx, N, fpc)
        ua, se_ua = ratio(is_ref * is_map, is_map, map_idx, N, fpc)
        pa, se_pa = ratio(is_ref * is_map, is_ref, map_idx, N, fpc)
        A = prop * Ntot * pixel_area; seA = se_p * Ntot * pixel_area
        res["per_class"][c] = {
            "mapped_area": N[k] * pixel_area,
            "area_proportion": {"est": prop, "se": se_p},
            "area": {"est": A, "se": seA, "ci95": [A - Z * seA, A + Z * seA]},
            "users_accuracy": {"est": ua, "se": se_ua, "ci95": [ua - Z * se_ua, ua + Z * se_ua]},
            "producers_accuracy": {"est": pa, "se": se_pa, "ci95": [pa - Z * se_pa, pa + Z * se_pa]},
        }
    return res


def selftest():
    # Olofsson et al. 2014, section 5 / Tables 8-9 (rows = map, cols = reference)
    counts = np.array([[66, 0, 5, 4], [0, 55, 8, 12], [1, 0, 153, 11], [2, 1, 9, 313]])
    N = [200000, 150000, 3200000, 6450000]
    m, r = [], []
    for i in range(4):
        for j in range(4):
            m += [i] * counts[i, j]; r += [j] * counts[i, j]
    res = estimate(m, r, N, ["defor", "gain", "stable_forest", "stable_nonforest"], 0.09)
    pc = res["per_class"]
    rows = [("OA", res["overall_accuracy"]["est"], 0.95)]
    for c, ua, pa in [("defor", .88, .75), ("gain", .73, .85), ("stable_forest", .93, .93),
                      ("stable_nonforest", .96, .96)]:
        rows += [(f"UA {c}", pc[c]["users_accuracy"]["est"], ua),
                 (f"PA {c}", pc[c]["producers_accuracy"]["est"], pa)]
    for name, got, want in rows:
        print(f"{name:22s} got {got:.3f}  published {want:.2f}")
    a = pc["defor"]["area"]
    print(f"deforestation area    got {a['est']:.0f} +- {Z*a['se']:.0f} ha  (published 21,158 +- 6,158 ha)")
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("labels", nargs="?"); ap.add_argument("points", nargs="?"); ap.add_argument("design", nargs="?")
    ap.add_argument("--out", default="T16_estimates.json")
    ap.add_argument("--fpc", action="store_true", help="apply finite population correction (Olofsson omits it)")
    ap.add_argument("--allow-missing", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest(); return
    if not (a.labels and a.points and a.design):
        ap.error("labels, points and design are required")

    design = json.load(open(a.design))
    key = {f["properties"]["point_id"]: f["properties"]["map_stratum"]
           for f in json.load(open(a.points))["features"]}
    N = [design["strata"][c]["N_pixels"] for c in CLASSES]
    pixel_ha = design["grid"]["pixel_area_ha"]

    m, r, missing, bad = [], [], [], []
    for row in csv.DictReader(open(a.labels, newline="", encoding="utf-8-sig")):
        pid = row["point_id"].strip(); lab = row["ref_class"].strip().lower()
        if pid not in key:
            sys.exit(f"unknown point_id {pid}")
        if not lab:
            missing.append(pid); continue
        if lab not in CLASSES:
            bad.append((pid, lab)); continue
        m.append(CLASSES.index(key[pid])); r.append(CLASSES.index(lab))
    if bad:
        sys.exit(f"invalid ref_class values: {bad[:10]} (allowed: {CLASSES})")
    if missing and not a.allow_missing:
        sys.exit(f"{len(missing)} points have no ref_class (first: {missing[:5]}); "
                 "finish labelling or pass --allow-missing")
    if len(key) != len(m) + len(missing):
        sys.exit(f"sheet has {len(m)+len(missing)} rows, sample has {len(key)} points")

    res = estimate(m, r, N, CLASSES, pixel_ha, a.fpc)
    res.update({"area_unit": "ha", "unlabelled_points_dropped": missing, "fpc": a.fpc,
                "method": "Olofsson et al. 2014 stratified estimators; ratio variance per Stehman 2014 eq. 27; normal 95% CI"})
    json.dump(res, open(a.out, "w"), indent=1)
    oa = res["overall_accuracy"]
    print(f"n = {len(m)} labelled ({len(missing)} dropped)")
    print(f"overall accuracy {oa['est']:.3f} (95% CI {oa['ci95'][0]:.3f}-{oa['ci95'][1]:.3f})")
    print(f"{'class':10s} {'mapped ha':>10s} {'adjusted ha':>12s} {'95% CI ha':>20s} {'UA':>6s} {'PA':>6s}")
    for c, d in res["per_class"].items():
        lo, hi = d["area"]["ci95"]
        print(f"{c:10s} {d['mapped_area']:10.1f} {d['area']['est']:12.1f} {lo:9.1f}-{hi:9.1f} "
              f"{d['users_accuracy']['est']:6.3f} {d['producers_accuracy']['est']:6.3f}")
    print(f"written {a.out}")


if __name__ == "__main__":
    main()
