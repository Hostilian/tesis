"""T40 NDVI part: May/August series for the 27 decrease-flagged new orchards in box 2 (+ controls).

Usage: python -I t40_ndvi.py <repo> <sentinel-handover dir> <outdir>
Rule: T40_rule.md (written before any imagery read).
"""
import csv, json, random, sys, time
from datetime import date
from pathlib import Path
import numpy as np

REPO = Path(sys.argv[1]).resolve(); SH = Path(sys.argv[2]).resolve(); OUT = Path(sys.argv[3]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(REPO / "pipeline" / "src"))
import case_study as cs  # noqa: E402
from pyproj import Transformer  # noqa: E402
from rasterio.features import rasterize  # noqa: E402
from shapely.geometry import shape, box, mapping  # noqa: E402
from shapely.ops import transform as stransform  # noqa: E402
from shapely.validation import make_valid  # noqa: E402

T0 = time.time()
CFG = json.loads((SH / "T10_data/alentejo_box2.json").read_text())
BBOX, VALID = CFG["bbox"], CFG["valid_scl"]
YEARS = list(range(2018, 2026))
T20 = json.loads((SH / "T20_data/T20_run.json").read_text())
log = {"rule_file": "T40_rule.md", "bbox": BBOX}

# ---------- fields ----------
fields = list(csv.DictReader((SH / "T38_data/T38_box2_t015_osm_fields.csv").open()))
f = lambda r, k: float(r[k])
new = [r for r in fields if r["osm_class"] == "orchard" and r["status_2018"] == "not_permanent_crop_in_cos2018" and f(r, "area_ha_in_box") >= 1]
targets = [r for r in new if f(r, "frac_flag_increase") < 0.10 and f(r, "frac_flag_decrease") >= 0.50]
det = sorted([r for r in new if f(r, "frac_flag_increase") >= 0.50], key=lambda r: r["osm_record"])
pre = sorted([r for r in fields if r["osm_class"] == "orchard" and r["mapped_before_2018_scene"] == "True" and f(r, "area_ha_in_box") >= 1], key=lambda r: r["osm_record"])
rng = random.Random(20261240)
ctrl_det = rng.sample(det, 5); ctrl_pre = rng.sample(pre, 4)
sel = [("target", r) for r in sorted(targets, key=lambda r: r["osm_record"])] + [("ctrl_detected_new", r) for r in ctrl_det] + [("ctrl_pre2018", r) for r in ctrl_pre]
log["n_targets"] = len(targets); log["target_ha"] = round(sum(f(r, "area_ha_in_box") for r in targets), 2)
print("targets", len(targets), log["target_ha"], flush=True)

osm = {}
for ft in json.loads((SH / "T38_data/osm_land_use_box2.geojson").read_text())["features"]:
    rec = ft["properties"]["osm_record"]
    if rec:
        osm[rec[0].split("@")[0]] = ft

# ---------- scenes ----------
cat = cs.open_catalog()
aug_ids = {int(y): v["id"] for y, v in T20["picked"].items()}
pub_ids = {2018: CFG["before_item"], 2025: CFG["after_item"]}
items = cs.fetch_items(sorted(set(aug_ids.values()) | set(pub_ids.values())))
grid = cs.reference_grid(cs.item_metadata(items[CFG["before_item"]]), BBOX)


def baseline(p):
    try:
        return float(p.get("s2:processing_baseline") or 0)
    except ValueError:
        return 0.0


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
                   key=lambda it: (abs((date.fromisoformat(it.properties["datetime"][:10]) - date(y, 5, 15)).days), it.properties["datetime"]))
    chosen, tested = None, {}
    for filt, maxcc in (("A", 1.0), ("B", 10.0)):
        for it in cands:
            if it.properties["eo:cloud_cover"] >= maxcc:
                continue
            if it.id not in tested:
                scl = cs.read_band(cs.item_metadata(it)["assets"]["scl"], grid, "nearest")
                tested[it.id] = float(cs.scl_valid_mask(scl, VALID).mean())
            if tested[it.id] >= 0.95:
                chosen = (filt, it); break
        if chosen:
            break
    for it in cands:
        spring_cands.append({"year": y, "id": it.id, "date": it.properties["datetime"][:10], "cloud": it.properties["eo:cloud_cover"],
                             "baseline": it.properties.get("s2:processing_baseline"), "box_valid_share": tested.get(it.id, ""),
                             "picked": bool(chosen and chosen[1].id == it.id), "filter": chosen[0] if chosen and chosen[1].id == it.id else ""})
    if chosen:
        spring_ids[y] = chosen[1].id; items[chosen[1].id] = chosen[1]
    print("spring", y, spring_ids.get(y), flush=True)
