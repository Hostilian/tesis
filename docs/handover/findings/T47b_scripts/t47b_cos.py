"""T47b step 2: all COS 2018 v4 / 2025 v1 polygons (every class) and the Alentejo NUTS II polygon for W2,
fetched in 0.1 degree tiles in parallel (keyset paging, count-checked per tile, de-duplicated by ogc_fid).

Usage: python -I t47b_cos.py <outdir>
"""
import json, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
import requests

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
BASE = "https://ogcapi.dgterritorio.gov.pt/collections"
LO, LA = np.round(np.arange(-8.56, -7.96, 0.1), 3), np.round(np.arange(37.30, 37.87, 0.1), 3)
TILES = [(a, b, min(a + 0.1, -7.96), min(b + 0.1, 37.87)) for a in LO for b in LA]


def get(s, url, params):
    for k in range(12):
        try:
            r = s.get(url, params=params, timeout=180)
            if r.status_code == 200:
                return r.json()
        except requests.RequestException:
            pass
        time.sleep(4 * (k + 1))
    raise RuntimeError(f"failed {url} {params}")


def tile(args):
    col, t = args
    s = requests.Session(); bb = ",".join(f"{v:.3f}" for v in t); url = f"{BASE}/{col}/items"
    exp = get(s, url, {"f": "json", "limit": 1, "bbox": bb})["numberMatched"]
    feats, last = [], 0
    while len(feats) < exp:
        d = get(s, url, {"f": "json", "limit": 1000, "bbox": bb, "sortby": "ogc_fid", "filter": f"ogc_fid > {last}", "filter-lang": "cql2-text"})
        if not d["features"]:
            break
        feats += d["features"]; last = max(f["properties"]["ogc_fid"] for f in d["features"])
    if len(feats) != exp:
        raise RuntimeError(f"{col} {bb} {len(feats)} != {exp}")
    return feats


log = {}
for col in ("cos2018v4", "cos2025v1"):
    t0 = time.time(); allf = {}
    with ThreadPoolExecutor(6) as ex:
        for fs in ex.map(tile, [(col, t) for t in TILES]):
            for f in fs:
                allf[f["properties"]["ogc_fid"]] = f
    (OUT / f"{col}_W2.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": list(allf.values())}))
    log[col] = {"unique": len(allf), "s": round(time.time() - t0, 1)}
    print(col, log[col], flush=True)
d = get(requests.Session(), f"{BASE}/nuts2/items", {"f": "json", "limit": 50})
(OUT / "nuts2.geojson").write_text(json.dumps(d))
log["tiles"] = len(TILES); log["fetched_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
(OUT / "T47b_cos_fetch.json").write_text(json.dumps(log, indent=1))
