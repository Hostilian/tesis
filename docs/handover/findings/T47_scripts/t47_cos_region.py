"""T47 Part A: COS 2018 v4 / 2023 v1 / 2025 v1 permanent crop (and water) polygons for the Alentejo NUTS II
bounding box, fetched as 0.3 degree tiles in parallel (keyset paging per tile), de-duplicated by ogc_fid.
A tile's numberMatched is checked against what was paged; polygons that cross tile edges are kept once.

Usage: python -I t47_cos_region.py <outdir>
"""
import json, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
import requests

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
BASE = "https://ogcapi.dgterritorio.gov.pt/collections"
COLS = [("cos2018v4", "cos18v4_n2_c = '22' OR cos18v4_n1_c = '9'"),
        ("cos2025v1", "cos25v1_n2_c = '22' OR cos25v1_n1_c = '9'"),
        ("cos2023v1", "cos23_n4_c LIKE '2.2%' OR cos23_n4_c LIKE '9%'")]
LON = np.round(np.arange(-9.1, -6.9 + 1e-9, 0.3), 3); LAT = np.round(np.arange(37.3, 39.7 + 1e-9, 0.3), 3)
TILES = [(a, b, min(a + 0.3, -6.9), min(b + 0.3, 39.7)) for a in LON[:-1].tolist() + ([LON[-1]] if LON[-1] < -6.9 else []) for b in LAT[:-1].tolist() + ([LAT[-1]] if LAT[-1] < 39.7 else [])]


def get(s, url, params):
    for a in range(12):
        try:
            r = s.get(url, params=params, timeout=180)
            if r.status_code == 200:
                return r.json()
        except requests.RequestException:
            pass
        time.sleep(4 * (a + 1))
    raise RuntimeError(f"failed {url} {params}")


def tile(args):
    col, filt, t = args
    s = requests.Session(); bbox = ",".join(f"{v:.3f}" for v in t); url = f"{BASE}/{col}/items"
    exp = get(s, url, {"f": "json", "limit": 1, "bbox": bbox, "filter": filt, "filter-lang": "cql2-text"})["numberMatched"]
    feats, last = [], 0
    while len(feats) < exp:
        d = get(s, url, {"f": "json", "limit": 1000, "bbox": bbox, "sortby": "ogc_fid",
                         "filter": f"({filt}) AND ogc_fid > {last}", "filter-lang": "cql2-text"})
        if not d["features"]:
            break
        feats += d["features"]; last = max(f["properties"]["ogc_fid"] for f in d["features"])
    if len(feats) != exp:
        raise RuntimeError(f"{col} {bbox}: {len(feats)} != {exp}")
    return col, bbox, exp, feats


log = {"tiles": len(TILES), "per_tile": {}}
T0 = time.time()
for col, filt in COLS:
    t = time.time(); allf = {}
    with ThreadPoolExecutor(6) as ex:
        for c, bbox, exp, feats in ex.map(tile, [(col, filt, tt) for tt in TILES]):
            log["per_tile"][f"{c} {bbox}"] = exp
            for f in feats:
                allf[f["properties"]["ogc_fid"]] = f
    (OUT / f"{col}_perm_water_alentejo_tiles.geojson").write_text(
        json.dumps({"type": "FeatureCollection", "features": list(allf.values())}))
    log[col] = {"filter": filt, "unique_features": len(allf), "s": round(time.time() - t, 1)}
    print(col, len(allf), round(time.time() - t, 1), flush=True)
log["fetched_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
(OUT / "T47_cos_region_fetch.json").write_text(json.dumps(log, indent=1))