with open(OUT / "T40_spring_candidates.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(spring_cands[0].keys())); w.writeheader(); w.writerows(spring_cands)
t_cat = time.time() - T0


def load(iid):
    obs = cs.load_observation(cs.item_metadata(items[iid]), grid, "ndvi", VALID)
    return np.where(obs.valid, obs.index, np.nan).astype("float32")


aug = {y: load(i) for y, i in aug_ids.items()}
pub = {y: load(i) for y, i in pub_ids.items()}
spr = {y: load(i) for y, i in spring_ids.items()}
log["aug_box_valid_share"] = {y: float(np.isfinite(a).mean()) for y, a in aug.items()}
log["pub_box_valid_share"] = {y: float(np.isfinite(a).mean()) for y, a in pub.items()}
t_read = time.time() - T0 - t_cat

# ---------- per field ----------
tr = Transformer.from_crs("EPSG:4326", grid.crs.to_string(), always_xy=True).transform
# same extent as T38 (grid bounds, not the lon/lat box): T38 areas are "in grid"
boxg = box(grid.transform.c, grid.transform.f + grid.transform.e * grid.height, grid.transform.c + grid.transform.a * grid.width, grid.transform.f)
geo_out = []


def med(arr, m):
    v = arr[m]; ok = np.isfinite(v)
    return float(np.median(v[ok])) if m.sum() and ok.mean() >= 0.5 else None


rr = lambda x: round(x, 3) if x is not None else ""
rows = []
for grp, r in sel:
    g = make_valid(stransform(tr, shape(osm[r["osm_record"]]["geometry"]))).intersection(boxg)
    gi = g.buffer(-10)
    m = rasterize([(gi, 1)], out_shape=(grid.height, grid.width), transform=grid.transform, fill=0, dtype="uint8").astype(bool) if not gi.is_empty else np.zeros((grid.height, grid.width), bool)
    buffered = True
    if m.sum() < 10:
        m = rasterize([(g, 1)], out_shape=(grid.height, grid.width), transform=grid.transform, fill=0, dtype="uint8").astype(bool); buffered = False
    a = {y: med(aug[y], m) for y in YEARS}
    p18, p25 = med(pub[2018], m), med(pub[2025], m)
    s = {y: (med(spr[y], m) if y in spr else None) for y in YEARS}
    S = p18 is not None and p18 >= 0.50
    L = p18 is not None and p25 is not None and p25 <= p18 - 0.15 and p25 < 0.50
    sub = "" if p18 is None or s[2018] is None else ("spring-sown summer crop" if s[2018] <= 0.30 else "green in May and August")
    a18 = a[2018]; first = ""; persistent = ""
    if a18 is not None:
        hits = [y for y in YEARS[1:] if a[y] is not None and a[y] <= a18 - 0.15]
        if hits:
            first = hits[0]
            persistent = all(a[y] is not None and a[y] <= a18 - 0.15 for y in YEARS if y >= first)
    row = {"group": grp, "osm_record": r["osm_record"], "area_ha_in_box": r["area_ha_in_box"], "pixels_used": int(m.sum()), "inward_buffer": buffered,
           "frac_flag_increase": r["frac_flag_increase"], "frac_flag_decrease": r["frac_flag_decrease"],
           "frac_cos2018_perm": r["frac_cos2018_perm"], "frac_cos2025_perm": r["frac_cos2025_perm"],
           "aug_pub_2018": rr(p18), "aug_pub_2025": rr(p25), "S_summer_green_2018": S, "L_less_aug_2025": L, "S_sublabel": sub,
           "first_drop_year": first, "drop_persistent": persistent}
    row |= {f"aug_{y}": rr(a[y]) for y in YEARS}
    row |= {f"may_{y}": rr(s[y]) for y in YEARS}
    rows.append(row)
    to_ll = Transformer.from_crs(grid.crs.to_string(), "EPSG:4326", always_xy=True).transform
    geo_out.append({"type": "Feature", "properties": {"group": grp, "osm_record": r["osm_record"]},
                    "geometry": mapping(stransform(to_ll, g)),
                    "zoom_anchor_utm": list((gi if not gi.is_empty else g).representative_point().coords[0]) if False else None,
                    })
    # zoom point: point of inward-buffered field closest to centroid
    base = gi if not gi.is_empty else g
    c = g.centroid
    from shapely.ops import nearest_points
    zp = c if base.contains(c) else nearest_points(base, c)[0]
    geo_out[-1]["properties"]["zoom_utm"] = [zp.x, zp.y]
    geo_out[-1]["properties"]["utm_bounds"] = list(g.bounds)
    geo_out[-1]["properties"]["utm_wkt"] = g.wkt

with open(OUT / "T40_fields_ndvi.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
(OUT / "T40_fields.geojson").write_text(json.dumps({"type": "FeatureCollection", "crs_utm": grid.crs.to_string(), "features": geo_out}))
log["scenes"] = {"august_T20": aug_ids, "published_ends": pub_ids, "may": spring_ids}
log["box_median_aug"] = {y: float(np.nanmedian(aug[y])) for y in YEARS}
log["box_median_may"] = {y: float(np.nanmedian(spr[y])) for y in spr}
log["box_median_pub"] = {y: float(np.nanmedian(pub[y])) for y in pub}
log["controls"] = {"detected_new": [r["osm_record"] for r in ctrl_det], "pre2018": [r["osm_record"] for r in ctrl_pre]}
log["timing_s"] = {"catalogue": round(t_cat, 1), "reads": round(t_read, 1), "total": round(time.time() - T0, 1)}
log["versions"] = cs.environment_versions()
(OUT / "T40_ndvi_run.json").write_text(json.dumps(log, indent=1, default=str))
print(json.dumps(log["timing_s"]))
