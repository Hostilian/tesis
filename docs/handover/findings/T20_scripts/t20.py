"""T20: annual peak-summer NDVI series 2018-2025 for the Alqueva box (rule in T20_selection_rule.md).

Usage: python -I t20.py <repo> <outdir>
"""
import csv
import json
import sys
import time
from datetime import date
from pathlib import Path

import numpy as np

REPO = Path(sys.argv[1]).resolve()
OUT = Path(sys.argv[2]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(REPO / "pipeline" / "src"))
import case_study as cs  # noqa: E402

T0 = time.time()
DATA = REPO / "docs/case-study/data/alqueva_olive"
CFG = json.loads((REPO / "pipeline/case_studies/alqueva_olive.json").read_text())
BBOX = CFG["bbox"]
VALID = CFG["valid_scl"]
YEARS = list(range(2018, 2026))
T = 0.30
log = {"rule_file": "T20_selection_rule.md", "years": {}}


def ver(item_id):
    return int(item_id.split("_")[3])


def baseline(p):
    try:
        return float(p.get("s2:processing_baseline") or 0)
    except ValueError:
        return 0.0


# ---------- 1. catalogue ----------
cat = cs.open_catalog()
grid = None
cands_rows = []
picked = {}
for y in YEARS:
    s = cat.search(collections=[cs.COLLECTION], bbox=BBOX,
                   datetime=f"{y}-07-25T00:00:00Z/{y}-09-05T23:59:59Z",
                   query={"eo:cloud_cover": {"lt": 10}}, max_items=500)
    by_acq = {}
    for it in s.items():
        p = it.properties
        if cs._mgrs_tile(p) != "29SNC" or cs._relative_orbit(p) != "037":
            continue
        d = p["datetime"][:10]
        key = (d, p.get("platform"))
        cur = by_acq.get(key)
        rank = (baseline(p), ver(it.id))
        if cur is None or rank > cur[0]:
            by_acq[key] = (rank, it)
    items = [v[1] for v in by_acq.values()]
    items.sort(key=lambda it: (abs((date.fromisoformat(it.properties["datetime"][:10]) - date(y, 8, 15)).days),
                               it.properties["datetime"]))
    if grid is None:
        # Published grid comes from the 2018 before item.
        g_item = cs.fetch_items([CFG["before_item"]])[CFG["before_item"]]
        grid = cs.reference_grid(cs.item_metadata(g_item), BBOX)
    yrows = []
    chosen = None
    for filt, maxcc in (("A", 1.0), ("B", 10.0)):
        for it in items:
            cc = it.properties["eo:cloud_cover"]
            row = next((r for r in yrows if r["id"] == it.id), None)
            if row is None:
                row = {"year": y, "id": it.id, "date": it.properties["datetime"][:10],
                       "cloud": cc, "baseline": it.properties.get("s2:processing_baseline"),
                       "box_valid_share": None}
                yrows.append(row)
            if cc >= maxcc:
                continue
            if row["box_valid_share"] is None:
                meta = cs.item_metadata(it)
                scl = cs.read_band(meta["assets"]["scl"], grid, "nearest")
                row["box_valid_share"] = float(cs.scl_valid_mask(scl, VALID).mean())
            if row["box_valid_share"] >= 0.95:
                chosen = (filt, it)
                break
        if chosen:
            break
    # Completeness only (after the pick): list every R037 item in the window with cloud < 10 %.
    for it in items:
        if not any(r["id"] == it.id for r in yrows):
            yrows.append({"year": y, "id": it.id, "date": it.properties["datetime"][:10],
                          "cloud": it.properties["eo:cloud_cover"],
                          "baseline": it.properties.get("s2:processing_baseline"), "box_valid_share": None})
    for r in yrows:
        if r["box_valid_share"] is None:
            it = next(i for i in items if i.id == r["id"])
            scl = cs.read_band(cs.item_metadata(it)["assets"]["scl"], grid, "nearest")
            r["box_valid_share"] = float(cs.scl_valid_mask(scl, VALID).mean())
    yrows.sort(key=lambda r: r["date"])
    for r in yrows:
        r["picked"] = bool(chosen and r["id"] == chosen[1].id)
        r["filter"] = chosen[0] if r["picked"] else ""
    cands_rows += yrows
    if chosen:
        picked[y] = cs.item_metadata(chosen[1])
    print(y, chosen[1].id if chosen else None, flush=True)

