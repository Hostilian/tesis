"""T57 step 1 (R1 Mira): fetch COS 2018v4 and 2025v1 polygons for the 8 candidate boxes in the window.
Splitting logic copied from T10_data/select_box.py (DGT returns 429 for offset >= 1000)."""
import json, os, sys, time
import requests
OGC = "https://ogcapi.dgterritorio.gov.pt/collections/{}/items"
OUT = "/tmp/t57/cos"
class DeepPage(Exception): pass
def _fetch(coll, bb):
    url, params, feats = OGC.format(coll), {"f": "json", "limit": 500, "bbox": ",".join(f"{v:.6f}" for v in bb)}, []
    while url:
        if "offset=1000" in url or "offset=1500" in url: raise DeepPage()
        for attempt in range(8):
            try:
                time.sleep(2); r = requests.get(url, params=params, timeout=180); r.raise_for_status(); break
            except Exception:
                if attempt == 7: raise
                time.sleep(30 * (attempt + 1))
        d = r.json(); feats += d.get("features", [])
        nxt = [l["href"] for l in d.get("links", []) if l.get("rel") == "next"]
        url, params = (nxt[0], None) if nxt else (None, None)
    return feats
def fetch(coll, bb):
    try:
        return _fetch(coll, bb)
    except DeepPage:
        x0, y0, x1, y1 = bb; xm, ym = (x0 + x1) / 2, (y0 + y1) / 2; seen = {}
        for q in ([x0, y0, xm, ym], [xm, y0, x1, ym], [x0, ym, xm, y1], [xm, ym, x1, y1]):
            for f in fetch(coll, q): seen[f["id"]] = f
        return list(seen.values())
boxes = []
for i in (-6, -5):
    for j in (-5, -4, -3, -2):
        lon0 = round(-8.042 + 0.114 * i, 3); lat0 = round(37.907 + 0.090 * j, 3)
        bb = [lon0, lat0, round(lon0 + 0.114, 3), round(lat0 + 0.090, 3)]
        if bb[0] < -8.75 or bb[2] > -8.45 or bb[1] < 37.45 or bb[3] > 37.85: continue
        boxes.append({"cell": f"i{i+100:03d}j{j+100:03d}", "i": i, "j": j, "bbox": bb})
json.dump(boxes, open("/tmp/t57/boxes.json", "w"), indent=1)
for b in boxes:
    for year, coll in (("2018", "cos2018v4"), ("2025", "cos2025v1")):
        p = f"{OUT}/{b['cell']}_{year}.json"
        if os.path.exists(p): continue
        feats = fetch(coll, b["bbox"])
        json.dump(feats, open(p, "w")); print(b["cell"], year, len(feats), flush=True)
print("boxes", len(boxes))
