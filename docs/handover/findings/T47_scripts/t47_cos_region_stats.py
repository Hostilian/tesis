"""T47 Part A stats: COS permanent-crop area in Alentejo NUTS II, 2018 / 2023 / 2025, and new permanent crop
(2.2.x in 2025, not 2.2.x in 2018), by level-4 class. Polygon overlay in EPSG:3763 (PT-TM06).

Usage: python -I t47_cos_region_stats.py <cos region dir> <nuts2.geojson> <outdir>
"""
import json, sys
from collections import defaultdict
from pathlib import Path
from pyproj import Transformer
from shapely import STRtree, make_valid
from shapely.geometry import shape
from shapely.ops import transform as stransform, unary_union

D = Path(sys.argv[1]); NUTS = json.loads(Path(sys.argv[2]).read_text()); OUT = Path(sys.argv[3])
tf = Transformer.from_crs(4326, 3763, always_xy=True).transform
alen = [f for f in NUTS["features"] if f["properties"]["nuts2"] == "Alentejo"][0]
A = make_valid(stransform(tf, shape(alen["geometry"])))
def load(col, key):
    out = []
    for f in json.loads((D / f"{col}_perm_water_alentejo_tiles.geojson").read_text())["features"]:
        c = f["properties"][key]
        if not c.startswith("2.2"):
            continue
        g = make_valid(stransform(tf, shape(f["geometry"])))
        if not g.intersects(A):
            continue
        if not A.contains(g):
            g = g.intersection(A)
        out.append((c, g))
    return out
p18 = load("cos2018v4", "cos18v4_n4_c"); p23 = load("cos2023v1", "cos23_n4_c"); p25 = load("cos2025v1", "cos25v1_n4_c")
res = {"alentejo_area_ha": round(A.area / 1e4), "area_by_class_ha": {}}
for yr, P in (("2018", p18), ("2023", p23), ("2025", p25)):
    d = defaultdict(float)
    for c, g in P:
        d[c] += g.area / 1e4
    res["area_by_class_ha"][yr] = {k: round(v) for k, v in sorted(d.items())}
    res["area_by_class_ha"][yr]["total_2.2"] = round(sum(d.values()))
tree = STRtree([g for _, g in p18])
new = defaultdict(float)
for c, g in p25:
    hits = tree.query(g, predicate="intersects")
    if len(hits):
        g = g.difference(unary_union([p18[i][1] for i in hits]))
    new[c] += g.area / 1e4
res["new_perm_2018_2025_by_2025_class_ha"] = {k: round(v) for k, v in sorted(new.items())}
res["new_perm_2018_2025_total_ha"] = round(sum(new.values()))
tree25 = STRtree([g for _, g in p25]); lost = 0.0
for c, g in p18:
    hits = tree25.query(g, predicate="intersects")
    if len(hits):
        g = g.difference(unary_union([p25[i][1] for i in hits]))
    lost += g.area / 1e4
res["perm_2018_not_perm_2025_ha"] = round(lost)
(OUT / "T47_cos_alentejo.json").write_text(json.dumps(res, indent=1))
print(json.dumps(res, indent=1))
