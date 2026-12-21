"""T57 R1: COS masks on a given grid, and eligibility steps 1-4 (T57_rule.md)."""
import json
import numpy as np
from pyproj import Transformer
from rasterio import features as rfeatures
from rasterio.transform import from_origin
from shapely.geometry import shape, mapping
from shapely.ops import transform as shp_transform

PREFIX = {"2018": "cos18v4", "2025": "cos25v1"}
TO32629 = Transformer.from_crs("EPSG:4326", "EPSG:32629", always_xy=True).transform

def load(cell, year):
    return json.load(open(f"/tmp/t57/cos/{cell}_{year}.json"))

def utm_grid(bbox, px=10.0):
    xs, ys = [], []
    for lo, la in ((bbox[0], bbox[1]), (bbox[2], bbox[1]), (bbox[2], bbox[3]), (bbox[0], bbox[3])):
        x, y = TO32629(lo, la); xs.append(x); ys.append(y)
    x0 = np.floor(min(xs) / px) * px; x1 = np.ceil(max(xs) / px) * px
    y0 = np.floor(min(ys) / px) * px; y1 = np.ceil(max(ys) / px) * px
    return from_origin(x0, y1, px, px), int((y1 - y0) / px), int((x1 - x0) / px)

def masks(cell, transform, H, W):
    out = {}
    for year in ("2018", "2025"):
        p = PREFIX[year]; feats = load(cell, year)
        codes = sorted({str(f["properties"][f"{p}_n4_c"]) for f in feats})
        lut = {c: i + 1 for i, c in enumerate(codes)}
        shapes = [(mapping(shp_transform(TO32629, shape(f["geometry"]))), lut[str(f["properties"][f"{p}_n4_c"])]) for f in feats]
        r = rfeatures.rasterize(shapes, out_shape=(H, W), transform=transform, fill=0, dtype="uint16", all_touched=False)
        lut4 = np.array([""] + codes)
        n4 = lut4[r]
        out[year] = {"covered": r > 0, "perm": np.char.startswith(n4.astype(str), "2.2."),
                     "water": np.char.startswith(n4.astype(str), "9."), "ag": np.char.startswith(n4.astype(str), "2."), "n4": n4}
    return out

def eligibility(m):
    c18, c25 = m["2018"], m["2025"]
    cover = float(c18["covered"].mean()); ag = float(c18["ag"].mean()); perm18 = float(c18["perm"].mean())
    D = ~c18["perm"] & ~c18["water"]
    tgt = float((c25["perm"] & D).sum() / max(D.sum(), 1))
    ok = cover >= 0.99 and ag >= 0.60 and 0.10 <= perm18 <= 0.30 and tgt >= 0.03
    return {"coverage_2018": round(cover, 4), "ag_share_2018": round(ag, 4), "perm_share_2018": round(perm18, 4),
            "target_share_D": round(tgt, 4), "D_px": int(D.sum()), "eligible_1_to_4": bool(ok)}
