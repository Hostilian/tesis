"""T25: annual peak-summer BSI series 2018-2025 for the Neves-Corvo box (rule in T25_selection_rule.md).

Usage: python -I t25.py <repo> <outdir>
"""
import csv
import json
import sys
import time
from datetime import date
from pathlib import Path

import numpy as np

REPO = Path(sys.argv[1]).resolve()
OUT = Path(sys.argv[2]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(REPO / "pipeline" / "src"))
import case_study as cs  # noqa: E402

T0 = time.time()
CASE = "neves_corvo_mine"
TILE = "29SNB"
DATA = REPO / "docs/case-study/data" / CASE
CFG = json.loads((REPO / f"pipeline/case_studies/{CASE}.json").read_text())
BBOX = CFG["bbox"]
VALID = CFG["valid_scl"]
YEARS = list(range(2018, 2026))
LATER = YEARS[1:]
T = 0.05
log = {"rule_file": "T25_selection_rule.md", "years": {}}


def ver(item_id):
    return int(item_id.split("_")[3])


def baseline(p):
    try:
        return float(p.get("s2:processing_baseline") or 0)
    except ValueError:
        return 0.0


# ---------- 1. catalogue ----------
cat = cs.open_catalog()
g_item = cs.fetch_items([CFG["before_item"]])[CFG["before_item"]]
grid = cs.reference_grid(cs.item_metadata(g_item), BBOX)
cands_rows, picked = [], {}
for y in YEARS:
    s = cat.search(collections=[cs.COLLECTION], bbox=BBOX,
                   datetime=f"{y}-07-25T00:00:00Z/{y}-09-05T23:59:59Z",
                   query={"eo:cloud_cover": {"lt": 10}}, max_items=500)
    by_acq = {}
    for it in s.items():
        p = it.properties
        if cs._mgrs_tile(p) != TILE or cs._relative_orbit(p) != "037":
            continue
        key = (p["datetime"][:10], p.get("platform"))
        rank = (baseline(p), ver(it.id))
        if key not in by_acq or rank > by_acq[key][0]:
            by_acq[key] = (rank, it)
    items = [v[1] for v in by_acq.values()]
    items.sort(key=lambda it: (abs((date.fromisoformat(it.properties["datetime"][:10]) - date(y, 8, 15)).days),
                               it.properties["datetime"]))
    rows = {it.id: {"year": y, "id": it.id, "date": it.properties["datetime"][:10],
                    "cloud": it.properties["eo:cloud_cover"],
                    "baseline": it.properties.get("s2:processing_baseline"), "box_valid_share": None}
            for it in items}

    def vshare(it):
        r = rows[it.id]
        if r["box_valid_share"] is None:
            scl = cs.read_band(cs.item_metadata(it)["assets"]["scl"], grid, "nearest")
            r["box_valid_share"] = float(cs.scl_valid_mask(scl, VALID).mean())
        return r["box_valid_share"]

    chosen = None
    for filt, maxcc in (("A", 1.0), ("B", 10.0)):
        for it in items:
            if it.properties["eo:cloud_cover"] < maxcc and vshare(it) >= 0.95:
                chosen = (filt, it)
                break
        if chosen:
            break
    for it in items:  # completeness only, after the pick
        vshare(it)
    for r in sorted(rows.values(), key=lambda r: r["date"]):
        r["picked"] = bool(chosen and r["id"] == chosen[1].id)
        r["filter"] = chosen[0] if r["picked"] else ""
        cands_rows.append(r)
    if chosen:
        picked[y] = cs.item_metadata(chosen[1])
    print(y, chosen[1].id if chosen else None, flush=True)

