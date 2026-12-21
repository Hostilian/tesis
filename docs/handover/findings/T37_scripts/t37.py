"""T37: what are the Alqueva decrease patches? (rules in T37_classification_rule.md)

Usage: python -I t37.py <repo> <t20_run.json> <t34_patches_vs_osm.csv> <t34_ortho_check.csv> <outdir>
"""
import csv
import json
import math
import sys
import time
from datetime import date
from pathlib import Path

import numpy as np

REPO = Path(sys.argv[1]).resolve()
T20 = json.loads(Path(sys.argv[2]).read_text())
T34_PATCH = Path(sys.argv[3])
T34_ORTHO = Path(sys.argv[4])
OUT = Path(sys.argv[5]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(REPO / "pipeline" / "src"))
import case_study as cs  # noqa: E402
from pyproj import Transformer  # noqa: E402
from rasterio.features import rasterize  # noqa: E402
import shapely  # noqa: E402
from shapely.geometry import shape  # noqa: E402
from shapely.ops import transform as stransform  # noqa: E402
from shapely.validation import make_valid  # noqa: E402

T0 = time.time()
DATA = REPO / "docs/case-study/data/alqueva_olive"
CFG = json.loads((REPO / "pipeline/case_studies/alqueva_olive.json").read_text())
BBOX, VALID = CFG["bbox"], CFG["valid_scl"]
YEARS = list(range(2018, 2026))
HIGH, LOW = 0.50, 0.30
log = {"rule_file": "T37_classification_rule.md", "commit_expected": "8280ef033b0c95391578a110bb89f0f680596de6"}


def baseline(p):
    try:
        return float(p.get("s2:processing_baseline") or 0)
    except ValueError:
        return 0.0


# ---------- scenes ----------
cat = cs.open_catalog()
aug_ids = {int(y): v["id"] for y, v in T20["picked"].items()}
pub_ids = {2018: CFG["before_item"], 2025: CFG["after_item"]}
items = cs.fetch_items(sorted(set(aug_ids.values()) | set(pub_ids.values())))
grid = cs.reference_grid(cs.item_metadata(items[CFG["before_item"]]), BBOX)

spring_ids, spring_cands = {}, []
for y in YEARS:
    s = cat.search(collections=[cs.COLLECTION], bbox=BBOX, datetime=f"{y}-04-15T00:00:00Z/{y}-06-15T23:59:59Z",
                   query={"eo:cloud_cover": {"lt": 10}}, max_items=500)
    by_acq = {}
    for it in s.items():
        p = it.properties
        if cs._mgrs_tile(p) != "29SNC" or cs._relative_orbit(p) != "037":
            continue
        key = (p["datetime"][:10], p.get("platform"))
        rank = (baseline(p), int(it.id.split("_")[3]))
        if key not in by_acq or rank > by_acq[key][0]:
            by_acq[key] = (rank, it)
    cands = sorted((v[1] for v in by_acq.values()),
                   key=lambda it: (abs((date.fromisoformat(it.properties["datetime"][:10]) - date(y, 5, 15)).days),
                                   it.properties["datetime"]))
    chosen, tested = None, {}
    for filt, maxcc in (("A", 1.0), ("B", 10.0)):
        for it in cands:
            cc = it.properties["eo:cloud_cover"]
            if cc >= maxcc:
                continue
            if it.id not in tested:
                scl = cs.read_band(cs.item_metadata(it)["assets"]["scl"], grid, "nearest")
                tested[it.id] = float(cs.scl_valid_mask(scl, VALID).mean())
            if tested[it.id] >= 0.95:
                chosen = (filt, it)
                break
        if chosen:
            break
    for it in cands:
        spring_cands.append({"year": y, "id": it.id, "date": it.properties["datetime"][:10],
                             "cloud": it.properties["eo:cloud_cover"],
                             "baseline": it.properties.get("s2:processing_baseline"),
                             "box_valid_share": tested.get(it.id, ""),
                             "picked": bool(chosen and chosen[1].id == it.id),
                             "filter": chosen[0] if chosen and chosen[1].id == it.id else ""})
    if chosen:
        spring_ids[y] = chosen[1].id
        items[chosen[1].id] = chosen[1]
    print("spring", y, spring_ids.get(y), flush=True)
