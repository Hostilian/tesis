"""T30: which date rule reproduces the published picks? Run from repo root."""
import json, sys
from datetime import date, timedelta
sys.path.insert(0, ".")
from pipeline.src import case_study as cs
CASES = {"alqueva_olive": ([-8.042, 37.907, -7.928, 37.997], "29SNC"), "neves_corvo_mine": ([-8.01, 37.545, -7.925, 37.6], "29SNB")}
D = lambda r: date.fromisoformat(r["datetime"][:10])
def ok(r, tile): return r["mgrs_tile"] == tile and str(r["relative_orbit"]).lstrip("0") == "37" and float(r["eo_cloud_cover"]) < 1 and str(r["processing_baseline"]).startswith("05.")
def dedup(rows):  # one item per acquisition: highest baseline, then item version
    best = {}
    for r in rows:
        k = (r["mgrs_tile"], r["datetime"][:10]); v = (r["processing_baseline"], r["id"].split("_")[3])
        if k not in best or v > best[k][0]: best[k] = (v, r)
    return [b[1] for b in best.values()]
def closest(c, t): return sorted(c, key=lambda r: (abs((D(r) - t).days), D(r)))[0]["id"] if c else None
def pairs(c, lo, hi):
    """after items that end a same-satellite 20-day pair with both dates in [lo, hi]."""
    ids = {(r["id"][:3], D(r)): r for r in c}
    return [r for r in c if lo <= D(r) <= hi and lo <= D(r) - timedelta(20) and (r["id"][:3], D(r) - timedelta(20)) in ids]
out = {}
for case, (bbox, tile) in CASES.items():
    for y in (2018, 2025):
        rows = dedup(cs.discover_items(bbox, f"{y}-07-15", f"{y}-09-10", 5.0))
        c = [r for r in rows if ok(r, tile)]
        mid = date(y, 8, 15)
        res = {
            "candidates": [f'{r["id"]} cloud {float(r["eo_cloud_cover"]):.3f} PB {r["processing_baseline"]}' for r in c],
            "R0 closest to 15 Aug (REPRODUCE.md as written)": closest(c, mid),
            "R1 R0 + same satellite as control (S2C)": closest([r for r in c if r["id"].startswith("S2C")], mid) if y == 2025 else "n/a",
            "R2 R0 among dates that end a same-satellite 20-day pair inside August": closest(pairs(c, date(y, 8, 1), date(y, 8, 31)), mid) if y == 2025 else "n/a",
            "R2b as R2 but pair inside 15 Jul-10 Sep": closest(pairs(c, date(y, 7, 15), date(y, 9, 10)), mid) if y == 2025 else "n/a",
            "R3 closest to the before date's day of year (18 Aug)": closest(c, date(y, 8, 18)) if y == 2025 else "n/a",
            "R4 lowest scene cloud in August": min([r for r in c if D(r).month == 8], key=lambda r: float(r["eo_cloud_cover"]))["id"],
        }
        out[f"{case} {y}"] = res
json.dump(out, open(sys.argv[1], "w"), indent=1)
print(json.dumps(out, indent=1))
