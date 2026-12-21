"""T10 box selection, implements T10_selection_rule.md exactly. Uses COS2018v4 + geometry only."""
import json, sys, time
import requests
from shapely.geometry import box, shape
from shapely.ops import transform, unary_union
from pyproj import Transformer

item = json.load(open(sys.argv[1]))
out = sys.argv[2]
foot = shape(item["geometry"])
W, H, X0, Y0 = 0.114, 0.090, -8.042, 37.907
to_utm = Transformer.from_crs("EPSG:4326", "EPSG:32629", always_xy=True).transform
OGC = "https://ogcapi.dgterritorio.gov.pt/collections/cos2018v4/items"

import os, hashlib
def fetch(bb):
    cp = "cache_" + "_".join(str(v) for v in bb) + ".json"
    if os.path.exists(cp): return json.load(open(cp))
    feats = _fetch_split(bb); json.dump(feats, open(cp, "w")); return feats
class DeepPage(Exception): pass
def _fetch_split(bb):
    # DGT nginx answers 429 for any offset >= 1000; split the bbox into quadrants and dedupe by id.
    try:
        return _fetch(bb)
    except DeepPage:
        x0, y0, x1, y1 = bb; xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
        seen = {}
        for q in ([x0, y0, xm, ym], [xm, y0, x1, ym], [x0, ym, xm, y1], [xm, ym, x1, y1]):
            for f in _fetch_split(q):
                seen[f["id"]] = f
        return list(seen.values())
def _fetch(bb):
    url, params, feats = OGC, {"f": "json", "limit": 500, "bbox": ",".join(f"{v:.6f}" for v in bb)}, []
    while url:
        if "offset=1000" in url or "offset=1500" in url: raise DeepPage()
        for attempt in range(8):
            try:
                time.sleep(2)
                r = requests.get(url, params=params, timeout=180); r.raise_for_status(); break
            except Exception as e:
                if attempt == 7: raise
                time.sleep(30 * (attempt + 1))
        d = r.json(); feats += d.get("features", [])
        nxt = [l["href"] for l in d.get("links", []) if l.get("rel") == "next"]
        url, params = (nxt[0], None) if nxt else (None, None)
    return feats

rows = []
for k in range(-6, 6):
    for j in range(-3, 12):
        bb = [round(X0 + k * W, 3), round(Y0 + j * H, 3), round(X0 + (k + 1) * W, 3), round(Y0 + (j + 1) * H, 3)]
        g = box(*bb)
        row = {"k": k, "j": j, "bbox": bb}
        if not foot.contains(g):
            continue
        if bb[0] < -8.45:
            row["status"] = "excluded: west of -8.45"; rows.append(row); continue
        if -1 <= k <= 1 and -1 <= j <= 1:
            row["status"] = "excluded: Alqueva box or neighbour"; rows.append(row); continue
        feats = fetch(bb)
        gu = transform(to_utm, g); A = gu.area
        perm = 0.0; parts = []
        for f in feats:
            pg = transform(to_utm, shape(f["geometry"]))
            if not pg.is_valid: pg = pg.buffer(0)
            ix = pg.intersection(gu)
            if ix.is_empty: continue
            parts.append(ix)
            if str(f["properties"]["cos18v4_n4_c"]).startswith("2.2."): perm += ix.area
        cov = unary_union(parts).area / A if parts else 0.0
        row.update({"polygons": len(feats), "cos_coverage": cov, "perm_share": perm / A})
        if cov < 0.99: row["status"] = "excluded: COS coverage < 99%"
        elif not (0.10 <= perm / A <= 0.30): row["status"] = "excluded: share outside 0.10-0.30"
        else: row["status"] = "eligible"
        print(row, flush=True); rows.append(row)
el = [r for r in rows if r["status"] == "eligible"]
el.sort(key=lambda r: (round(abs(r["perm_share"] - 0.20), 4), r["bbox"][1], r["bbox"][0]))
res = {"rule_file": "T10_selection_rule.md", "candidates": rows, "chosen": el[0] if el else None,
       "retrieved_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
json.dump(res, open(out, "w"), indent=1)
print("CHOSEN", res["chosen"])
