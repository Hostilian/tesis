"""T32 secondary checks on the Aljustrel run (not part of the pre-registered result).
Usage: python -I t32_mining.py <repo> <run_dir> <out_json> [case_id, default aljustrel_mine]
Rasterises COS 2018v4/2025v1 mining (1.6.*) on the run grid and reports, inside COS mining,
the BSI delta (centred, as published, and raw = centred + raw_median) and flagged shares at
the run threshold (0.075) and at the Neves threshold (0.05). Also per mining polygon (2025)."""
import json, sys
from pathlib import Path
import numpy as np, rasterio
from rasterio.features import rasterize
from shapely.geometry import shape, mapping
from shapely.ops import transform as stf
from pyproj import Transformer

repo, run_dir, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
case = sys.argv[4] if len(sys.argv) > 4 else "aljustrel_mine"
pub = repo / "docs/case-study/data" / case
res = json.loads((pub / "results.json").read_text())
raw_med = res["delta_centering"]["raw_median_delta_main"]
with rasterio.open(run_dir / "delta_bsi.tif") as ds:
    d = ds.read(1).astype("float64"); tr = ds.transform; shp = ds.shape; crs = ds.crs
    if ds.nodata is not None: d[d == ds.nodata] = np.nan
to_utm = Transformer.from_crs("EPSG:4326", crs, always_xy=True).transform

def polys(year):
    g = json.loads((pub / f"reference_cos{year}.geojson").read_text())
    key = [k for k in g["features"][0]["properties"] if k.endswith("_n4_c")][0]
    return [(stf(to_utm, shape(f["geometry"])), f["properties"][key]) for f in g["features"]]

def mask(pl):
    if not pl: return np.zeros(shp, bool)
    return rasterize([(mapping(p), 1) for p in pl], out_shape=shp, transform=tr, fill=0).astype(bool)

p18, p25 = polys("2018v4"), polys("2025v1")
m18 = mask([p for p, c in p18 if c.startswith("1.6")])
m25 = mask([p for p, c in p25 if c.startswith("1.6")])
valid = np.isfinite(d)
raw = d + raw_med

def stats(sel, name):
    s = sel & valid
    o = {"group": name, "valid_px": int(s.sum()), "area_ha": round(s.sum() / 100, 2)}
    if s.sum() == 0: return o
    for lab, arr in (("centred", d), ("raw", raw)):
        v = arr[s]
        o[f"{lab}_median"] = round(float(np.median(v)), 4)
        for t in (0.05, 0.075):
            o[f"{lab}_inc_share_t{t}"] = round(float((v > t).mean()), 4)
            o[f"{lab}_dec_share_t{t}"] = round(float((v < -t).mean()), 4)
    return o

rows = [stats(m25, "mining_2025 (1.6.x)"), stats(m18 & m25, "mining_2018_and_2025"),
        stats(m25 & ~m18, "new_mining_2025"), stats(m18 & ~m25, "mining_2018_only"),
        stats(~m25 & ~m18, "not_mining_either_year")]
per = []
for i, (p, c) in enumerate(p25):
    if not c.startswith("1.6"): continue
    r = stats(mask([p]), f"poly25_{i}_{c}")
    ll = stf(Transformer.from_crs(crs, "EPSG:4326", always_xy=True).transform, p).centroid
    r.update(cos2025=c, centroid_lonlat=[round(ll.x, 5), round(ll.y, 5)],
             poly_area_ha=round(p.area / 1e4, 2))
    per.append(r)
json.dump({"run_id": res["run_id"], "raw_median_delta_main": raw_med, "groups": rows,
           "mining_polygons_2025": per,
           "mining_polygons_2018": sum(c.startswith("1.6") for _, c in p18),
           "note": "secondary check, written after the pre-registered run; raw = centred + raw median"},
          open(out, "w"), indent=1)
for r in rows + per: print(r)
