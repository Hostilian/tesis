"""T21 data fetch: S2 observations (repo loader) + Landsat bands with georeferencing. Caches to npz."""
import json, sys
from pathlib import Path
import numpy as np
REPO = Path(sys.argv[1]); OUT = Path(sys.argv[2])
sys.path.insert(0, str(REPO))
from pipeline.src import case_study as cs
from pipeline.src import landsat_check as lc
from pipeline.src.provider_pc import fetch_sas_token, sign_href, open_pc_catalog
import rasterio
from rasterio.warp import transform_bounds
from rasterio.windows import from_bounds

res = json.loads((REPO/"docs/case-study/data/neves_corvo_mine/results.json").read_text())
cfgj = json.loads((REPO/"pipeline/case_studies/neves_corvo_mine.json").read_text())
bbox = res["aoi"]["bbox_wgs84"]
ids = [cfgj["before_item"], cfgj["after_item"], cfgj["control_before_item"]]
items = cs.fetch_items(ids)
meta = {i: cs.item_metadata(it) for i, it in items.items()}
grid = cs.reference_grid(meta[ids[0]], bbox)
assert (grid.width, grid.height) == (760, 620)
s2 = {}
info = {"s2": {}, "landsat": {}}
for i in ids:
    ob = cs.load_observation(meta[i], grid, "bsi", cfgj["valid_scl"])
    s2[f"{i}__bsi"] = ob.index; s2[f"{i}__valid"] = ob.valid; s2[f"{i}__scl"] = ob.scl
    for b, arr in ob.bands.items(): s2[f"{i}__{b}"] = arr
    # B8A (nir08, 20 m) for the band test, nearest onto the 10 m grid, same calibration logic
    it = items[i]; a = it.assets["nir08"]; rb = (a.extra_fields.get("raster:bands") or [{}])[0]
    off = cs.effective_offset(float(rb.get("offset", 0.0) or 0.0), bool(it.properties.get("earthsearch:boa_offset_applied")))
    asset = {"href": a.href, "scale": rb["scale"], "offset": off, "nodata": rb.get("nodata", 0)}
    s2[f"{i}__nir08"] = cs.to_reflectance(cs.read_band(asset, grid, "nearest"), asset["scale"], asset["offset"], asset["nodata"])
    info["s2"][i] = {k: meta[i][k] for k in ("datetime", "processing_baseline", "earthsearch_boa_offset_applied")}
    info["s2"][i]["offsets"] = {k: v["offset"] for k, v in meta[i]["assets"].items() if k != "scl"}
    info["s2"][i]["offset_nir08"] = off
info["s2_grid"] = {"crs": str(grid.crs), "transform": list(grid.transform)[:6]}
np.savez_compressed(OUT/"s2.npz", **s2)

# Landsat: same scenes as the published check, read like landsat_check._read_window but keep the transform
token = fetch_sas_token(lc.LANDSAT_COLLECTION)
cat = open_pc_catalog()
coll = cat.get_collection(lc.LANDSAT_COLLECTION)
ls = {}
for name, iid in (("before", "LC08_L2SP_203034_20180814_02_T1"), ("after", "LC08_L2SP_203034_20250817_02_T1")):
    it = coll.get_item(iid)
    for key in ("blue", "red", "nir08", "swir16", "qa_pixel"):
        with cs._gdal_env(), rasterio.open(sign_href(it.assets[key].href, token)) as ds:
            b = transform_bounds("EPSG:4326", ds.crs, *bbox, densify_pts=21)
            win = from_bounds(*b, transform=ds.transform).round_offsets().round_lengths()
            ls[f"{name}__{key}"] = ds.read(1, window=win, boundless=True, fill_value=0)
            tr = ds.window_transform(win); crs = str(ds.crs)
    info["landsat"][name] = {"id": iid, "crs": crs, "transform": list(tr)[:6], "datetime": it.properties["datetime"]}
np.savez_compressed(OUT/"landsat.npz", **ls)
(OUT/"fetch_info.json").write_text(json.dumps(info, indent=1))
print(json.dumps(info, indent=1))