with open(OUT / "T20_scene_candidates.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(cands_rows[0].keys()))
    w.writeheader()
    w.writerows(cands_rows)
log["grid"] = grid.as_dict()
log["picked"] = {y: {k: m[k] for k in ("id", "datetime", "platform", "processing_baseline",
                                        "eo_cloud_cover", "earthsearch_boa_offset_applied", "product_uri")}
                 | {"hrefs": {b: m["assets"][b]["href"] for b in ("red", "nir", "scl")},
                    "offsets": {b: m["assets"][b]["offset"] for b in ("red", "nir")}}
                 for y, m in picked.items()}
log["end_years_match_published"] = {
    "2018": picked.get(2018, {}).get("id") == CFG["before_item"],
    "2025": picked.get(2025, {}).get("id") == CFG["after_item"],
}
t_cat = time.time() - T0

# ---------- 2. NDVI per year ----------
ndvi = {}
for y, m in picked.items():
    obs = cs.load_observation(m, grid, "ndvi", VALID)
    a = np.where(obs.valid, obs.index, np.nan).astype("float32")
    ndvi[y] = a
    log["years"][y] = {"valid_share": float(obs.valid.mean()), "median_ndvi_box": float(np.nanmedian(a))}
# Sensitivity (not the main series): published end scenes in place of the rule picks.
pub = cs.fetch_items([CFG["before_item"], CFG["after_item"]])
ndvi_pub = dict(ndvi)
for y, iid in ((2018, CFG["before_item"]), (2025, CFG["after_item"])):
    obs = cs.load_observation(cs.item_metadata(pub[iid]), grid, "ndvi", VALID)
    ndvi_pub[y] = np.where(obs.valid, obs.index, np.nan).astype("float32")
    log.setdefault("published_end_scenes", {})[y] = {"id": iid, "valid_share": float(obs.valid.mean())}
np.savez_compressed(OUT / "T20_ndvi_stack.npz", **{str(y): v for y, v in ndvi.items()})
t_read = time.time() - T0 - t_cat

# ---------- 3. patches ----------
from pyproj import Transformer  # noqa: E402
from rasterio.features import rasterize  # noqa: E402
from shapely.geometry import shape  # noqa: E402
from shapely.validation import make_valid  # noqa: E402
from shapely.ops import transform as stransform  # noqa: E402

tr = Transformer.from_crs("EPSG:4326", grid.crs.to_string(), always_xy=True).transform
P = json.loads((DATA / "patches.geojson").read_text())["features"]
inc = [f for f in P if f["properties"]["change_class"] == "increase"]
geoms = [make_valid(stransform(tr, shape(f["geometry"]))) for f in inc]
lab = rasterize([(g, i + 1) for i, g in enumerate(geoms)], out_shape=(grid.height, grid.width),
                transform=grid.transform, fill=0, dtype="int32")

# Pixel check: published 2018-2025 increase mask vs rule-scene delta on the same pixels.
if 2018 in ndvi and 2025 in ndvi:
    d = ndvi[2025] - ndvi[2018]
    log["pixel_check"] = {"patch_px": int((lab > 0).sum()),
                          "share_patch_px_delta_gt_t": float(np.nanmean(d[lab > 0] > T))}


def cos_load(name, field):
    feats = json.loads((DATA / name).read_text())["features"]
    return [(make_valid(stransform(tr, shape(f["geometry"]))), f["properties"][field]) for f in feats]


cos18 = cos_load("reference_cos2018v4.geojson", "cos18v4_n4_c")
cos25 = cos_load("reference_cos2025v1.geojson", "cos25v1_n4_c")


def dominant(g, cos):
    best, ba, tot = None, 0.0, 0.0
    for cg, code in cos:
        if not cg.intersects(g):
            continue
        a = cg.intersection(g).area
        tot += a
        if a > ba:
            best, ba = code, a
    return best, (ba / g.area if g.area else 0.0)


def analyse(ndvi):
    rows = []
    pix_first = np.zeros(lab.shape, dtype="int16")  # per-pixel first-crossing year
    base = ndvi.get(2018)
    later = [y for y in YEARS[1:] if y in ndvi]
    for y in reversed(later):
        hit = (ndvi[y] - base) > T
        pix_first[hit & (lab > 0)] = y
    pix_first[lab == 0] = 0

    for i, (f, g) in enumerate(zip(inc, geoms)):
        m = lab == i + 1
        n = int(m.sum())
        med = {}
        for y in YEARS:
            if y not in ndvi or n == 0:
                med[y] = None
                continue
            v = ndvi[y][m]
            ok = np.isfinite(v)
            med[y] = float(np.median(v[ok])) if ok.mean() >= 0.5 else None
        dl = {y: (med[y] - med[2018]) if (med[y] is not None and med[2018] is not None) else None
              for y in YEARS[1:]}
        above = {y: (dl[y] is not None and dl[y] > T) for y in YEARS[1:]}
        first = next((y for y in YEARS[1:] if above[y]), None)
        lost_2025 = False
        if first is None:
            cls = "never"
        elif first == 2025:
            cls = "2025 only"
        else:
            after = [y for y in YEARS[1:] if y > first and dl[y] is not None]
            if all(above[y] for y in after):
                cls = "persistent"
            else:
                cls = "intermittent"
                lost_2025 = not above[2025]
        c18, s18 = dominant(g, cos18)
        c25, s25 = dominant(g, cos25)
        if c25 and c25.startswith("2.2."):
            grp = "already permanent crop 2018" if (c18 and c18.startswith("2.2.")) else "new permanent crop 2025"
        else:
            grp = "not permanent crop 2025"
        r = {"patch_id": f["properties"]["patch_id"], "area_ha": f["properties"]["area_ha"],
             "pixels_rasterised": n, "published_mean_delta": f["properties"]["mean_delta"]}
        r |= {f"ndvi_{y}": (round(med[y], 4) if med[y] is not None else "") for y in YEARS}
        r |= {f"delta_{y}": (round(dl[y], 4) if dl[y] is not None else "") for y in YEARS[1:]}
        r |= {"first_cross_year": first or "", "trajectory_class": cls, "crossed_then_lost_2025": lost_2025,
              "cos2018_n4": c18, "cos2018_share": round(s18, 3), "cos2025_n4": c25, "cos2025_share": round(s25, 3),
              "cos_group": grp}
        rows.append(r)

    return rows, pix_first


rows, pix_first = analyse(ndvi)
rows_pub, pix_first_pub = analyse(ndvi_pub)
d = ndvi_pub[2025] - ndvi_pub[2018]
log["pixel_check_published_ends"] = {"share_patch_px_delta_gt_t": float(np.nanmean(d[lab > 0] > T))}
with open(OUT / "T20_patch_trajectories_published_ends.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows_pub[0].keys()))
    w.writeheader()
    w.writerows(rows_pub)
np.save(OUT / "T20_pixel_first_year_published_ends.npy", pix_first_pub)
with open(OUT / "T20_patch_trajectories.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
np.save(OUT / "T20_pixel_first_year.npy", pix_first)
np.save(OUT / "T20_patch_mask.npy", lab)
log["timing_s"] = {"catalogue_and_scl": round(t_cat, 1), "ndvi_reads": round(t_read, 1),
                   "total": round(time.time() - T0, 1)}
log["versions"] = cs.environment_versions()
log["n_increase_patches"] = len(inc)
(OUT / "T20_run.json").write_text(json.dumps(log, indent=1, default=str))
print(json.dumps(log["timing_s"]), json.dumps(log["end_years_match_published"]))
