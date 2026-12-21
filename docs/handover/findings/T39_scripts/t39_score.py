"""T39 step 2: score the pre-registered two-year persistence rule (T39_rule.md) and its comparators.

Usage: python -I t39_score.py <repo> <case_id> <osm_land_use.geojson> <out_dir> [T36_masks.npz]
Needs <out_dir>/<case_id>_stack.npz from t39_fetch.py and the case's COS geojsons in the repo
(docs/case-study/data/<case_id>/reference_cos2018v4/2025v1.geojson, written by evaluate-cos).
With T36_masks.npz (Alqueva only) the half-B subset is scored as well.
"""
import json
import sys
from pathlib import Path

import numpy as np
from pyproj import Transformer
from rasterio.features import rasterize
from rasterio.transform import Affine
from shapely.geometry import box, shape
from shapely.ops import transform as stransform

REPO = Path(sys.argv[1]).resolve()
CASE_ID = sys.argv[2]
OSMF = Path(sys.argv[3])
OUT = Path(sys.argv[4]).resolve()
T36M = Path(sys.argv[5]) if len(sys.argv) > 5 else None
sys.path.insert(0, str(REPO / "pipeline" / "src"))
import case_study as cs  # noqa: E402

CASE = REPO / "docs/case-study/data" / CASE_ID
res = json.loads((CASE / "results.json").read_text())
g = res["aoi"]["grid"]
TR = Affine(*g["transform"])
W, H = g["width"], g["height"]
OWN_T = float(res["threshold"]["value"])
to_utm = Transformer.from_crs(4326, 32629, always_xy=True).transform
GRID_BOX = box(*g["bounds"])
S = np.load(OUT / f"{CASE_ID}_stack.npz")
log = {"case_id": CASE_ID, "rule_file": "T39_rule.md"}


def utm(geom):
    return stransform(to_utm, shape(geom)).buffer(0)


def ras(geoms):
    geoms = [x for x in geoms if not x.is_empty]
    if not geoms:
        return np.zeros((H, W), bool)
    return rasterize([(x, 1) for x in geoms], out_shape=(H, W), transform=TR, fill=0,
                     dtype="uint8").astype(bool)


# ---------- labels ----------
cos18 = json.loads((CASE / "reference_cos2018v4.geojson").read_text())["features"]
cos25 = json.loads((CASE / "reference_cos2025v1.geojson").read_text())["features"]


def cos_mask(feats, key, prefix):
    return ras([utm(f["geometry"]) for f in feats if f["properties"][key].startswith(prefix)])


c18perm, c25perm = cos_mask(cos18, "cos18v4_n4_c", "2.2"), cos_mask(cos25, "cos25v1_n4_c", "2.2")
c18water = cos_mask(cos18, "cos18v4_n4_c", "9")
c18ann, c25ann = cos_mask(cos18, "cos18v4_n4_c", "2.1"), cos_mask(cos25, "cos25v1_n4_c", "2.1")
c18vin, c25vin = cos_mask(cos18, "cos18v4_n4_c", "2.2.1"), cos_mask(cos25, "cos25v1_n4_c", "2.2.1")
osm = json.loads(OSMF.read_text())["features"]
fields = []
for f in osm:
    p = f["properties"]
    if p["class"] not in ("orchard", "vineyard", "farmland"):
        continue
    geom = utm(f["geometry"]).intersection(GRID_BOX)
    if geom.is_empty or geom.area < 1:
        continue
    rec = p["osm_record"][0] if p["osm_record"] else ""
    fields.append(dict(id=rec.split("@")[0], ver=int(rec.split("@")[1]) if "@" in rec else None,
                       edit=p["osm_update_time"][0][:10], cls=p["class"], geom=geom))
osm_perm = ras([x["geom"] for x in fields if x["cls"] in ("orchard", "vineyard")])
osm_farm = ras([x["geom"] for x in fields if x["cls"] == "farmland"]) & ~osm_perm

