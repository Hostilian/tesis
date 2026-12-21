"""Swap the Earth Search STAC API transport for the STAC item JSON that Earth Search
stores next to the COGs in the public sentinel-cogs bucket (same v1 item, same
assets/raster:bands/earthsearch:boa_offset_applied fields). Also serve the COS
polygons from the clipped copies published in docs/case-study/data/<case>/.
Nothing else in the pipeline is changed."""
import json, re, urllib.request
from pathlib import Path
import pystac

BUCKET = "https://sentinel-cogs.s3.us-west-2.amazonaws.com"

def item_url(iid):
    m = re.match(r"S2[ABC]_(\d{2})([A-Z])([A-Z]{2})_(\d{4})(\d{2})\d{2}_\d+_L2A$", iid)
    z, b, sq, y, mo = m.groups()
    return f"{BUCKET}/sentinel-s2-l2a-cogs/{int(z)}/{b}/{sq}/{y}/{int(mo)}/{iid}/{iid}.json"

_cache = {}
def get_item(iid):
    if iid not in _cache:
        with urllib.request.urlopen(item_url(iid), timeout=60) as r:
            _cache[iid] = pystac.Item.from_dict(json.load(r))
    return _cache[iid]

def fetch_items(item_ids, url=None):
    return {i: get_item(i) for i in item_ids}

def list_month(tile_path, year, month):
    url = f"{BUCKET}/?list-type=2&prefix=sentinel-s2-l2a-cogs/{tile_path}/{year}/{month}/&delimiter=/"
    with urllib.request.urlopen(url, timeout=60) as r:
        txt = r.read().decode()
    return sorted(p.rstrip("/").split("/")[-1] for p in re.findall(r"<Prefix>([^<]*/S2[^<]*)</Prefix>", txt))

def install(repo: Path, case: str):
    from pipeline.src import case_study as cs, reference_cos as rc
    cs.fetch_items = fetch_items
    local = {c: json.loads((repo/"docs/case-study/data"/case/f"reference_{c}.geojson").read_text())["features"]
             for c in ("cos2018v4", "cos2025v1")}
    rc.fetch_features = lambda collection, bbox, **kw: local[collection]
