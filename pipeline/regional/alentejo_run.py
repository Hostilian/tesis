"""Alentejo-wide new-orchard run (T47 design), built to run unattended in GitHub Actions.

Three steps, each resumable (a step skips work whose output file already exists):

  plan       list the Sentinel-2 MGRS tiles (UTM 29N) whose 100 km core touches Alentejo NUTS II,
             and pick the scenes for each tile with fixed date rules (no imagery is read).
  tile T     for one tile: read the scenes, compute the T45 features, apply the frozen M1 model and the
             P2 rule, assign the year of establishment, fetch COS 2018/2023/2025 and score per 2 km block.
  aggregate  combine every tile: areas, scores with 2 km block-bootstrap intervals, cohorts, summary.md.

Frozen model: pipeline/regional/models/t47_m1_frozen_lgbm.txt (LightGBM 4.7.0), checked by SHA-256 before use.
It is T45 M1 trained once on the Alqueva box (T47_ml_rule.md). Nothing is tuned here.

Scene rules (per tile, Earth Search v1 sentinel-2-l2a; ties -> earlier date; highest processing baseline per
acquisition; candidates need eo:cloud_cover < 1 % and s2:nodata_pixel_percentage < 5 %, falling back to
cloud < 10 % if none):
  annual Y (2018-2025): window 25 Jul - 5 Sep of Y, closest to 15 Aug   (T20 rule, tile-level validity)
  pub2018 / pub2025:    window 25 Jul - 5 Sep, closest to 18 Aug 2018 / 21 Aug 2025 (published dates)
  may2025:              window 15 Apr - 15 Jun 2025, closest to 23 May 2025 (published seasonal date)
All scenes of a tile must share one relative orbit: the orbit with the most passing annual picks is used.

Usage:
  python -I pipeline/regional/alentejo_run.py plan      <out>
  python -I pipeline/regional/alentejo_run.py tile T    <out> [--split 4] [--max-sub N]
  python -I pipeline/regional/alentejo_run.py aggregate <out>
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
sys.path.insert(0, str(REPO / "pipeline" / "src"))
import case_study as cs  # noqa: E402

MODEL = HERE / "models" / "t47_m1_frozen_lgbm.txt"
MODEL_SHA = HERE / "models" / "t47_m1_frozen_lgbm.sha256"
DGT = "https://ogcapi.dgterritorio.gov.pt/collections"
ALENTEJO_BBOX = (-9.1, 37.3, -6.9, 39.7)
YEARS = list(range(2018, 2026))
# boxes used to train (Alqueva) or test (box 2) the rules: never scored (EPSG:32629)
EXCLUDE = [(584100, 4195920, 594240, 4206040), (554151, 4195675, 564096, 4205734)]
SEED = 47


# ----------------------------------------------------------------------------- helpers
def jdump(p: Path, obj) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, indent=1, default=str))
    tmp.replace(p)


def http_json(url: str, params: dict, tries: int = 10) -> dict:
    import requests

    for a in range(tries):
        try:
            r = requests.get(url, params=params, timeout=180)
            if r.status_code == 200:
                return r.json()
        except requests.RequestException:
            pass
        time.sleep(4 * (a + 1))
    raise RuntimeError(f"failed {url} {params}")


def dgt_features(col: str, filt: str, bbox: tuple) -> list:
    """Keyset paging (sortby ogc_fid + CQL2 ogc_fid > N), count-checked (T19)."""
    url = f"{DGT}/{col}/items"
    b = ",".join(f"{v:.5f}" for v in bbox)
    exp = http_json(url, {"f": "json", "limit": 1, "bbox": b, "filter": filt, "filter-lang": "cql2-text"})["numberMatched"]
    feats, last = [], 0
    while len(feats) < exp:
        d = http_json(url, {"f": "json", "limit": 1000, "bbox": b, "sortby": "ogc_fid",
                            "filter": f"({filt}) AND ogc_fid > {last}", "filter-lang": "cql2-text"})
        if not d["features"]:
            break
        feats += d["features"]
        last = max(f["properties"]["ogc_fid"] for f in d["features"])
    if len(feats) != exp:
        raise RuntimeError(f"{col} {b}: {len(feats)} != {exp}")
    return feats


def alentejo_polygon():
    from shapely.geometry import shape

    d = http_json(f"{DGT}/nuts2/items", {"f": "json", "limit": 50})
    return shape([f for f in d["features"] if f["properties"]["nuts2"] == "Alentejo"][0]["geometry"])


# ----------------------------------------------------------------------------- plan
def pick(cands: list, target: dt.date, lo: dt.date, hi: dt.date):
    best = {}
    for it in cands:
        p = it.properties
        d = dt.date.fromisoformat(p["datetime"][:10])
        if not lo <= d <= hi:
            continue
        key = d
        pb = float(p.get("s2:processing_baseline") or 0)
        if key not in best or pb > best[key][0]:
            best[key] = (pb, it)
    for cloud in (1.0, 10.0):
        ok = [(abs((d - target).days), d, it) for d, (_, it) in best.items()
              if it.properties.get("eo:cloud_cover", 100) < cloud
              and it.properties.get("s2:nodata_pixel_percentage", 100) < 5]
        if ok:
            ok.sort(key=lambda t: (t[0], t[1]))
            return ok[0][2], cloud
    return None, None


def cmd_plan(out: Path) -> None:
    from pyproj import Transformer
    from shapely.geometry import box
    from shapely.ops import transform as stransform

    cat = cs.open_catalog()
    alen = alentejo_polygon()
    to_utm = Transformer.from_crs(4326, 32629, always_xy=True).transform
    alen_utm = stransform(to_utm, alen)
    probe = list(cat.search(collections=["sentinel-2-l2a"], bbox=ALENTEJO_BBOX,
                            datetime="2025-08-01/2025-08-31", max_items=2000).items())
    tiles = sorted({cs._mgrs_tile(i.properties) for i in probe if cs._mgrs_tile(i.properties).startswith("29")})
    plan = {"created_utc": cs.utc_now(), "rules": __doc__.split("Scene rules")[1].split("Usage")[0].strip(), "tiles": {}}
    for t in tiles:
        found = list(cat.search(collections=["sentinel-2-l2a"], bbox=ALENTEJO_BBOX,
                                query={"grid:code": {"eq": f"MGRS-{t}"}},
                                datetime="2018-04-01/2025-09-30", max_items=5000).items())
        found = [i for i in found if cs._mgrs_tile(i.properties) == t]
        if not found:
            continue
        geo = found[0].assets["red"]
        with cs._gdal_env():
            import rasterio
            with rasterio.open(geo.href) as ds:
                x0, ytop = ds.transform.c, ds.transform.f
        core = box(x0, ytop - 100000, x0 + 100000, ytop)
        if not core.intersects(alen_utm):
            continue
        by_orbit: dict = {}
        for i in found:
            by_orbit.setdefault(cs._relative_orbit(i.properties), []).append(i)
        best = None
        for orb, items in by_orbit.items():
            picks = {}
            for y in YEARS:
                picks[f"ann{y}"] = pick(items, dt.date(y, 8, 15), dt.date(y, 7, 25), dt.date(y, 9, 5))
            picks["pub2018"] = pick(items, dt.date(2018, 8, 18), dt.date(2018, 7, 25), dt.date(2018, 9, 5))
            picks["pub2025"] = pick(items, dt.date(2025, 8, 21), dt.date(2025, 7, 25), dt.date(2025, 9, 5))
            picks["may2025"] = pick(items, dt.date(2025, 5, 23), dt.date(2025, 4, 15), dt.date(2025, 6, 15))
            n = sum(v[0] is not None for v in picks.values())
            if best is None or n > best[0]:
                best = (n, orb, picks)
        n, orb, picks = best
        plan["tiles"][t] = {
            "relative_orbit": orb, "core_utm29": [x0, ytop - 100000, x0 + 100000, ytop],
            "core_alentejo_share": round(core.intersection(alen_utm).area / core.area, 4),
            "complete": n == len(picks),
            "layers": {k: (None if it is None else {"id": it.id, "date": it.properties["datetime"][:10],
                                                     "cloud": it.properties.get("eo:cloud_cover"),
                                                     "fallback_cloud_lt": c})
                       for k, (it, c) in picks.items()}}
        print(t, orb, "complete" if n == len(picks) else f"{n}/{len(picks)}", flush=True)
    jdump(out / "plan.json", plan)
    jdump(out / "matrix.json", {"tile": [t for t, v in plan["tiles"].items() if v["complete"]]})


# ----------------------------------------------------------------------------- features (== T45 F1)
def nd(a, b):
    with np.errstate(invalid="ignore", divide="ignore"):
        return (a - b) / (a + b)


def features(S: dict):
    L = {}
    names, cols = [], []

    def add(n, a):
        names.append(n)
        cols.append(a.astype("float32"))

    for lay in ["pub2018", "pub2025", "may2025"] + [f"ann{y}" for y in YEARS]:
        b = {k: S[f"{lay}_{k}"] for k in ("blue", "red", "nir", "swir16")}
        L[lay] = {"ndvi": nd(b["nir"], b["red"]), "ndmi": nd(b["nir"], b["swir16"]),
                  "bsi": nd(b["swir16"] + b["red"], b["nir"] + b["blue"])}
    for y in YEARS:
        for k in ("ndvi", "ndmi", "bsi"):
            add(f"{k}_{y}", L[f"ann{y}"][k])
    g = {y: L[f"ann{y}"]["ndvi"] - L["ann2018"]["ndvi"] for y in YEARS[1:]}
    for y in YEARS[1:]:
        add(f"gain_ndvi_{y}", g[y])
    d_pub = L["pub2025"]["ndvi"] - L["pub2018"]["ndvi"]
    amp = L["pub2025"]["ndvi"] - L["may2025"]["ndvi"]
    add("pub_ndvi_2018", L["pub2018"]["ndvi"])
    add("pub_ndvi_2025", L["pub2025"]["ndvi"])
    add("d_pub", d_pub)
    add("d_pub_ndmi", L["pub2025"]["ndmi"] - L["pub2018"]["ndmi"])
    add("may2025_ndvi", L["may2025"]["ndvi"])
    add("amp", amp)
    add("abs_amp", np.abs(amp))
    stack = np.stack([L[f"ann{y}"]["ndvi"] for y in YEARS], 0)
    ok = np.isfinite(stack)
    n = ok.sum(0)
    x = np.array(YEARS, "float64")[:, None, None]
    with np.errstate(invalid="ignore", divide="ignore"):
        xm = np.where(ok, x, 0).sum(0) / n
        ym = np.nansum(stack, 0) / n
        sxy = np.where(ok, (x - xm) * (np.nan_to_num(stack) - ym), 0).sum(0)
        sxx = np.where(ok, (x - xm) ** 2, 0).sum(0)
        slope = np.where(n >= 3, sxy / sxx, np.nan)
    allnan = n == 0
    add("ndvi_slope", slope)
    add("ndvi_std", np.where(n >= 3, np.nanstd(np.where(ok, stack, np.nan), 0), np.nan))
    add("ndvi_max", np.where(allnan, np.nan, np.nanmax(np.where(ok, stack, -9), 0)))
    add("min_g2024_g2025", np.minimum(g[2024], g[2025]))
    add("n_years_gain_gt_012", sum(np.nan_to_num(g[y], nan=-9) > 0.12 for y in YEARS[1:]).astype("float32"))
    add("year_of_max_ndvi", np.where(allnan, np.nan, np.argmax(np.where(ok, stack, -9), 0) + 2018.0))
    ndvi_ann = {y: L[f"ann{y}"]["ndvi"] for y in YEARS}
    return names, np.stack(cols, -1), ndvi_ann


def load_model():
    import lightgbm as lgb

    want = MODEL_SHA.read_text().split()[0]
    got = hashlib.sha256(MODEL.read_bytes()).hexdigest()
    if want != got:
        raise SystemExit(f"frozen model sha256 mismatch: {got} != {want}")
    return lgb.Booster(model_file=str(MODEL)), got


# ----------------------------------------------------------------------------- tile
def cmd_tile(tile: str, out: Path, split: int, max_sub: int | None, only_sub: int | None = None) -> None:
    import rasterio
    from pyproj import Transformer
    from rasterio.features import rasterize
    from rasterio.transform import Affine
    from shapely.geometry import box, shape
    from shapely.ops import transform as stransform

    tdir = out / "tiles" / tile
    if (tdir / "done.json").exists():
        print(tile, "already done")
        return
    tdir.mkdir(parents=True, exist_ok=True)
    plan = json.loads((out / "plan.json").read_text())["tiles"][tile]
    T0 = time.time()
    booster, msha = load_model()
    ids = {k: v["id"] for k, v in plan["layers"].items()}
    items = cs.fetch_items(sorted(set(ids.values())))
    meta = {k: cs.item_metadata(v) for k, v in items.items()}
    with cs._gdal_env(), rasterio.open(meta[ids["ann2018"]]["assets"]["red"]["href"]) as ds:
        crs, tr0, W, H = ds.crs, ds.transform, ds.width, ds.height
    prob = np.zeros((H, W), "uint8")
    joint = np.zeros((H, W), bool)
    water = np.zeros((H, W), bool)
    p2raw = np.zeros((H, W), bool)
    ndvi = {y: np.full((H, W), -32768, "int16") for y in YEARS}
    step = int(np.ceil(H / split / 2) * 2)
    subs = [(r, c) for r in range(0, H, step) for c in range(0, W, step)]
    if only_sub is not None:  # smoke tests: one sub-window only
        subs = [subs[only_sub]]
    elif max_sub:
        subs = subs[:max_sub]
    for k, (r0, c0) in enumerate(subs):
        h, w = min(step, H - r0), min(step, W - c0)
        x0, yt = tr0.c + 10 * c0, tr0.f - 10 * r0
        grid = cs.Grid(crs, Affine(10, 0, x0, 0, -10, yt), w, h, (x0, yt - 10 * h, x0 + 10 * w, yt))
        S = {}
        for name, iid in ids.items():
            obs = cs.load_observation(meta[iid], grid, "bsi", [4, 5, 6])
            for b in ("blue", "red", "nir", "swir16"):
                S[f"{name}_{b}"] = np.where(obs.valid, obs.bands[b], np.nan).astype("float32")
            if name in ("pub2018", "pub2025"):
                S[f"{name}_valid"] = obs.valid
                S[f"water_{name}"] = obs.scl == 6
            del obs
        names, X, nd_ann = features(S)
        X = X.reshape(-1, len(names))
        p = np.zeros(len(X), "float32")
        for s in range(0, len(X), 500_000):
            p[s:s + 500_000] = booster.predict(X[s:s + 500_000])
        sl = (slice(r0, r0 + h), slice(c0, c0 + w))
        prob[sl] = np.round(p.reshape(h, w) * 250).astype("uint8")
        joint[sl] = S["pub2018_valid"] & S["pub2025_valid"]
        water[sl] = S["water_pub2018"] | S["water_pub2025"]
        with np.errstate(invalid="ignore"):
            g24, g25 = nd_ann[2024] - nd_ann[2018], nd_ann[2025] - nd_ann[2018]
            p2raw[sl] = (g24 > 0.08) & (g25 > 0.08)
        for y in YEARS:
            ndvi[y][sl] = np.where(np.isfinite(nd_ann[y]), np.round(np.clip(nd_ann[y], -1, 1) * 10000), -32768)
        print(tile, f"sub {k + 1}/{len(subs)}", round(time.time() - T0, 1), flush=True)
        del S, X, p
    base = joint & ~water
    m1 = cs.keep_patches_ge((prob > 125) & base, 100)
    p2 = cs.keep_patches_ge(p2raw & base, 100)
    # year of establishment (T47): first year with NDVI gain > 0.08 that persists in every later valid year
    g = {y: np.where((ndvi[y] == -32768) | (ndvi[2018] == -32768), np.nan,
                     (ndvi[y].astype("float32") - ndvi[2018]) / 10000.0) for y in YEARS[1:]}
    est = np.zeros((H, W), "uint16")
    for Y in YEARS[1:]:
        ok = m1 | p2
        with np.errstate(invalid="ignore"):
            for Z in range(Y, 2026):
                ok &= ~(np.isfinite(g[Z]) & (g[Z] <= 0.08))
            ok &= np.isfinite(g[Y]) & (g[Y] > 0.08)
        est[(est == 0) & ok] = Y
    g2025 = g[2025]
    del g, ndvi
    # COS labels on the tile grid
    to_ll = Transformer.from_crs(crs, 4326, always_xy=True).transform
    to_utm = Transformer.from_crs(4326, crs, always_xy=True).transform
    bb = stransform(to_ll, box(tr0.c, tr0.f - 10 * H, tr0.c + 10 * W, tr0.f)).bounds
    cos = {}
    for col, filt, key in (("cos2018v4", "cos18v4_n2_c = '22' OR cos18v4_n1_c = '9'", "cos18v4_n4_c"),
                           ("cos2023v1", "cos23_n4_c LIKE '2.2%'", "cos23_n4_c"),
                           ("cos2025v1", "cos25v1_n2_c = '22'", "cos25v1_n4_c")):
        cache = tdir / f"{col}.json"
        if not cache.exists():
            jdump(cache, dgt_features(col, filt, bb))
        cos[col] = [(f["properties"][key], stransform(to_utm, shape(f["geometry"]))) for f in json.loads(cache.read_text())]

    def ras(col, test):
        sh = [(gm, 1) for c, gm in cos[col] if test(c)]
        return rasterize(sh, out_shape=(H, W), transform=tr0, dtype="uint8").astype(bool) if sh else np.zeros((H, W), bool)

    c18perm = ras("cos2018v4", lambda c: c.startswith("2.2"))
    c18water = ras("cos2018v4", lambda c: c.startswith("9"))
    c23perm = ras("cos2023v1", lambda c: True)
    c25perm = ras("cos2025v1", lambda c: True)
    alen = stransform(to_utm, alentejo_polygon())
    core = box(*plan["core_utm29"]).intersection(alen)
    inreg = rasterize([(core, 1)], out_shape=(H, W), transform=tr0, dtype="uint8").astype(bool) if not core.is_empty else np.zeros((H, W), bool)
    excl = rasterize([(box(*b), 1) for b in EXCLUDE], out_shape=(H, W), transform=tr0, dtype="uint8").astype(bool)
    D = base & ~c18perm & ~c18water & inreg
    HO = D & ~excl
    yy, xx = np.mgrid[0:H, 0:W]
    gx = ((tr0.c + 10 * xx) // 2000).astype("int64")
    gy = ((tr0.f - 10 * yy) // 2000).astype("int64")
    del yy, xx
    blocks = {}
    for scope, dom, tgt in (("all", HO, c25perm), ("est2023", HO & ~(c25perm & ~c23perm), c25perm & c23perm)):
        for rule, f in (("M1", m1), ("P2", p2)):
            for kk, m in (("tp", f & tgt), ("fp", f & ~tgt), ("fn", ~f & tgt), ("tn", ~f & ~tgt)):
                sel = dom & m
                keys = gx[sel] * 100000 + gy[sel]
                u, c = np.unique(keys, return_counts=True)
                blocks[f"{scope}|{rule}|{kk}"] = {int(a): int(b) for a, b in zip(u, c)}
    cohorts = {}
    for rule, f in (("M1", m1), ("P2", p2)):
        rows = []
        for Y in [0] + YEARS[1:]:
            m = f & D & (est == Y)
            rows.append({"year": Y, "px": int(m.sum()), "px_cos25perm": int((m & c25perm).sum()),
                         "median_g2025": float(np.nanmedian(g2025[m])) if m.any() else None})
        cohorts[rule] = rows
    summary = {
        "tile": tile, "relative_orbit": plan["relative_orbit"], "model_sha256": msha, "layers": plan["layers"],
        "px": {"region_core": int(inreg.sum()), "D": int(D.sum()), "heldout": int(HO.sum()),
               "cos_new_perm_D": int((c25perm & D).sum()), "M1_D": int((m1 & D).sum()), "P2_D": int((p2 & D).sum())},
        "cohorts": cohorts, "subwindows": len(subs), "runtime_s": round(time.time() - T0, 1), "env": cs.environment_versions()}
    jdump(tdir / "blocks.json", blocks)
    prof = dict(driver="GTiff", height=H, width=W, count=1, crs=crs, transform=tr0, compress="deflate",
                tiled=True, blockxsize=512, blockysize=512)
    with rasterio.open(tdir / "m1_probability_x250.tif", "w", dtype="uint8", **prof) as ds:
        ds.write(np.where(inreg, prob, 0).astype("uint8"), 1)
    with rasterio.open(tdir / "new_orchard_flags.tif", "w", dtype="uint8", nodata=255, **prof) as ds:
        # 1 = M1 only, 2 = P2 only, 3 = both, 0 = none, 255 = outside Alentejo core or not in domain D
        code = (m1.astype("uint8") + 2 * p2.astype("uint8"))
        ds.write(np.where(D, code, 255).astype("uint8"), 1)
    with rasterio.open(tdir / "establishment_year.tif", "w", dtype="uint16", nodata=0, **prof) as ds:
        ds.write(np.where(D, est, 0).astype("uint16"), 1)
    jdump(tdir / "done.json", summary)
    print(tile, "done", summary["runtime_s"], flush=True)


# ----------------------------------------------------------------------------- aggregate
def mets(tp, fp, fn, tn):
    P = tp / (tp + fp) if tp + fp else float("nan")
    R = tp / (tp + fn) if tp + fn else float("nan")
    n = tp + fp + fn + tn
    po = (tp + tn) / n
    pe = ((tp + fp) * (tp + fn) + (fn + tn) * (fp + tn)) / n / n
    return {"P": round(P, 4), "R": round(R, 4), "F1": round(2 * P * R / (P + R), 4), "OA": round(po, 4),
            "OA_majority": round(max(tp + fn, fp + tn) / n, 4), "kappa": round((po - pe) / (1 - pe), 4),
            "flagged_ha": round((tp + fp) / 100, 1), "target_ha": round((tp + fn) / 100, 1)}


def cmd_aggregate(out: Path) -> None:
    tiles = sorted(p.parent.name for p in (out / "tiles").glob("*/done.json"))
    agg: dict = {}
    summ = {t: json.loads((out / "tiles" / t / "done.json").read_text()) for t in tiles}
    for t in tiles:
        b = json.loads((out / "tiles" / t / "blocks.json").read_text())
        for k, d in b.items():
            a = agg.setdefault(k, {})
            for blk, v in d.items():  # tile cores do not overlap, so a block pixel is counted once
                a[blk] = a.get(blk, 0) + v
    res = {"tiles": tiles, "scores": {}}
    rng = np.random.default_rng(SEED)
    for scope in ("all", "est2023"):
        allb = sorted(set().union(*[agg.get(f"{scope}|M1|{k}", {}).keys() for k in ("tp", "fp", "fn", "tn")]))
        if not allb:
            res["scores"][scope] = "no scored pixels"
            continue
        arr = {r: np.array([[agg.get(f"{scope}|{r}|{k}", {}).get(b, 0) for k in ("tp", "fp", "fn", "tn")] for b in allb])
               for r in ("M1", "P2")}
        draws = [rng.integers(0, len(allb), len(allb)) for _ in range(1000)]
        f1 = lambda c: 2 * c[0] / (2 * c[0] + c[1] + c[2])
        boot = {r: [f1(arr[r][s].sum(0)) for s in draws] for r in arr}
        diff = [a - b for a, b in zip(boot["M1"], boot["P2"])]
        q = lambda v: [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)]
        res["scores"][scope] = {r: dict(mets(*map(int, arr[r].sum(0))), F1_95ci=q(boot[r])) for r in arr}
        res["scores"][scope]["dF1_M1_minus_P2_95ci"] = q(diff)
        res["scores"][scope]["n_blocks_2km"] = len(allb)
    res["areas_ha"] = {k: round(sum(s["px"][k] for s in summ.values()) / 100, 1)
                       for k in ("region_core", "D", "cos_new_perm_D", "M1_D", "P2_D")}
    coh = {}
    for r in ("M1", "P2"):
        rows = {}
        for s in summ.values():
            for c in s["cohorts"][r]:
                e = rows.setdefault(c["year"], {"px": 0, "px_cos25perm": 0})
                e["px"] += c["px"]
                e["px_cos25perm"] += c["px_cos25perm"]
        coh[r] = {y: {"ha": round(v["px"] / 100, 1), "ha_cos25perm": round(v["px_cos25perm"] / 100, 1)} for y, v in sorted(rows.items())}
    res["cohorts_ha"] = coh
    res["per_tile"] = {t: {"orbit": s["relative_orbit"], "runtime_s": s["runtime_s"], **s["px"]} for t, s in summ.items()}
    jdump(out / "alentejo_summary.json", res)
    lines = ["# Alentejo-wide new-orchard run: summary", "",
             f"Tiles done: {len(tiles)} ({', '.join(tiles)}). Frozen model sha256: {next(iter(summ.values()))['model_sha256'] if summ else '-'}", "",
             "| Scope | Rule | P | R | F1 (2 km block 95% CI) | OA | OA majority | kappa | Flagged ha | COS target ha |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for scope, sc in res["scores"].items():
        if isinstance(sc, str):
            continue
        for r in ("M1", "P2"):
            m = sc[r]
            lines.append(f"| {scope} | {r} | {m['P']} | {m['R']} | {m['F1']} ({m['F1_95ci'][0]}-{m['F1_95ci'][1]}) | {m['OA']} | "
                         f"{m['OA_majority']} | {m['kappa']} | {m['flagged_ha']} | {m['target_ha']} |")
        lines.append(f"| {scope} | M1 - P2 | | | {sc['dF1_M1_minus_P2_95ci']} | | | | | |")
    lines += ["", "Areas (ha): " + json.dumps(res["areas_ha"]), "", "Cohorts (ha, year 0 = no persistent NDVI gain):",
              "", "```", json.dumps(res["cohorts_ha"], indent=1), "```"]
    (out / "alentejo_summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["plan", "tile", "aggregate"])
    ap.add_argument("args", nargs="+")
    ap.add_argument("--split", type=int, default=4)
    ap.add_argument("--max-sub", type=int, default=None)
    ap.add_argument("--only-sub", type=int, default=None)
    a = ap.parse_args()
    if a.step == "plan":
        cmd_plan(Path(a.args[0]))
    elif a.step == "tile":
        cmd_tile(a.args[0], Path(a.args[1]), a.split, a.max_sub, a.only_sub)
    else:
        cmd_aggregate(Path(a.args[0]))


if __name__ == "__main__":
    main()
