"""T44 step 1: read the published Sentinel-2 items and COS for one case onto the run grid.
Usage: python -I t44_fetch.py <repo> <manifest.json> <case_id> <out.npz>
Uses the repository's own reader (pipeline/src/case_study.py) at commit 8280ef0, so pixels are
identical to the published run. Saves per-date reflectance-derived indices, SCL, validity and
COS 2018v4 / 2025v1 level-4 class rasters (fetched live from the DGT OGC API)."""
import json, sys
from pathlib import Path
import numpy as np

repo, manifest, case, out = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], Path(sys.argv[4])
sys.path.insert(0, str(repo))
from pipeline.src import case_study as cs, reference_cos as rc

m = json.loads(manifest.read_text())
cfg = m["config"]
items = {}
for it in m["inputs"]:
    for role in it["role"]:
        items[role] = it
grid = cs.reference_grid(items["before"], cfg["bbox"])
assert [round(v, 3) for v in list(grid.transform)[:6]] == m["processing"]["grid"]["transform"], "grid differs"
assert (grid.width, grid.height) == (m["processing"]["grid"]["width"], m["processing"]["grid"]["height"])
vs = cfg["valid_scl"]
arrs = {}
roles = ["before", "after", "control_before"]  # control_after == after (same item)
for role in roles:
    ob = cs.load_observation(items[role], grid, "bsi", vs)
    b = ob.bands
    # NIR/red also loaded for BSI, so NDVI comes for free
    arrs[f"bsi_{role}"] = ob.index.astype("float32")
    arrs[f"ndvi_{role}"] = cs.compute_index("ndvi", b).astype("float32")
    for k in ("blue", "red", "nir", "swir16"):
        arrs[f"{k}_{role}"] = b[k].astype("float32")
    arrs[f"scl_{role}"] = ob.scl.astype("uint8")
    arrs[f"valid_{role}"] = ob.valid
cos = {}
fp = rc.grid_footprint_wgs84(grid)
bb = fp.bounds
for yr, (coll, prefix) in rc.COLLECTIONS.items():
    feats = rc.fetch_features(coll, bb)
    ras, codes = rc.rasterize_classes(feats, prefix, grid)
    arrs[f"cos{yr}"] = ras
    cos[yr] = {"codes": codes, "n_features": len(feats), "collection": coll}
    (out.parent / f"{case}_cos{yr}.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": feats}))
np.savez_compressed(out, **arrs)
meta = {"case": case, "grid": grid.as_dict(), "items": {r: items[r]["id"] for r in items},
        "cos": cos, "fetch_bbox_wgs84": bb}
out.with_suffix(".json").write_text(json.dumps(meta, indent=1))
print(json.dumps(meta)[:800])