# ---------- domain, features ----------
joint = np.isfinite(S["pub2018"]) & np.isfinite(S["pub2025"])
water = S["water_pub2018"] | S["water_pub2025"]
D = joint & ~c18perm & ~c18water
rr, cc = np.indices((H, W))
blk1k = (rr // 100) * (W // 100 + 1) + (cc // 100)
d_pub = S["pub2025"] - S["pub2018"]
g24 = S["ann2024"] - S["ann2018"]
g25 = S["ann2025"] - S["ann2018"]


def gt(a, t):
    return np.isfinite(a) & (a > t)


def finish(flag):
    return cs.keep_patches_ge(flag & joint & ~water, 100)


def p2(t):
    return finish(gt(g24, t) & gt(g25, t))


def single(t):
    return finish(gt(d_pub, t))


rules = {"P2_0.08": p2(0.08), "C1_own": single(OWN_T), "C2_0.12": single(0.12), "P2_0.05_sens": p2(0.05)}
log["own_threshold"] = OWN_T

# check C1 vs published increase pixels (pixel flags before polygonising are not stored; compare with patches)
pub_inc = ras([utm(f["geometry"]) for f in json.loads((CASE / "patches.geojson").read_text())["features"]
               if f["properties"]["change_class"] == "increase"])
log["C1_check_vs_published_patch_polygons"] = {"C1_px": int(rules["C1_own"].sum()), "published_patch_px": int(pub_inc.sum()),
                                                "xor_px": int((rules["C1_own"] ^ pub_inc).sum())}


def prf(pred, tgt, dom):
    tp = int((pred & tgt & dom).sum()); fp = int((pred & ~tgt & dom).sum()); fn = int((~pred & tgt & dom).sum())
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    return {"P": p, "R": r, "F1": 2 * p * r / (p + r) if p + r else 0.0, "tp": tp, "fp": fp, "fn": fn}


def share(f, m):
    return float(f[m].mean()) if m.any() else None


# ---------- fields ----------
pf = []
for x in fields:
    if x["cls"] not in ("orchard", "vineyard"):
        continue
    m = ras([x["geom"]])
    if m.sum() < 100:
        continue
    x.update(mask=m, n=int(m.sum()), frac_c18=float(c18perm[m].mean()))
    x["new"] = x["frac_c18"] < 0.5
    x["pre2018_v1"] = x["ver"] == 1 and x["edit"] < "2018-08-18"
    pf.append(x)


def score(sub, tag):
    dom = D & sub
    out = {}
    for rid, f in rules.items():
        newf = [x for x in pf if x["new"] and sub[x["mask"]].mean() >= 0.5]
        fr = [float(f[x["mask"]].mean()) for x in newf]
        v1 = [x for x in pf if x["pre2018_v1"] and sub[x["mask"]].mean() >= 0.5]
        vin = [x for x in pf if x["cls"] == "vineyard" and sub[x["mask"]].mean() >= 0.5]
        vm = np.zeros((H, W), bool)
        for x in v1:
            vm |= x["mask"]
        vinm = np.zeros((H, W), bool)
        for x in vin:
            vinm |= x["mask"]
        out[rid] = {
            "cos": prf(f, c25perm, dom), "osm": prf(f, osm_perm, dom),
            "flagged_ha": round(float((f & sub).sum()) * 0.01, 2),
            "flagged_ha_in_D": round(float((f & dom).sum()) * 0.01, 2),
            "new_fields": {"n": len(newf), "detected_ge50": sum(v >= 0.5 for v in fr),
                           "partly_10_50": sum(0.1 <= v < 0.5 for v in fr), "missed_lt10": sum(v < 0.1 for v in fr),
                           "area_flagged_share": float(sum(f[x["mask"]].sum() for x in newf) / max(sum(x["n"] for x in newf), 1))},
            "false_flag": {
                "osm_farmland_in_D": share(f, dom & osm_farm),
                "cos_annual_both_years_in_D": share(f, dom & c18ann & c25ann),
                "cos_perm_both_years_valid": share(f, sub & joint & c18perm & c25perm),
                "cos_vineyard_both_years_valid": share(f, sub & joint & c18vin & c25vin),
                "osm_vineyard_fields": len(vin),
                "osm_vineyard_valid": share(f, vinm & joint),
                "osm_vineyard_fields_ge50": sum(float(f[x["mask"]].mean()) >= 0.5 for x in vin),
                "osm_pre2018_v1_fields": len(v1),
                "osm_pre2018_v1_valid": share(f, vm & joint),
                "osm_pre2018_v1_fields_ge50": sum(float(f[x["mask"]].mean()) >= 0.5 for x in v1),
            }}
    # block bootstrap
    bids = np.unique(blk1k[dom])
    lut = np.full(blk1k.max() + 1, -1); lut[bids] = np.arange(len(bids))
    bix = lut[blk1k[dom]]
    rng = np.random.default_rng(39)
    draws = rng.integers(0, len(bids), (1000, len(bids)))

    def boot(f, tgt):
        pr, tg = f[dom], tgt[dom]
        c = np.stack([np.bincount(bix, pr & tg, len(bids)), np.bincount(bix, pr & ~tg, len(bids)),
                      np.bincount(bix, ~pr & tg, len(bids))], 1)
        s = c[draws].sum(1).astype(float)
        f1 = 2 * s[:, 0] / np.maximum(2 * s[:, 0] + s[:, 1] + s[:, 2], 1)
        p = s[:, 0] / np.maximum(s[:, 0] + s[:, 1], 1)
        return f1, p

    for tname, tgt in (("cos", c25perm), ("osm", osm_perm)):
        bs = {rid: boot(f, tgt) for rid, f in rules.items()}
        for rid in rules:
            o = out[rid][tname]
            o["F1_ci95"] = np.percentile(bs[rid][0], [2.5, 97.5]).tolist()
            o["P_ci95"] = np.percentile(bs[rid][1], [2.5, 97.5]).tolist()
            for b in ("C1_own", "C2_0.12"):
                o[f"dF1_vs_{b}_ci95"] = np.percentile(bs[rid][0] - bs[b][0], [2.5, 97.5]).tolist()
                o[f"dP_vs_{b}_ci95"] = np.percentile(bs[rid][1] - bs[b][1], [2.5, 97.5]).tolist()
    # pre-registered decision (P2 vs C2)
    a, c = out["P2_0.08"], out["C2_0.12"]
    ff = ("osm_farmland_in_D", "cos_annual_both_years_in_D", "cos_perm_both_years_valid")
    dec = {"i_precision_above_C2_both": all(a[t]["dP_vs_C2_0.12_ci95"][0] > 0 for t in ("cos", "osm")),
           "ii_F1_not_worse_than_C2_by_0.03_both": all(a[t]["dF1_vs_C2_0.12_ci95"][0] >= -0.03 for t in ("cos", "osm")),
           "iii_false_flags_not_higher": {k: (a["false_flag"][k] or 0) <= (c["false_flag"][k] or 0) for k in ff}}
    dec["holds_up"] = dec["i_precision_above_C2_both"] and dec["ii_F1_not_worse_than_C2_by_0.03_both"] and all(dec["iii_false_flags_not_higher"].values())
    out["_decision_P2_vs_C2"] = dec
    out["_domain"] = {"D_px": int(dom.sum()), "blocks_1km": int(len(bids)),
                      "cos_target_share": float(c25perm[dom].mean()), "osm_target_share": float(osm_perm[dom].mean())}
    return out


full = np.ones((H, W), bool)
result = {"full_box": score(full, "full")}
if T36M:
    t36 = np.load(T36M)
    B = ~t36["A"]
    result["half_B_T36"] = score(B, "B")
    log["D_matches_T36_D_px_differing"] = int((D ^ t36["D"]).sum())
    log["P2_vs_T36_R3b_px_differing"] = int((rules["P2_0.08"] ^ t36["R3b"]).sum())
    log["C2_vs_T36_R2_px_differing"] = int((rules["C2_0.12"] ^ t36["R2"]).sum())

# ---------- descriptive sweep (not used for the decision) ----------
sweep = []
for t in [round(x, 2) for x in np.arange(0.02, 0.401, 0.01)]:
    for name, f in (("P2", p2(t)), ("single_pair", single(t))):
        s1, s2 = prf(f, c25perm, D), prf(f, osm_perm, D)
        sweep.append({"rule": name, "t": t, "cos_P": s1["P"], "cos_R": s1["R"], "cos_F1": s1["F1"],
                      "osm_P": s2["P"], "osm_R": s2["R"], "osm_F1": s2["F1"],
                      "farmland_ff": share(f, D & osm_farm), "annual_ff": share(f, D & c18ann & c25ann),
                      "perm_pre2018_ff": share(f, joint & c18perm & c25perm)})
import csv  # noqa: E402
with open(OUT / f"T39_{CASE_ID}_sweep.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(sweep[0])); w.writeheader(); w.writerows(sweep)

# field table
with open(OUT / f"T39_{CASE_ID}_fields.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["osm_id", "class", "osm_version", "osm_last_edit", "pixels", "frac_cos2018_perm", "new", "pre2018_v1"] +
               [f"frac_flag_{r}" for r in rules])
    for x in pf:
        w.writerow([x["id"], x["cls"], x["ver"], x["edit"], x["n"], round(x["frac_c18"], 3), x["new"], x["pre2018_v1"]] +
                   [round(float(rules[r][x["mask"]].mean()), 3) for r in rules])


def jsonable(o):
    if isinstance(o, dict):
        return {str(k): jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [jsonable(v) for v in o]
    if isinstance(o, (np.floating, np.integer, np.bool_)):
        return o.item()
    return o


(OUT / f"T39_{CASE_ID}_scores.json").write_text(json.dumps(jsonable({"scores": result, "log": log}), indent=1))
np.savez_compressed(OUT / f"T39_{CASE_ID}_masks.npz", D=D, **{k.replace(".", "p"): v for k, v in rules.items()})
print(json.dumps(jsonable(log), indent=1))
for k, v in result.items():
    print(k, json.dumps(jsonable(v["_decision_P2_vs_C2"])))
