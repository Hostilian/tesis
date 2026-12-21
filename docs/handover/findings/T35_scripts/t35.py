"""T35: seeded sample of Alqueva change patches + no-change controls, and
before/after image chips for blind visual interpretation.

Inputs (all public):
  - ndvi_mask.npz      : the published Alqueva NDVI change map on the 10 m grid
                         (written by T03, counts match results.json)
  - patches.geojson    : docs/case-study/data/alqueva_olive/patches.geojson
  - manifest.json      : docs/case-study/data/alqueva_olive/manifest.json
                         (S2 asset hrefs, scale, grid)
  - DGT orthophotos    : OGC API Maps, ogcapi.dgterritorio.gov.pt,
                         collections ortos2018-rgb and ortos2025-rgb (HVD, CC BY 4.0)

Usage:
  python -I t35.py --mask ndvi_mask.npz --patches patches.geojson \
      --manifest manifest.json --out OUTDIR [--seed 20261235] [--no-chips]
"""
import argparse
import csv
import hashlib
import io
import json
import math
import platform
import sys
import time
import urllib.request

import numpy as np
from scipy import ndimage
from shapely.geometry import Point, shape
from pyproj import Transformer
from PIL import Image, ImageDraw, ImageFont

N_INC, N_DEC, N_CTRL = 24, 16, 20
RADIUS_M = 30.0          # assessment circle radius (0.28 ha)
WIN_M = 300.0            # chip window side (metres, UTM)
ORTHO_PX = 600           # ortho chip size (about 0.5 m per pixel)
# fixed reflectance stretch (min, max) per band, the same for every chip and both dates
S2_STRETCH = {"red": (0.0, 0.40), "green": (0.0, 0.35), "blue": (0.0, 0.30), "nir": (0.0, 0.50)}
OGC = "https://ogcapi.dgterritorio.gov.pt/collections/{c}/map"
EPSG3857 = "http://www.opengis.net/def/crs/EPSG/0/3857"
ORTHO = {"2018": "ortos2018-rgb", "2025": "ortos2025-rgb"}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def disc_offsets(radius_m, px=10.0):
    r = int(math.ceil(radius_m / px))
    out = []
    for dr in range(-r, r + 1):
        for dc in range(-r, r + 1):
            if math.hypot(dr * px, dc * px) <= radius_m:
                out.append((dr, dc))
    return np.array(out)


def disc_fraction(mask, rows, cols, offs):
    """Share of the disc pixels around (row, col) that are True in mask."""
    H, W = mask.shape
    rr = rows[:, None] + offs[None, :, 0]
    cc = cols[:, None] + offs[None, :, 1]
    ok = (rr >= 0) & (rr < H) & (cc >= 0) & (cc < W)
    vals = np.zeros(rr.shape, bool)
    vals[ok] = mask[rr[ok], cc[ok]]
    return vals.mean(axis=1)


def pick_point_in_patch(comp, rng, offs):
    rows, cols = np.nonzero(comp)
    frac = disc_fraction(comp, rows, cols, offs)
    good = np.nonzero(frac >= 0.75)[0]
    if len(good):
        i = good[rng.integers(len(good))]
        return int(rows[i]), int(cols[i]), float(frac[i]), "random_interior"
    edt = ndimage.distance_transform_edt(comp)
    i = int(np.argmax(edt[rows, cols]))
    return int(rows[i]), int(cols[i]), float(frac[i]), "deepest_pixel_fallback"


def read_s2(manifest, grid):
    import rasterio
    from rasterio.windows import from_bounds
    out = {}
    b = grid["bounds"]
    for inp in manifest["inputs"][:2]:
        year = inp["datetime"][:4]
        bands = {}
        for k in ("red", "green", "blue", "nir"):
            a = inp["assets"][k]
            with rasterio.open(a["href"]) as ds:
                w = from_bounds(*b, transform=ds.transform)
                arr = ds.read(1, window=w, out_shape=(grid["height"], grid["width"]))
            bands[k] = arr.astype(np.float32) * a["scale"] + a["offset"]
            bands[k][arr == a["nodata"]] = np.nan
        out[year] = {"id": inp["id"], "date": inp["datetime"][:10], **bands}
    return out


CACHE = None


