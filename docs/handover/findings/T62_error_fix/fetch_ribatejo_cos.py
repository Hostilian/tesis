"""T62: fetch DGT COS 2018v4 and 2025v1 for the Ribatejo R3 box (same bbox and cache names as T59 expects)."""
import json, os, re, sys, time
import requests
class DeepPage(Exception): pass
CACHE = "/tmp/t62/cos/cos_cache"
BB = [-8.726, 39.167, -8.612, 39.257]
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
for coll in ["cos2018v4", "cos2025v1"]:
    cp = os.path.join(CACHE, f"{coll}_" + "_".join(f"{v:.3f}" for v in BB) + ".json")
    feats = fetch_split(coll, BB)
    json.dump(feats, open(cp, "w"))
    print(coll, len(feats), cp, flush=True)