with open(OUT / "T37_spring_candidates.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(spring_cands[0].keys()))
    w.writeheader()
    w.writerows(spring_cands)
t_cat = time.time() - T0


def load(iid):
    obs = cs.load_observation(cs.item_metadata(items[iid]), grid, "ndvi", VALID)
    return np.where(obs.valid, obs.index, np.nan).astype("float32"), obs.scl


aug, spr, scl_end = {}, {}, {}
for y, iid in aug_ids.items():
    aug[y], scl = load(iid)
    if y in (2018, 2025):
        scl_end[f"rule_{y}"] = scl
pub = {}
for y, iid in pub_ids.items():
    pub[y], scl_end[f"pub_{y}"] = load(iid)
for y, iid in spring_ids.items():
    spr[y], _ = load(iid)
t_read = time.time() - T0 - t_cat

# ---------- patches ----------
tr = Transformer.from_crs("EPSG:4326", grid.crs.to_string(), always_xy=True).transform
P = json.loads((DATA / "patches.geojson").read_text())["features"]
dec = [f for f in P if f["properties"]["change_class"] == "decrease"]
geoms = [make_valid(stransform(tr, shape(f["geometry"]))) for f in dec]
lab = rasterize([(g, i + 1) for i, g in enumerate(geoms)], out_shape=(grid.height, grid.width),
                transform=grid.transform, fill=0, dtype="int32")
d_pub = aug[2025] - aug[2018]
log["pixel_check_rule_ends"] = {"patch_px": int((lab > 0).sum()),
                                "share_delta_lt_minus_0.30": float(np.nanmean(d_pub[lab > 0] < -0.30))}


def cos_load(name, field):
    feats = json.loads((DATA / name).read_text())["features"]
    return [(make_valid(stransform(tr, shape(f["geometry"]))), f["properties"][field]) for f in feats]


cos18 = cos_load("reference_cos2018v4.geojson", "cos18v4_n4_c")
cos25 = cos_load("reference_cos2025v1.geojson", "cos25v1_n4_c")


def cos_shares(g, cos):
    acc = {}
    for cg, code in cos:
        if cg.intersects(g):
            acc[code] = acc.get(code, 0.0) + cg.intersection(g).area
    tot = g.area or 1.0
    dom = max(acc, key=acc.get) if acc else None
    perm = sum(a for c, a in acc.items() if c.startswith("2.2.")) / tot
    return dom, (acc.get(dom, 0.0) / tot if dom else 0.0), perm, {c: round(a / tot, 3) for c, a in acc.items()}


def pivot_metrics(g):
    parts = [p for p in getattr(g, "geoms", [g]) if p.area >= 10000]
    res, piv_area = [], 0.0
    for p in parts:
        mbc = shapely.minimum_bounding_circle(p)
        r = shapely.minimum_bounding_radius(p)
        hull = p.convex_hull
        fill = p.area / mbc.area
        circ = 4 * math.pi * hull.area / hull.length ** 2
        ok = fill >= 0.60 and circ >= 0.85
        piv_area += p.area if ok else 0.0
        res.append({"ha": round(p.area / 1e4, 2), "fill": round(fill, 3), "hull_circ": round(circ, 3),
                    "radius_m": round(r, 0), "pivot_like": ok})
    return res, (piv_area / g.area if g.area else 0.0)


def med(arr, m):
    v = arr[m]
    ok = np.isfinite(v)
    return float(np.median(v[ok])) if m.sum() and ok.mean() >= 0.5 else None


def _r(x):
    return round(x, 3) if x is not None else ""


def lvl(x):
    if x is None:
        return "na"
    return "high" if x >= HIGH else ("low" if x <= LOW else "mid")


osm = {r["patch_id"]: r for r in csv.DictReader(T34_PATCH.open())}
ortho = {r["id"]: r for r in csv.DictReader(T34_ORTHO.open()) if r["stratum"] == "B_decrease_patch"}

rows = []
for i, (f, g) in enumerate(zip(dec, geoms)):
    pid = f["properties"]["patch_id"]
    m = lab == i + 1
    a_med = {y: med(aug[y], m) for y in YEARS}
    s_med = {y: (med(spr[y], m) if y in spr else None) for y in YEARS}
    water = {k: float((s[m] == 6).mean()) if m.sum() else 0.0 for k, s in scl_end.items()}
    c18, s18, p18, all18 = cos_shares(g, cos18)
    c25, s25, p25, all25 = cos_shares(g, cos25)
    parts, piv_share = pivot_metrics(g)
    seq = [lvl(a_med[y]) for y in YEARS]
    hl = [s for s in seq if s in ("high", "low")]
    switches = sum(1 for a, b in zip(hl, hl[1:]) if a != b)
    if max(water.values()) >= 0.5 or (c18 or "").startswith("9") or (c25 or "").startswith("9"):
        cls = "water"
    elif p18 >= 0.5 and p25 < 0.5:
        cls = "orchard removal"
    elif p18 >= 0.5 and p25 >= 0.5:
        cls = "orchard still mapped, canopy lower"
    elif p18 < 0.5 and p25 >= 0.5:
        cls = "annual crop to young orchard"
    elif (c18 or "").startswith("2.1.") and seq[0] == "high" and seq[-1] != "high":
        cls = "annual crop rotation"
    else:
        cls = "other"
    sp25 = lvl(s_med[2025])
    sub = ""
    if cls == "annual crop rotation":
        sub = {"high": "winter/spring crop harvested before Aug 2025",
               "low": "no green crop in spring or Aug 2025 (fallow-like)",
               "mid": "unclear", "na": "no spring value"}[sp25]
    o = osm.get(pid, {})
    oc = ortho.get(pid, {})
    r = {"patch_id": pid, "area_ha": f["properties"]["area_ha"], "pixels": int(m.sum()),
         "published_mean_delta": f["properties"]["mean_delta"], "class": cls, "rotation_sublabel": sub,
         "aug_switches": switches, "aug_levels": "".join(s[0] for s in seq)}
    r |= {f"aug_{y}": (round(a_med[y], 3) if a_med[y] is not None else "") for y in YEARS}
    r |= {"aug_pub_2018": _r(med(pub[2018], m)), "aug_pub_2025": _r(med(pub[2025], m))}
    r |= {f"spr_{y}": (round(s_med[y], 3) if s_med[y] is not None else "") for y in YEARS}
    r |= {"water_rule2018": round(water["rule_2018"], 3), "water_rule2025": round(water["rule_2025"], 3),
          "water_pub2018": round(water["pub_2018"], 3), "water_pub2025": round(water["pub_2025"], 3),
          "cos2018_dom": c18, "cos2018_dom_share": round(s18, 3), "cos2018_perm": round(p18, 3),
          "cos2025_dom": c25, "cos2025_dom_share": round(s25, 3), "cos2025_perm": round(p25, 3),
          "osm_orchard_vineyard": o.get("frac_osm_orchard_vineyard", ""), "osm_farmland": o.get("frac_osm_farmland", ""),
          "pivot_share": round(piv_share, 3), "pivot_parts": json.dumps(parts),
          "ortho2023_label": oc.get("label_2023", ""), "ortho2023_note": oc.get("note", ""),
          "cos2018_all": json.dumps(all18), "cos2025_all": json.dumps(all25)}
    rows.append(r)

rows.sort(key=lambda r: -r["area_ha"])
with open(OUT / "T37_decrease_patches.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

summary = {}
for r in rows:
    k = r["class"] + (f" / {r['rotation_sublabel']}" if r["rotation_sublabel"] else "")
    s = summary.setdefault(k, {"patches": 0, "ha": 0.0, "pivot_like": 0, "pivot_ha": 0.0})
    s["patches"] += 1
    s["ha"] = round(s["ha"] + r["area_ha"], 2)
    if r["pivot_share"] >= 0.5:
        s["pivot_like"] += 1
        s["pivot_ha"] = round(s["pivot_ha"] + r["area_ha"], 2)
log["summary"] = summary
log["box_median_aug"] = {y: float(np.nanmedian(aug[y])) for y in YEARS}
log["box_median_spring"] = {y: float(np.nanmedian(spr[y])) for y in spr}
log["scenes"] = {"august_T20": aug_ids, "published_ends": pub_ids, "spring": spring_ids}
log["timing_s"] = {"catalogue": round(t_cat, 1), "reads": round(t_read, 1), "total": round(time.time() - T0, 1)}
log["versions"] = cs.environment_versions()
log["n_decrease_patches"] = len(dec)
log["total_ha"] = round(sum(r["area_ha"] for r in rows), 2)
(OUT / "T37_run.json").write_text(json.dumps(log, indent=1, default=str))
print(json.dumps(summary, indent=1), json.dumps(log["timing_s"]))