def fetch_ortho(coll, bbox3857, retries=4):
    q = (f"?f=png&crs={EPSG3857}&bbox-crs={EPSG3857}"
         f"&bbox={bbox3857[0]:.3f},{bbox3857[1]:.3f},{bbox3857[2]:.3f},{bbox3857[3]:.3f}"
         f"&width={ORTHO_PX}&height={ORTHO_PX}")
    url = OGC.format(c=coll) + q
    import os
    cf = os.path.join(CACHE, hashlib.sha256(url.encode()).hexdigest()[:24]) if CACHE else None
    if cf and os.path.exists(cf + ".png"):
        return Image.open(cf + ".png").convert("RGB"), url, open(cf + ".bbox").read()
    for k in range(retries):
        try:
            with urllib.request.urlopen(url, timeout=90) as r:
                data = r.read()
                cb = r.headers.get("Content-Bbox")
                if r.headers.get("Content-Type", "").startswith("image/png"):
                    if cf:
                        open(cf + ".png", "wb").write(data)
                        open(cf + ".bbox", "w").write(cb or "")
                    return Image.open(io.BytesIO(data)).convert("RGB"), url, cb
        except Exception as e:  # noqa: BLE001
            err = repr(e)
        time.sleep(2 * (k + 1))
    raise RuntimeError(f"ortho fetch failed: {url} {err if 'err' in dir() else ''}")


def stretch(arr, band):
    lo, hi = S2_STRETCH[band]
    x = np.clip((arr - lo) / (hi - lo), 0, 1)
    x = np.nan_to_num(x, nan=0.0)
    return (x * 255).astype(np.uint8)


def s2_chip(s2y, r0, c0, n, fcc=False):
    sl = (slice(r0, r0 + n), slice(c0, c0 + n))
    if fcc:
        rgb = np.dstack([stretch(s2y["nir"][sl], "nir"), stretch(s2y["red"][sl], "red"), stretch(s2y["green"][sl], "green")])
    else:
        rgb = np.dstack([stretch(s2y["red"][sl], "red"), stretch(s2y["green"][sl], "green"), stretch(s2y["blue"][sl], "blue")])
    return Image.fromarray(rgb).resize((ORTHO_PX, ORTHO_PX), Image.NEAREST)


