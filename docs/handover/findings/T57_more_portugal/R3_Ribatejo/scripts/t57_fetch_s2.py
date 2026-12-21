"""T57 step 2: Sentinel-2 scene rule (T57_rule.md, as T51_scripts/t51_fetch_s2.py) for eligible boxes in pre-registered order.
Usage: python -I t57_fetch_s2.py <repo> <order.json> <outdir>
Keeps the first box in order that passes the scene rule for all 9 layers; stops after it (one box per region).
"""
import json, sys, time
from datetime import date
from pathlib import Path
import numpy as np
import rasterio
from rasterio.warp import transform_bounds

REPO, ORDER, OUT = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(REPO / "pipeline" / "src"))
import case_study as cs  # noqa: E402

VALID = [4, 5, 6]; T0 = time.time()
cat = cs.open_catalog()

def ver(i): return int(i.split("_")[3])
def baseline(p):
    try: return float(p.get("s2:processing_baseline") or 0)
    except ValueError: return 0.0

def search(bbox, d0, d1, maxcc=10):
    s = cat.search(collections=[cs.COLLECTION], bbox=bbox, datetime=f"{d0}T00:00:00Z/{d1}T23:59:59Z",
                   query={"eo:cloud_cover": {"lt": maxcc}}, max_items=1000)
    return list(s.items())

def choose_tile(bbox):
    cx, cy = (bbox[0] + bbox[2]) / 2, (bbox[1] + bbox[3]) / 2
    seen, rows = {}, []
    for it in search(bbox, "2025-07-25", "2025-09-05", 100):
        t = cs._mgrs_tile(it.properties)
        if t in seen: continue
        meta = cs.item_metadata(it)
        with cs._gdal_env(), rasterio.open(meta["assets"]["red"]["href"]) as ds:
            b = transform_bounds("EPSG:4326", ds.crs, *bbox, densify_pts=21)
            inside = b[0] >= ds.bounds.left and b[2] <= ds.bounds.right and b[1] >= ds.bounds.bottom and b[3] <= ds.bounds.top
            tb = transform_bounds(ds.crs, "EPSG:4326", *ds.bounds, densify_pts=21)
        dist = ((tb[0] + tb[2]) / 2 - cx) ** 2 + ((tb[1] + tb[3]) / 2 - cy) ** 2
        seen[t] = (meta, inside, dist)
        rows.append({"tile": t, "box_inside_tile_grid": inside, "centre_dist_deg2": round(dist, 5)})
    ok = [(v[2], t) for t, v in seen.items() if v[1]]
    if not ok: return None, None, rows
    t = min(ok)[1]
    return t, cs.reference_grid(seen[t][0], bbox), rows

def pick(bbox, tile, grid, d0, d1, target):
    by = {}
    for it in search(bbox, d0, d1, 10):
        p = it.properties
        if cs._mgrs_tile(p) != tile: continue
        key = (p["datetime"][:10], p.get("platform"))
        rank = (baseline(p), ver(it.id))
        if key not in by or rank > by[key][0]: by[key] = (rank, it)
    items = sorted((v[1] for v in by.values()),
                   key=lambda it: (abs((date.fromisoformat(it.properties["datetime"][:10]) - target).days), it.properties["datetime"]))
    tried = []
    for filt, maxcc in (("A", 1.0), ("B", 10.0)):
        for it in items:
            cc = it.properties["eo:cloud_cover"]
            if cc >= maxcc: continue
            rec = next((r for r in tried if r["id"] == it.id), None)
            if rec is None:
                meta = cs.item_metadata(it)
                scl = cs.read_band(meta["assets"]["scl"], grid, "nearest")
                rec = {"id": it.id, "date": it.properties["datetime"][:10], "cloud": cc,
                       "orbit": cs._relative_orbit(it.properties), "box_valid_share": float(cs.scl_valid_mask(scl, VALID).mean()), "meta": meta}
                tried.append(rec)
            if rec["box_valid_share"] >= 0.95:
                return rec, filt, [{k: v for k, v in r.items() if k != "meta"} for r in tried]
    return None, None, [{k: v for k, v in r.items() if k != "meta"} for r in tried]

ORD = json.loads(ORDER.read_text())
log = {"rule": "T57_rule.md", "boxes": [], "skipped": [], "commit": cs.git_state(REPO)}
kept = None
for c in ORD["order"]:
    name, bbox = c["cell"], c["bbox"]
    tile, grid, trows = choose_tile(bbox)
    if tile is None:
        log["skipped"].append({"cell": name, "reason": "no tile grid contains the box", "tiles": trows}); continue
    layers, fails, cand = {}, None, {}
    specs = [(f"ann{y}", f"{y}-07-25", f"{y}-09-05", date(y, 8, 15)) for y in range(2018, 2026)]
    specs.append(("may2025", "2025-05-01", "2025-06-15", date(2025, 5, 23)))
    for lay, d0, d1, tg in specs:
        rec, filt, tried = pick(bbox, tile, grid, d0, d1, tg)
        cand[lay] = tried
        if rec is None:
            fails = lay; break
        layers[lay] = (rec, filt)
    if fails:
        log["skipped"].append({"cell": name, "tile": tile, "reason": f"scene rule failed for {fails}", "candidates": cand}); continue
    arrs = {}
    for lay, (rec, _) in layers.items():
        obs = cs.load_observation(rec["meta"], grid, "bsi", VALID)
        for b in ("blue", "red", "nir", "swir16"):
            arrs[f"{lay}_{b}"] = np.where(obs.valid, obs.bands[b], np.nan).astype("float32")
        arrs[f"{lay}_valid"] = obs.valid
        if lay in ("ann2018", "ann2025"):
            arrs[f"water_{lay}"] = obs.scl == 6
    for b in ("blue", "red", "nir", "swir16", "valid"):
        arrs[f"pub2018_{b}"] = arrs[f"ann2018_{b}"]; arrs[f"pub2025_{b}"] = arrs[f"ann2025_{b}"]
    arrs["water_pub2018"] = arrs.pop("water_ann2018"); arrs["water_pub2025"] = arrs.pop("water_ann2025")
    np.savez_compressed(OUT / f"{name}_bands.npz", **arrs)
    log["boxes"].append({"cell": name, "bbox": bbox, "tile": tile, "tiles_considered": trows, "grid": grid.as_dict(),
                         "layers": {k: {"id": r["id"], "date": r["date"], "cloud": r["cloud"], "orbit": r["orbit"],
                                        "box_valid_share": r["box_valid_share"], "filter": f,
                                        "processing_baseline": r["meta"]["processing_baseline"],
                                        "boa_offset_applied": r["meta"]["earthsearch_boa_offset_applied"]}
                                    for k, (r, f) in layers.items()},
                         "candidates": cand})
    kept = c
    print("kept", name, tile, round(time.time() - T0), flush=True)
    break
log["runtime_s"] = round(time.time() - T0); log["versions"] = cs.environment_versions()
(OUT / "T57_scenes.json").write_text(json.dumps(log, indent=1, default=str))
print("done", kept["cell"] if kept else None)
