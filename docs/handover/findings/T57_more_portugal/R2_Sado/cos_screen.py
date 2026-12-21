"""T57 step 1: COS screen for R2 candidate boxes (T57_rule.md 'Eligibility' 1-4). Polygon-area shares in EPSG:32629."""
import json, sys, time, os
import requests
from shapely.geometry import box, shape
from shapely.ops import transform, unary_union  # noqa
from pyproj import Transformer

OUT = sys.argv[1]
W, H, X0, Y0 = 0.114, 0.090, -8.042, 37.907
to_utm = Transformer.from_crs("EPSG:4326", "EPSG:32629", always_xy=True).transform
CACHE = "/tmp/t57/cos/cache"; os.makedirs(CACHE, exist_ok=True)

class DeepPage(Exception): pass

def fetch(coll, bb):
    """Split the bbox when DGT would need offset >= 1000 (its nginx returns 429), dedupe by id."""
    try:
        return _fetch(coll, bb)
    except DeepPage:
        x0, y0, x1, y1 = bb; xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
        seen = {}
        for q in ([x0, y0, xm, ym], [xm, y0, x1, ym], [x0, ym, xm, y1], [xm, ym, x1, y1]):
            for f in fetch(coll, q):
                seen[f["id"]] = f
        return list(seen.values())

def _fetch(coll, bb):
    cp = f"{CACHE}/{coll}_" + "_".join(str(v) for v in bb) + ".json"
    if os.path.exists(cp):
        return json.load(open(cp))
    url = f"https://ogcapi.dgterritorio.gov.pt/collections/{coll}/items"
    params = {"f": "json", "limit": 500, "bbox": ",".join(f"{v:.6f}" for v in bb)}
    feats = []
    while url:
        if "offset=1000" in url or "offset=1500" in url:
            raise DeepPage()
        for attempt in range(8):
            try:
                time.sleep(2)
                r = requests.get(url, params=params, timeout=180); r.raise_for_status(); break
            except Exception:
                if attempt == 7: raise
                time.sleep(30 * (attempt + 1))
        d = r.json(); feats += d.get("features", [])
        nxt = [l["href"] for l in d.get("links", []) if l.get("rel") == "next"]
        url, params = (nxt[0], None) if nxt else (None, None)
    json.dump(feats, open(cp, "w"))
    return feats

def shares(coll, prefix, gu, A):
    feats = fetch(coll, BB)
    parts = {"all": [], "perm": [], "ag": [], "water": []}
    cls = {}
    for f in feats:
        pg = transform(to_utm, shape(f["geometry"]))
        if not pg.is_valid: pg = pg.buffer(0)
        ix = pg.intersection(gu)
        if ix.is_empty: continue
        p = f["properties"]; n4 = str(p[f"{prefix}_n4_c"]); n1 = str(p[f"{prefix}_n1_c"])
        parts["all"].append(ix)
        if n4.startswith("2.2."): parts["perm"].append(ix)
        if n1 == "2": parts["ag"].append(ix)
        if n1 == "9": parts["water"].append(ix)
        cls[n4] = cls.get(n4, 0) + ix.area
        cls.setdefault("_pieces", []).append((n4, ix))
    return {"cov": unary_union(parts["all"]).area / A if parts["all"] else 0.0,
            "perm": sum(x.area for x in parts["perm"]) / A,
            "ag": unary_union(parts["ag"]).area / A if parts["ag"] else 0.0,
            "water": unary_union(parts["water"]).area / A if parts["water"] else 0.0,
            "pieces": cls.pop("_pieces")}, feats

CANDS = [(-6, 2), (-5, 2), (-6, 3), (-5, 3)]  # R2 window lon -8.75..-8.45, lat 38.00..38.35
res = []
for i, j in CANDS:
    bb = [round(X0 + i * W, 3), round(Y0 + j * H, 3), round(X0 + (i + 1) * W, 3), round(Y0 + (j + 1) * H, 3)]
    BB = bb
    g = box(*bb); gu = transform(to_utm, g); A = gu.area
    s18, f18 = shares("cos2018v4", "cos18v4", gu, A)
    s25, f25 = shares("cos2025v1", "cos25v1", gu, A)
    # D: not perm 2018 and not water 2018; target: perm 2025 inside D (polygon-area screen)
    perm18_u = unary_union([x for n4, x in s18["pieces"] if n4.startswith("2.2.")]) if s18["pieces"] else None
    water18_u = unary_union([x for n4, x in s18["pieces"] if n4.startswith("9.")]) if s18["pieces"] else None
    excl = unary_union([u for u in [perm18_u, water18_u] if u is not None]) if (perm18_u or water18_u) else None
    D = gu.difference(excl) if excl is not None else gu
    perm25_u = unary_union([x for n4, x in s25["pieces"] if n4.startswith("2.2.")])
    tgt = perm25_u.intersection(D).area / A
    row = {"i": i, "j": j, "bbox": bb, "polys18": len(f18), "polys25": len(f25),
           "cov18": round(s18["cov"], 4), "cov25": round(s25["cov"], 4), "ag18": round(s18["ag"], 4),
           "perm18": round(s18["perm"], 4), "water18": round(s18["water"], 4), "target_share_of_box": round(tgt, 4),
           "D_share_of_box": round(D.area / A, 4)}
    reasons = []
    if s18["cov"] < 0.99 or s25["cov"] < 0.99: reasons.append("COS coverage < 0.99")
    if s18["ag"] < 0.60: reasons.append("agriculture share < 0.60")
    if not (0.10 <= s18["perm"] <= 0.30): reasons.append("perm18 share outside 0.10-0.30")
    if tgt < 0.03: reasons.append("target share < 0.03")
    row["status"] = "eligible" if not reasons else "excluded: " + "; ".join(reasons)
    print(json.dumps(row, ensure_ascii=False), flush=True)
    res.append(row)
json.dump({"rule": "T57_rule.md", "candidates": res, "retrieved_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())},
          open(OUT, "w"), indent=1, ensure_ascii=False)