def draw_circle(img, pts_px, scale_m_per_px):
    d = ImageDraw.Draw(img)
    d.line(pts_px + [pts_px[0]], fill=(0, 0, 0), width=5)
    d.line(pts_px + [pts_px[0]], fill=(255, 255, 0), width=2)
    # 100 m scale bar, bottom-left
    L = 100.0 / scale_m_per_px
    y = img.height - 20
    d.rectangle([14, y - 4, 14 + L + 4, y + 8], fill=(0, 0, 0))
    d.line([16, y + 2, 16 + L, y + 2], fill=(255, 255, 255), width=4)
    d.text((18, y - 18), "100 m", fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mask", required=True)
    ap.add_argument("--patches", required=True)
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=20261235)
    ap.add_argument("--no-chips", action="store_true")
    ap.add_argument("--cache", help="optional folder to cache orthophoto PNGs")
    a = ap.parse_args()
    t0 = time.time()
    import os
    os.makedirs(a.out, exist_ok=True)
    rng = np.random.default_rng(a.seed)
    global CACHE
    CACHE = a.cache
    if CACHE:
        os.makedirs(CACHE, exist_ok=True)

    z = np.load(a.mask)
    inc, dec, joint = z["inc"], z["dec"], z["joint"]
    man = json.load(open(a.manifest))
    grid = man["processing"]["grid"]
    gt = grid["transform"]  # affine a,b,c,d,e,f
    x0, px, y0 = gt[2], gt[0], gt[5]
    H, W = grid["height"], grid["width"]
    assert inc.shape == (H, W)

    to_ll = Transformer.from_crs(32629, 4326, always_xy=True)
    to_3857 = Transformer.from_crs(32629, 3857, always_xy=True)
    feats = json.load(open(a.patches))["features"]
    polys = [(f["properties"], shape(f["geometry"])) for f in feats]

    offs = disc_offsets(RADIUS_M)
    units = []
    for cls, m, n in (("increase", inc, N_INC), ("decrease", dec, N_DEC)):
        lab, k = ndimage.label(m, structure=np.ones((3, 3)))
        sizes = ndimage.sum(np.ones_like(lab), lab, index=np.arange(1, k + 1))
        ids = np.arange(1, k + 1)[sizes >= 100]
        chosen = rng.choice(ids, size=n, replace=False)
        for cid in sorted(chosen):
            comp = lab == cid
            r, c, frac, how = pick_point_in_patch(comp, rng, offs)
            x, y = x0 + (c + 0.5) * px, y0 - (r + 0.5) * px
            lon, lat = to_ll.transform(x, y)
            pt = Point(lon, lat)
            props = next((p for p, g in polys if p["change_class"] == cls and g.buffer(1e-5).contains(pt)), None)
            units.append(dict(stratum=cls, patch_id=props["patch_id"] if props else "UNMATCHED",
                              patch_area_ha=props["area_ha"] if props else round(comp.sum() / 100, 2),
                              patch_px=int(comp.sum()), mean_delta=props["mean_delta"] if props else None,
                              row=r, col=c, x=x, y=y, lon=lon, lat=lat,
                              disc_share_in_stratum=round(frac, 3), point_rule=how))

    # no-change controls: joint-valid, not flagged, whole 30 m disc unflagged and valid,
    # and not open water (NDVI < 0 on both dates) -- water is trivially no-change.
    s2 = read_s2(man, grid)
    ndvi = {y: (s2[y]["nir"] - s2[y]["red"]) / (s2[y]["nir"] + s2[y]["red"]) for y in s2}
    water = (ndvi["2018"] < 0) & (ndvi["2025"] < 0)
    clean = joint & ~inc & ~dec & ~water
    rows, cols = np.nonzero(clean)
    edge = (rows >= 15) & (rows < H - 15) & (cols >= 15) & (cols < W - 15)
    rows, cols = rows[edge], cols[edge]
    order = rng.permutation(len(rows))
    taken = []
    for i in order:
        r, c = int(rows[i]), int(cols[i])
        if disc_fraction(clean, np.array([r]), np.array([c]), offs)[0] < 1.0:
            continue
        if any(math.hypot(r - rr, c - cc) < 30 for rr, cc in taken):  # >= 300 m apart
            continue
        taken.append((r, c))
        x, y = x0 + (c + 0.5) * px, y0 - (r + 0.5) * px
        lon, lat = to_ll.transform(x, y)
        units.append(dict(stratum="no_change", patch_id="", patch_area_ha="", patch_px="", mean_delta="",
                          row=r, col=c, x=x, y=y, lon=lon, lat=lat,
                          disc_share_in_stratum=1.0, point_rule="random_clean_disc"))
        if len(taken) == N_CTRL:
            break

    # blind ids: shuffled order
    perm = rng.permutation(len(units))
    for k, i in enumerate(perm):
        units[i]["unit_id"] = f"V{k + 1:02d}"
    units.sort(key=lambda u: u["unit_id"])

    # chips
    chip_log = []
    if not a.no_chips:
        os.makedirs(os.path.join(a.out, "T35_chips"), exist_ok=True)
        ang = np.linspace(0, 2 * np.pi, 73)[:-1]
        try:
            font = ImageFont.load_default(size=18)
        except TypeError:
            font = ImageFont.load_default()
        for u in units:
            x, y = u["x"], u["y"]
            h = WIN_M / 2
            xs = [x - h, x + h, x + h, x - h]
            ys = [y - h, y - h, y + h, y + h]
            X, Y = to_3857.transform(xs, ys)
            bb = (min(X), min(Y), max(X), max(Y))
            cx, cy = to_3857.transform(x + RADIUS_M * np.cos(ang), y + RADIUS_M * np.sin(ang))
            circ = [((ix - bb[0]) / (bb[2] - bb[0]) * ORTHO_PX, (bb[3] - iy) / (bb[3] - bb[1]) * ORTHO_PX)
                    for ix, iy in zip(cx, cy)]
            tiles, rec = {}, {"unit_id": u["unit_id"]}
            for yr, coll in ORTHO.items():
                img, url, cb = fetch_ortho(coll, bb)
                tiles[("ortho", yr)] = draw_circle(img, circ, WIN_M / ORTHO_PX)
                rec[f"ortho_{yr}_url"] = url
                rec[f"ortho_{yr}_content_bbox"] = cb
            # S2 window on the native grid (30 x 30 px, 300 m)
            n = int(WIN_M / px)
            r0, c0 = u["row"] - n // 2, u["col"] - n // 2
            # circle in S2 chip pixel coords (UTM, north-up, no reprojection)
            cs = [((x + RADIUS_M * math.cos(t) - (x0 + c0 * px)) / (n * px) * ORTHO_PX,
                   ((y0 - r0 * px) - (y + RADIUS_M * math.sin(t))) / (n * px) * ORTHO_PX) for t in ang]
            for yr in ("2018", "2025"):
                tiles[("s2rgb", yr)] = draw_circle(s2_chip(s2[yr], r0, c0, n), cs, WIN_M / ORTHO_PX)
                tiles[("s2fcc", yr)] = draw_circle(s2_chip(s2[yr], r0, c0, n, fcc=True), cs, WIN_M / ORTHO_PX)
            pad, head = 8, 34
            sheet = Image.new("RGB", (3 * ORTHO_PX + 4 * pad, 2 * (ORTHO_PX + head) + 3 * pad), (255, 255, 255))
            d = ImageDraw.Draw(sheet)
            labels = {"ortho": "DGT orthophoto {yr} (25 cm)", "s2rgb": "Sentinel-2 true colour {date}",
                      "s2fcc": "Sentinel-2 false colour (NIR-R-G) {date}"}
            for j, yr in enumerate(("2018", "2025")):
                for i, kind in enumerate(("ortho", "s2rgb", "s2fcc")):
                    ox = pad + i * (ORTHO_PX + pad)
                    oy = pad + j * (ORTHO_PX + head + pad)
                    d.text((ox, oy + 6), f"{u['unit_id']}  " + labels[kind].format(yr=yr, date=s2[yr]["date"]),
                           fill=(0, 0, 0), font=font)
                    sheet.paste(tiles[(kind, yr)], (ox, oy + head))
            fn = os.path.join(a.out, "T35_chips", f"{u['unit_id']}.jpg")
            sheet.save(fn, quality=88)
            rec["chip"] = f"T35_chips/{u['unit_id']}.jpg"
            chip_log.append(rec)
            print(u["unit_id"], "ok", flush=True)

    # answer key (not to be opened while labelling)
    key_cols = ["unit_id", "stratum", "patch_id", "patch_area_ha", "patch_px", "mean_delta", "row", "col",
                "x", "y", "lon", "lat", "disc_share_in_stratum", "point_rule"]
    with open(os.path.join(a.out, "T35_answer_key.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=key_cols)
        w.writeheader()
        for u in units:
            w.writerow({k: (round(u[k], 6) if isinstance(u[k], float) else u[k]) for k in key_cols})
    # blind sheet: location only, nothing about the map
    blind_cols = ["unit_id", "lon", "lat", "x_utm29n", "y_utm29n", "chip",
                  "ref_class", "confidence", "cover_2018", "cover_2025", "change_type",
                  "ortho_usable_2018", "ortho_usable_2025", "interpreter", "label_date", "notes"]
    with open(os.path.join(a.out, "T35_labelling_sheet.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=blind_cols)
        w.writeheader()
        for u in units:
            w.writerow({"unit_id": u["unit_id"], "lon": round(u["lon"], 6), "lat": round(u["lat"], 6),
                        "x_utm29n": round(u["x"], 1), "y_utm29n": round(u["y"], 1),
                        "chip": f"T35_chips/{u['unit_id']}.jpg"})
    run = {
        "task": "T35", "seed": a.seed, "n": {"increase": N_INC, "decrease": N_DEC, "no_change": N_CTRL},
        "radius_m": RADIUS_M, "window_m": WIN_M, "ortho_px": ORTHO_PX, "s2_stretch_reflectance": S2_STRETCH,
        "command": " ".join(sys.argv), "python": platform.python_version(),
        "inputs": {p: sha256(p) for p in (a.mask, a.patches, a.manifest)},
        "s2_scenes": {y: s2[y]["id"] for y in s2},
        "ortho_collections": ORTHO, "ortho_endpoint": OGC,
        "water_rule": "NDVI < 0 on both S2 dates", "control_rule": "random joint-valid unflagged non-water pixel whose whole 30 m disc is the same, >= 300 m from other controls, >= 150 m from the grid edge",
        "patch_point_rule": "seeded random pixel whose 30 m disc is >= 75% inside the patch; else the deepest pixel",
        "runtime_s": round(time.time() - t0, 1), "chips": chip_log,
    }
    json.dump(run, open(os.path.join(a.out, "T35_run.json"), "w"), indent=1)
    print("done", round(time.time() - t0, 1), "s")


if __name__ == "__main__":
    main()
