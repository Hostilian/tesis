"""T47: fetch COS 2018 v4 and COS 2025 v1 permanent crop (level-2 '22') and water (level-1 '9') polygons
for the Alentejo NUTS II bounding box from the DGT OGC API, with keyset paging (sortby ogc_fid + CQL2
'ogc_fid > N', as in the T19 patch), and the Alentejo NUTS II polygon (CAOP 2025).

Usage: python -I t47_cos_fetch.py <outdir> [bbox lon0,lat0,lon1,lat1] [tag] [collections, comma-separated]
Default bbox = Alentejo NUTS II bounding box (tag alentejo_bbox).
"""
import json, sys, time
from pathlib import Path
import requests

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
BASE = "https://ogcapi.dgterritorio.gov.pt/collections"
BBOX = sys.argv[2] if len(sys.argv) > 2 else "-9.1,37.3,-6.9,39.7"
TAG = sys.argv[3] if len(sys.argv) > 3 else "alentejo_bbox"
S = requests.Session()


def get(url, params):
    for a in range(10):
        try:
            r = S.get(url, params=params, timeout=180)
            if r.status_code == 200:
                return r.json()
        except requests.RequestException as e:
            print("retry", a, type(e).__name__, flush=True)
        time.sleep(5 * (a + 1))
    raise SystemExit(f"failed: {url} {params}")


def fetch(col, filt, bbox=BBOX):
    url = f"{BASE}/{col}/items"
    first = get(url, {"f": "json", "limit": 1, "bbox": bbox, "filter": filt, "filter-lang": "cql2-text"})
    expected = first["numberMatched"]
    feats, last = [], 0
    while True:
        d = get(url, {"f": "json", "limit": 1000, "bbox": bbox, "sortby": "ogc_fid",
                      "filter": f"({filt}) AND ogc_fid > {last}", "filter-lang": "cql2-text"})
        fs = d["features"]
        if not fs:
            break
        feats += fs
        last = max(f["properties"]["ogc_fid"] for f in fs)
        print(col, len(feats), "/", expected, flush=True)
    if len(feats) != expected or len({f["properties"]["ogc_fid"] for f in feats}) != expected:
        raise SystemExit(f"{col}: got {len(feats)} features, expected {expected}")
    return feats, expected


log = {}
COLS = [("cos2018v4", "cos18v4_n2_c = '22' OR cos18v4_n1_c = '9'"),
        ("cos2025v1", "cos25v1_n2_c = '22' OR cos25v1_n1_c = '9'"),
        ("cos2023v1", "cos23_n4_c LIKE '2.2%' OR cos23_n4_c LIKE '9%'")]  # COS 2023 has only level-4 codes
if len(sys.argv) > 4:
    COLS = [c for c in COLS if c[0] in sys.argv[4].split(",")]
for col, filt in COLS:
    t = time.time()
    feats, n = fetch(col, filt)
    (OUT / f"{col}_perm_water_{TAG}.geojson").write_text(
        json.dumps({"type": "FeatureCollection", "features": feats}))
    log[col] = {"filter": filt, "bbox": BBOX, "n": n, "s": round(time.time() - t, 1)}
d = get(f"{BASE}/nuts2/items", {"f": "json", "limit": 50})
(OUT / "nuts2.geojson").write_text(json.dumps(d))
log["nuts2"] = [f["properties"] for f in d["features"]]
log["fetched_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
(OUT / (f"T47_cos_fetch_{TAG}" + (f"_{sys.argv[4].replace(',', '_')}" if len(sys.argv) > 4 else "") + ".json")).write_text(json.dumps(log, indent=1, ensure_ascii=False))
print(json.dumps(log, ensure_ascii=False)[:2000])