with open(OUT / "T25_scene_candidates.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(cands_rows[0].keys()))
    w.writeheader()
    w.writerows(cands_rows)
BANDS = ("blue", "red", "nir", "swir16", "scl")
log["grid"] = grid.as_dict()
log["picked"] = {y: {k: m[k] for k in ("id", "datetime", "platform", "processing_baseline",
                                        "eo_cloud_cover", "earthsearch_boa_offset_applied", "product_uri")}
                 | {"hrefs": {b: m["assets"][b]["href"] for b in BANDS},
                    "offsets": {b: m["assets"][b]["offset"] for b in BANDS[:4]}}
                 for y, m in picked.items()}
log["end_years_match_published"] = {"2018": picked.get(2018, {}).get("id") == CFG["before_item"],
                                    "2025": picked.get(2025, {}).get("id") == CFG["after_item"]}
t_cat = time.time() - T0

# ---------- 2. BSI per year ----------
def load(meta):
    o = cs.load_observation(meta, grid, "bsi", VALID)
    return np.where(o.valid, o.index, np.nan).astype("float32"), float(o.valid.mean())


bsi = {}
for y, m in picked.items():
    bsi[y], vs = load(m)
    log["years"][y] = {"valid_share": vs, "median_bsi_box": float(np.nanmedian(bsi[y]))}
bsi_pub = dict(bsi)
same_ends = all(log["end_years_match_published"].values())
if not same_ends:
    pub = cs.fetch_items([CFG["before_item"], CFG["after_item"]])
    for y, iid in ((2018, CFG["before_item"]), (2025, CFG["after_item"])):
        if picked.get(y, {}).get("id") != iid:
            bsi_pub[y], vs = load(cs.item_metadata(pub[iid]))
            log.setdefault("published_end_scenes", {})[y] = {"id": iid, "valid_share": vs}
np.savez_compressed(OUT / "T25_bsi_stack.npz", **{str(y): v for y, v in bsi.items()})
t_read = time.time() - T0 - t_cat

# ---------- 3. patches + COS ----------
from pyproj import Transformer  # noqa: E402
from rasterio.features import rasterize  # noqa: E402
from shapely.geometry import shape  # noqa: E402
from shapely.ops import transform as stransform  # noqa: E402
from shapely.validation import make_valid  # noqa: E402

tr = Transformer.from_crs("EPSG:4326", grid.crs.to_string(), always_xy=True).transform
P = json.loads((DATA / "patches.geojson").read_text())["features"]
geoms = [make_valid(stransform(tr, shape(f["geometry"]))) for f in P]
lab = rasterize([(g, i + 1) for i, g in enumerate(geoms)], out_shape=(grid.height, grid.width),
                transform=grid.transform, fill=0, dtype="int32")


def cos_load(name, field):
    feats = json.loads((DATA / name).read_text())["features"]
    return [(make_valid(stransform(tr, shape(f["geometry"]))), f["properties"][field]) for f in feats]


cos18 = cos_load("reference_cos2018v4.geojson", "cos18v4_n4_c")
cos25 = cos_load("reference_cos2025v1.geojson", "cos25v1_n4_c")


def cos_raster(cos):
    codes = sorted({c for _, c in cos})
    idx = {c: i + 1 for i, c in enumerate(codes)}
    r = rasterize([(g, idx[c]) for g, c in cos], out_shape=lab.shape, transform=grid.transform,
                  fill=0, dtype="int32")
    arr = np.array([""] + codes, dtype=object)
    return arr[r]


c25r = cos_raster(cos25)
open_land = np.array([not (c.startswith("1.") or c.startswith("5.")) and c != "" for c in c25r.ravel()]
                     ).reshape(lab.shape)


def dominant(g, cos):
    best, ba, mine = None, 0.0, 0.0
    for cg, code in cos:
        if not cg.intersects(g):
            continue
        a = cg.intersection(g).area
        if code.startswith("1.6."):
            mine += a
        if a > ba:
            best, ba = code, a
    return best, ba / g.area, mine / g.area


cosinfo = [dominant(g, cos18) + dominant(g, cos25) for g in geoms]


def classify(dl, sign):
    above = {y: (dl[y] is not None and sign * dl[y] > T) for y in LATER}
    first = next((y for y in LATER if above[y]), None)
    lost = False
    if first is None:
        cls = "never"
    elif first == 2025:
        cls = "2025 only"
    else:
        after = [y for y in LATER if y > first and dl[y] is not None]
        if all(above[y] for y in after):
            cls = "persistent"
        else:
            cls, lost = "intermittent", not above[2025]
    return first, cls, lost


def analyse(stack, tag):
    base = stack[2018]
    shift, shift_open, d = {}, {}, {}
    for y in LATER:
        if y not in stack:
            continue
        d[y] = stack[y] - base
        shift[y] = float(np.nanmedian(d[y]))
        shift_open[y] = float(np.nanmedian(d[y][open_land]))
    rows = []
    pix_first = {"raw": np.zeros(lab.shape, "int16"), "centred": np.zeros(lab.shape, "int16")}
    for i, (f, g) in enumerate(zip(P, geoms)):
        sign = 1 if f["properties"]["change_class"] == "increase" else -1
        m = lab == i + 1
        n = int(m.sum())
        med = {}
        for y in YEARS:
            v = stack[y][m] if (y in stack and n) else np.array([])
            ok = np.isfinite(v)
            med[y] = float(np.median(v[ok])) if n and ok.mean() >= 0.5 else None
        raw, cen = {}, {}
        for y in LATER:
            if y not in d or n == 0:
                raw[y] = cen[y] = None
                continue
            v = d[y][m]
            ok = np.isfinite(v)
            raw[y] = float(np.median(v[ok])) if ok.mean() >= 0.5 else None
            cen[y] = raw[y] - shift[y] if raw[y] is not None else None
        fr, cr, lr = classify(raw, sign)
        fc, cc, lc = classify(cen, sign)
        c18, s18, m18, c25, s25, m25 = cosinfo[i]
        mine18 = bool(c18 and c18.startswith("1.6."))
        mine25 = bool(c25 and c25.startswith("1.6."))
        grp = ("mining in 2018 and 2025" if mine18 and mine25 else
               "new mining by 2025" if mine25 else "not mining in 2025")
        r = {"patch_id": f["properties"]["patch_id"], "change_class": f["properties"]["change_class"],
             "area_ha": f["properties"]["area_ha"], "pixels_rasterised": n,
             "published_mean_delta_centred": f["properties"]["mean_delta"]}
        r |= {f"bsi_{y}": (round(med[y], 4) if med[y] is not None else "") for y in YEARS}
        r |= {f"raw_delta_{y}": (round(raw[y], 4) if raw[y] is not None else "") for y in LATER}
        r |= {f"centred_delta_{y}": (round(cen[y], 4) if cen[y] is not None else "") for y in LATER}
        r |= {"first_cross_raw": fr or "", "class_raw": cr, "lost_2025_raw": lr,
              "first_cross_centred": fc or "", "class_centred": cc, "lost_2025_centred": lc,
              "cos2018_n4": c18, "cos2018_share": round(s18, 3), "mining_share_2018": round(m18, 3),
              "cos2025_n4": c25, "cos2025_share": round(s25, 3), "mining_share_2025": round(m25, 3),
              "cos_group": grp}
        rows.append(r)
        for key, delta_map in (("raw", d), ("centred", None)):
            pf = pix_first[key]
            for y in reversed(LATER):
                if y not in d:
                    continue
                dd = d[y] if key == "raw" else d[y] - shift[y]
                pf[m & (sign * dd > T)] = y
    log.setdefault("scene_shift", {})[tag] = {"box_median_delta_vs_2018": shift,
                                             "open_land_median_delta_vs_2018": shift_open}
    return rows, pix_first


def write(rows, name):
    with open(OUT / name, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


rows, pf = analyse(bsi, "main")
write(rows, "T25_patch_trajectories.csv")
np.savez_compressed(OUT / "T25_pixel_first_year.npz", raw=pf["raw"], centred=pf["centred"], patch_label=lab)
if not same_ends:
    rows_p, pf_p = analyse(bsi_pub, "published_ends")
    write(rows_p, "T25_patch_trajectories_published_ends.csv")
# year-to-year box medians (consecutive), to see when the shift arises
log["box_median_bsi_by_year"] = {y: log["years"][y]["median_bsi_box"] for y in log["years"]}
log["open_land_median_bsi_by_year"] = {y: float(np.nanmedian(bsi[y][open_land])) for y in bsi}
log["open_land_px"] = int(open_land.sum())
log["n_patches"] = {"increase": sum(r["change_class"] == "increase" for r in rows),
                    "decrease": sum(r["change_class"] == "decrease" for r in rows)}
log["timing_s"] = {"catalogue_and_scl": round(t_cat, 1), "bsi_reads": round(t_read, 1),
                   "total": round(time.time() - T0, 1)}
log["versions"] = cs.environment_versions()
(OUT / "T25_run.json").write_text(json.dumps(log, indent=1, default=str))
print(json.dumps(log["timing_s"]), json.dumps(log["end_years_match_published"]))
