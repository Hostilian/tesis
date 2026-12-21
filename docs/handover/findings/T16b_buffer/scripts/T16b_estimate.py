"""T16b: area and accuracy from the filled T16b sheet, strata != map classes (Stehman 2014).

Usage:
  python -I T16b_estimate.py <labelling_sheet.csv> <answer_key_points.geojson> <design.json> [--out f.json] [--allow-missing]
  python -I T16b_estimate.py --selftest
Every quantity is a ratio of stratified totals; variance = Stehman 2014 eq. 27 (no fpc). Normal 95% CI.
"""
import argparse, csv, json, sys
import numpy as np

CLASSES = ["increase", "decrease", "no_change"]
Z = 1.96


def ratio(y, x, h, N):
    y, x, h = map(np.asarray, (y, x, h))
    Y = sum(N[k] * y[h == k].mean() for k in range(len(N)))
    X = sum(N[k] * x[h == k].mean() for k in range(len(N)))
    R = Y / X if X > 0 else float("nan")
    v = 0.0
    for k, Nk in enumerate(N):
        yk, xk = y[h == k].astype(float), x[h == k].astype(float); nk = len(yk)
        if nk < 2:
            raise ValueError(f"stratum {k} has fewer than 2 labelled points")
        v += Nk**2 * (yk.var(ddof=1) + R**2 * xk.var(ddof=1) - 2 * R * np.cov(yk, xk, ddof=1)[0, 1]) / nk
    return float(R), float(np.sqrt(max(v, 0.0)) / X) if X > 0 else float("nan")


def ci(e, s):
    return {"est": e, "se": s, "ci95": [e - Z * s, e + Z * s]}


def estimate(h, mp, rf, N, pixel_area):
    h, mp, rf = map(np.asarray, (h, mp, rf)); N = [float(v) for v in N]; Ntot = sum(N)
    one = np.ones(len(h))
    res = {"N_per_stratum": N, "n_per_stratum": [int((h == k).sum()) for k in range(len(N))],
           "overall_accuracy": ci(*ratio((mp == rf).astype(float), one, h, N)), "per_class": {}}
    for k, c in enumerate(CLASSES):
        r_ = (rf == k).astype(float); m_ = (mp == k).astype(float)
        p, sp = ratio(r_, one, h, N)
        res["per_class"][c] = {"area": ci(p * Ntot * pixel_area, sp * Ntot * pixel_area),
                               "users_accuracy": ci(*ratio(r_ * m_, m_, h, N)),
                               "producers_accuracy": ci(*ratio(r_ * m_, r_, h, N))}
    return res


def selftest():
    # (1) strata = map classes: Olofsson 2014 worked example (4 classes) through the general code
    global CLASSES
    saved = CLASSES
    CLASSES = ["defor", "gain", "stable_forest", "stable_nonforest"]
    counts = np.array([[66, 0, 5, 4], [0, 55, 8, 12], [1, 0, 153, 11], [2, 1, 9, 313]])
    h, r = [], []
    for i in range(4):
        for j in range(4):
            h += [i] * counts[i, j]; r += [j] * counts[i, j]
    res = estimate(h, h, r, [200000, 150000, 3200000, 6450000], 0.09)
    a = res["per_class"]["defor"]["area"]
    print(f"Olofsson example: OA {res['overall_accuracy']['est']:.3f} (0.95); defor area {a['est']:.0f} +- {Z*a['se']:.0f} (21,158 +- 6,158)")
    CLASSES = saved
    # (2) buffer split: unbiasedness by simulation on a synthetic population
    rng = np.random.default_rng(1)
    N = [2000, 400, 3000, 9000]; mapc = [0, 1, 2, 2]
    pref = [[.8, .02, .18], [.03, .6, .37], [.30, .03, .67], [.05, .01, .94]]
    pop = [rng.choice(3, size=n, p=p) for n, p in zip(N, pref)]
    truth = sum((x == 0).sum() for x in pop)
    est, cover = [], 0
    for _ in range(2000):
        hh, mm, rr = [], [], []
        for k, n in enumerate([75, 75, 75, 200]):
            s = rng.choice(pop[k], size=n, replace=False); hh += [k] * n; mm += [mapc[k]] * n; rr += list(s)
        e = estimate(hh, mm, rr, N, 1.0)["per_class"]["increase"]["area"]
        est.append(e["est"]); cover += e["ci95"][0] <= truth <= e["ci95"][1]
    print(f"buffer-split simulation: true increase {truth}, mean estimate {np.mean(est):.1f}, 95% CI coverage {cover/2000:.3f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("labels", nargs="?"); ap.add_argument("points", nargs="?"); ap.add_argument("design", nargs="?")
    ap.add_argument("--out", default="T16b_estimates.json"); ap.add_argument("--allow-missing", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest(); return
    if not (a.labels and a.points and a.design):
        ap.error("labels, points and design are required")
    d = json.load(open(a.design)); strata = list(d["strata"])
    key = {f["properties"]["point_id"]: f["properties"] for f in json.load(open(a.points))["features"]}
    h, mp, rf, missing = [], [], [], []
    for row in csv.DictReader(open(a.labels, newline="", encoding="utf-8-sig")):
        pid = row["point_id"].strip(); lab = row["ref_class"].strip().lower()
        if pid not in key:
            sys.exit(f"unknown point_id {pid}")
        if not lab:
            missing.append(pid); continue
        if lab not in CLASSES:
            sys.exit(f"{pid}: invalid ref_class {lab!r} (allowed {CLASSES})")
        h.append(strata.index(key[pid]["map_stratum"])); mp.append(CLASSES.index(key[pid]["map_class"])); rf.append(CLASSES.index(lab))
    if missing and not a.allow_missing:
        sys.exit(f"{len(missing)} points unlabelled (first {missing[:5]}); finish or pass --allow-missing")
    res = estimate(h, mp, rf, [d["strata"][s]["N_pixels"] for s in strata], d["grid"]["pixel_area_ha"])
    res.update({"strata": strata, "unlabelled_points_dropped": missing, "area_unit": "ha"})
    json.dump(res, open(a.out, "w"), indent=1)
    oa = res["overall_accuracy"]
    print(f"n = {len(h)} ({len(missing)} dropped); OA {oa['est']:.3f} ({oa['ci95'][0]:.3f}-{oa['ci95'][1]:.3f})")
    for c, v in res["per_class"].items():
        print(f"{c:10s} area {v['area']['est']:9.1f} ha ({v['area']['ci95'][0]:.1f}-{v['area']['ci95'][1]:.1f})  "
              f"UA {v['users_accuracy']['est']:.3f}  PA {v['producers_accuracy']['est']:.3f}")


if __name__ == "__main__":
    main()
