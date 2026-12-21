"""Rasterise COS 2025 level-4 class codes onto the box 2 grid (EPSG:32629, 10 m, origin 554080, 4205740; 1008 x 1010)."""
import json, sys
import numpy as np
import rasterio
from rasterio import features
from rasterio.transform import from_origin
from pyproj import Transformer
from shapely.geometry import shape, mapping
from shapely.ops import transform as shp_transform

src, out_npy, codes_json = sys.argv[1], sys.argv[2], sys.argv[3]
H, W = 1008, 1010
T = from_origin(554080, 4205740, 10, 10)
fc = json.load(open(src))["features"]
codes = sorted({f["properties"]["cos25v1_n4_c"] for f in fc})
idx = {c: i + 1 for i, c in enumerate(codes)}
tr = Transformer.from_crs(4326, 32629, always_xy=True).transform
shapes = [(mapping(shp_transform(tr, shape(f["geometry"]))), idx[f["properties"]["cos25v1_n4_c"]]) for f in fc if f["geometry"]]
arr = features.rasterize(shapes, out_shape=(H, W), transform=T, fill=0, dtype="uint16", all_touched=False)
np.save(out_npy, arr)
json.dump({"codes": codes, "index": {str(v): k for k, v in idx.items()}}, open(codes_json, "w"), indent=1)
print("classes", len(codes), "unclassed px", int((arr == 0).sum()), "of", arr.size)
