"""Score the model map M1 (and P2, the 0.30 map) on the labelled T16b sample, column `new_tree_crop`.

Stratified sample whose strata (from the 0.30 map) are not the map classes being scored, so every quantity is a
ratio of stratified totals with the Stehman (2014, Int. J. Remote Sens. 35:4923-4939) variance, with the finite
population correction. Domain "D" = points that COS 2018 did not map as permanent crop or water (as in T45).

Usage:
  python -I t50_score_t16b.py <labelled sheet.csv> [--out T50_t16b_scores.json] [--allow-missing]
  python -I t50_score_t16b.py --selftest     # COS / OSM stand-in labels; must reproduce T50_t16b.json
"""
import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np

HO = Path(__file__).resolve().parent.parent
DES = json.loads((HO / "T16b_buffer/T16b_design.json").read_text())
NH = {h: v["N_pixels"] for h, v in DES["strata"].items()}
MAPS = ("M1", "P2", "B030")


def load_points():
    with open(HO / "T50_data/T50_maps_at_T16b_points.csv", newline="") as fh:
        return {r["point_id"]: r for r in csv.DictReader(fh)}


def strat_total(recs, f):
    t, v = 0.0, 0.0
    for h, N in NH.items():
        a = np.array([f(x) for x in recs if x["h"] == h], float)
        if len(a) == 0:
            continue
        t += N * a.mean()
        if len(a) > 1:
            v += N ** 2 * (1 - len(a) / N) * a.var(ddof=1) / len(a)
    return t, v


def ratio(recs, fy, fx):
    Y, _ = strat_total(recs, fy)
    X, _ = strat_total(recs, fx)
    if X == 0:
        return None, None
    R = Y / X
    _, v = strat_total(recs, lambda x: fy(x) - R * fx(x))
    return R, float(np.sqrt(v) / X)


def score(recs):
    out = {}
    for dom in ("whole_box", "D"):
        ind = (lambda x: 1) if dom == "whole_box" else (lambda x: x["in_D"])
        a, va = strat_total(recs, lambda x: x["ref"] * ind(x))
        e = {"ref_area_ha": round(a * 0.01, 1), "ref_area_95ci_halfwidth_ha": round(1.96 * np.sqrt(va) * 0.01, 1)}
        for m in MAPS:
            ua, use = ratio(recs, lambda x: x[m] * x["ref"] * ind(x), lambda x: x[m] * ind(x))
            pa, pse = ratio(recs, lambda x: x[m] * x["ref"] * ind(x), lambda x: x["ref"] * ind(x))
            oa, ose = ratio(recs, lambda x: (x[m] == x["ref"]) * ind(x), ind)
            f1 = 2 * ua * pa / (ua + pa) if ua and pa else None
            e[m] = {k: (round(v, 3) if v is not None else None) for k, v in
                    (("UA", ua), ("UA_95ci_halfwidth", use and 1.96 * use), ("PA", pa), ("PA_95ci_halfwidth", pse and 1.96 * pse),
                     ("F1_from_UA_PA", f1), ("OA", oa), ("OA_95ci_halfwidth", ose and 1.96 * ose))}
        out[dom] = e
    return out


def build(pts, labels):
    recs = []
    for pid, p in pts.items():
        if pid not in labels:
            continue
        recs.append({"h": p["map_stratum"], "ref": labels[pid], "in_D": int(p["in_D"]),
                     **{m: int(p[m]) for m in MAPS}})
    return recs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("labels", nargs="?")
    ap.add_argument("--out", default="T50_t16b_scores.json")
    ap.add_argument("--allow-missing", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    pts = load_points()
    if a.selftest:
        ref = json.loads((HO / "T50_data/T50_t16b.json").read_text())["dry_run_stand_in_labels"]
        ok = True
        for col, key in (("cos_new_standin", "cos_new"), ("osm_new_standin", "osm_new")):
            s = score(build(pts, {k: int(p[col]) for k, p in pts.items()}))["whole_box"]
            r = ref[f"m1_vs_{key}"]
            chk = [(s["M1"]["UA"], r["UA_est"]), (s["M1"]["PA"], r["PA_est"]), (s["ref_area_ha"], r["ref_area_est_ha"])]
            good = all(abs(x - y) <= (1 if y > 10 else 0.001) for x, y in chk)
            ok &= good
            print(key, "UA", s["M1"]["UA"], "PA", s["M1"]["PA"], "area", s["ref_area_ha"], "+-", s["ref_area_95ci_halfwidth_ha"], "match" if good else "MISMATCH", chk)
        sys.exit(0 if ok else 1)
    labels, missing = {}, []
    with open(a.labels, newline="") as fh:
        for row in csv.DictReader(fh):
            v = (row.get("new_tree_crop") or "").strip().lower()
            if v in ("yes", "y", "1", "true"):
                labels[row["point_id"].strip()] = 1
            elif v in ("no", "n", "0", "false"):
                labels[row["point_id"].strip()] = 0
            elif v == "":
                missing.append(row["point_id"])
            else:
                sys.exit(f"{row['point_id']}: new_tree_crop must be yes or no, got {v!r}")
    if missing and not a.allow_missing:
        sys.exit(f"{len(missing)} points have no new_tree_crop label (use --allow-missing to drop them): {missing[:10]}")
    res = {"labelled_points": len(labels), "dropped_unlabelled": missing, "estimates": score(build(pts, labels))}
    Path(a.out).write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
