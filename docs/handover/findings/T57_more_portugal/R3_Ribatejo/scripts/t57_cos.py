"""T57 step 1: COS 2018 v4 and COS 2025 v1 for candidate boxes in R3 Ribatejo window; eligibility per T57_rule.md."""
import json, os, sys, time
import requests
from shapely.geometry import box, shape
from shapely.ops import transform, unary_union
from pyproj import Transformer

OUTDIR = sys.argv[1]; os.makedirs(OUTDIR, exist_ok=True)
W, H, X0, Y0 = 0.114, 0.090, -8.042, 37.907
WIN = (-8.85, -8.45, 38.95, 39.35)  # lon0, lon1, lat0, lat1
to_utm = Transformer.from_crs("EPSG:4326", "EPSG:32629", always_xy=True).transform
CACHE = os.path.join(OUTDIR, "cos_cache"); os.makedirs(CACHE, exist_ok=True)
COLL = {"cos2018v4": "cos18v4", "cos2025v1": "cos25v1"}

def _fetch(url, params, bb):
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
    return feats

class DeepPage(Exception): pass

def fetch_split(coll, bb):
    url = f"https://ogcapi.dgterritorio.gov.pt/collections/{coll}/items"
    params = {"f": "json", "limit": 500, "bbox": ",".join(f"{v:.6f}" for v in bb)}
    try:
        return _fetch(url, params, bb)
    except DeepPage:
        x0, y0, x1, y1 = bb; xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
        seen = {}
        for q in ([x0, y0, xm, ym], [xm, y0, x1, ym], [x0, ym, xm, y1], [xm, ym, x1, y1]):
            for f in fetch_split(coll, q):
                seen[f["id"]] = f
        return list(seen.values())

def fetch(coll, bb):
    cp = os.path.join(CACHE, f"{coll}_" + "_".join(f"{v:.3f}" for v in bb) + ".json")
    if os.path.exists(cp):
        return json.load(open(cp))
    feats = fetch_split(coll, bb)
    json.dump(feats, open(cp, "w"))
    return feats

rows = []
for k in range(-12, 4):
    for j in range(8, 22):
        bb = [round(X0 + k * W, 3), round(Y0 + j * H, 3), round(X0 + (k + 1) * W, 3), round(Y0 + (j + 1) * H, 3)]
        if not (bb[0] >= WIN[0] - 1e-9 and bb[2] <= WIN[1] + 1e-9 and bb[1] >= WIN[2] - 1e-9 and bb[3] <= WIN[3] + 1e-9):
            continue
        row = {"k": k, "j": j, "bbox": bb}
        g = box(*bb); gu = transform(to_utm, g); A = gu.area
        f18 = fetch("cos2018v4", bb); f25 = fetch("cos2025v1", bb)
        p18 = lambda f: f["properties"]["cos18v4_n4_c"]
        l1 = lambda f: str(f["properties"]["cos18v4_n1_c"])
        parts, perm18, ag18, wat18, perm18_geoms, wat18_geoms = [], [], 0.0, 0.0, [], []
        for f in f18:
            pg = transform(to_utm, shape(f["geometry"]))
            if not pg.is_valid: pg = pg.buffer(0)
            ix = pg.intersection(gu)
            if ix.is_empty: continue
            parts.append(ix)
            if str(p18(f)).startswith("2.2."): perm18_geoms.append(ix)
            if l1(f) == "2": ag18 += ix.area
            if l1(f) == "9": wat18_geoms.append(ix)
        cov = unary_union(parts).area / A if parts else 0.0
        perm18_u = unary_union(perm18_geoms) if perm18_geoms else None
        wat18_u = unary_union(wat18_geoms) if wat18_geoms else None
        perm18_area = perm18_u.area if perm18_u is not None else 0.0
        wat18_area = wat18_u.area if wat18_u is not None else 0.0
        # D = box minus COS2018 permanent crop minus COS2018 water (polygon level, for eligibility only)
        D = gu
        if perm18_u is not None: D = D.difference(perm18_u)
        if wat18_u is not None: D = D.difference(wat18_u)
        t25 = []
        for f in f25:
            if not str(f["properties"]["cos25v1_n4_c"]).startswith("2.2."): continue
            pg = transform(to_utm, shape(f["geometry"]))
            if not pg.is_valid: pg = pg.buffer(0)
            ix = pg.intersection(D)
            if not ix.is_empty: t25.append(ix)
        tgt_area = unary_union(t25).area if t25 else 0.0
        target_share = tgt_area / D.area if D.area > 0 else 0.0
        row.update({"n_cos18": len(f18), "n_cos25": len(f25), "cos_coverage": round(cov, 5),
                    "ag_share_2018": round(ag18 / A, 4), "perm_share_2018": round(perm18_area / A, 4),
                    "water_share_2018": round(wat18_area / A, 4), "D_share": round(D.area / A, 4),
                    "target_share_D": round(target_share, 4)})
        cs = []
        if cov < 0.99: cs.append("coverage<99%")
        if ag18 / A < 0.60: cs.append("ag<0.60")
        if not (0.10 <= perm18_area / A <= 0.30): cs.append("perm18 outside 0.10-0.30")
        if target_share < 0.03: cs.append("target<0.03")
        row["status"] = "eligible_COS_rules" if not cs else "excluded: " + "; ".join(cs)
        print(json.dumps(row), flush=True)
        rows.append(row)
json.dump(rows, open(os.path.join(OUTDIR, "cos_candidates.json"), "w"), indent=1)
print("n boxes", len(rows), "eligible(COS)", sum(r["status"] == "eligible_COS_rules" for r in rows))
