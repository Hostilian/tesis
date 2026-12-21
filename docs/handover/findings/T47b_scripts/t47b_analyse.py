"""T47b step 3: false-flag breakdown and orthophoto sheets (T47b_rule.md).

Usage: python -I -W ignore t47b_analyse.py <T47b_pred.npz> <cos dir> <outdir>
"""
import io, json, sys, time, urllib.request
from collections import Counter
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from pyproj import Transformer
from rasterio.features import rasterize
from rasterio.transform import Affine
from scipy import ndimage
from shapely.geometry import shape
from shapely.ops import transform as stransform

P = np.load(sys.argv[1]); COS = Path(sys.argv[2]); OUT = Path(sys.argv[3]); OUT.mkdir(parents=True, exist_ok=True)
X0, X1, Y0, Y1 = 540000.0, 590000.0, 4130000.0, 4190000.0
TR = Affine(10, 0, X0, 0, -10, Y1)
F, joint, water = P["flag"], P["joint"], P["water"]
H, W = F.shape
tf = Transformer.from_crs(4326, 32629, always_xy=True).transform


def codes(col, key):
    fc = json.loads((COS / f"{col}_W2.geojson").read_text())["features"]
    lut = sorted({f["properties"][key] for f in fc}); idx = {c: i + 1 for i, c in enumerate(lut)}
    r = rasterize(((stransform(tf, shape(f["geometry"])), idx[f["properties"][key]]) for f in fc),
                  out_shape=(H, W), transform=TR, dtype="uint16")
    labels = {}
    for f in fc:
        labels[f["properties"][key]] = f["properties"].get(key.replace("_c", "_l"), "")
    return r, {i: c for c, i in idx.items()}, labels


c18, l18, lab18 = codes("cos2018v4", "cos18v4_n4_c")
c25, l25, lab25 = codes("cos2025v1", "cos25v1_n4_c")
code18 = np.array([""] + [l18[i] for i in range(1, len(l18) + 1)], dtype=object)
code25 = np.array([""] + [l25[i] for i in range(1, len(l25) + 1)], dtype=object)
p18 = np.isin(c18, [i for i, c in l18.items() if c.startswith("2.2")])
w18 = np.isin(c18, [i for i, c in l18.items() if c.startswith("9")])
p25 = np.isin(c25, [i for i, c in l25.items() if c.startswith("2.2")])
nuts = json.loads((COS / "nuts2.geojson").read_text())
alen = [f for f in nuts["features"] if f["properties"]["nuts2"] == "Alentejo"][0]
inA = rasterize([(stransform(tf, shape(alen["geometry"])), 1)], out_shape=(H, W), transform=TR, dtype="uint8").astype(bool)
D = joint & ~water & ~p18 & ~w18 & inA
FF = F & D & ~p25
nd = {y: np.where(P[f"ndvi{y}"] == -32768, np.nan, P[f"ndvi{y}"] / 1e4).astype("float32") for y in range(2018, 2026)}
g = {y: nd[y] - nd[2018] for y in range(2019, 2026)}
with np.errstate(invalid="ignore"):
    pers = (g[2024] > 0.08) & (g[2025] > 0.08)
tp = int((F & D & p25).sum()); fp = int(FF.sum()); fn = int((~F & D & p25).sum()); tn = int((~F & D & ~p25).sum())
Pp = tp / (tp + fp); Rr = tp / (tp + fn); n = tp + fp + fn + tn; po = (tp + tn) / n
pe = ((tp + fp) * (tp + fn) + (fn + tn) * (fp + tn)) / n / n
res = {"D_ha": round(D.sum() / 100, 1), "scores": dict(P=round(Pp, 4), R=round(Rr, 4), F1=round(2 * Pp * Rr / (Pp + Rr), 4),
       OA=round(po, 4), OA_majority=round(max(tp + fn, fp + tn) / n, 4), kappa=round((po - pe) / (1 - pe), 4),
       flagged_ha=round((tp + fp) / 100, 1), cos_new_perm_ha=round((tp + fn) / 100, 1), false_flag_ha=round(fp / 100, 1))}
ff25 = Counter(code25[c25[FF]]); ff18 = Counter(code18[c18[FF]])
def tab(cnt, lab, lvl):
    agg = Counter()
    for c, v in cnt.items():
        k = ".".join(c.split(".")[:lvl]) if c else "(no COS polygon)"
        agg[k] += v
    return [{"code": k, "label": lab.get(k, "") if lvl == 4 else "", "ha": round(v / 100, 1), "share": round(v / fp, 4)} for k, v in agg.most_common()]
res["FF_by_cos2025_n2"] = tab(ff25, lab25, 2)
res["FF_by_cos2025_n4"] = tab(ff25, lab25, 4)[:15]
res["FF_by_cos2018_n2"] = tab(ff18, lab18, 2)
res["FF_persistence"] = {"persistent_gain_ha": round((FF & pers).sum() / 100, 1), "no_persistent_gain_ha": round((FF & ~pers).sum() / 100, 1)}
res["FF_median_gain_by_year"] = {grp: {str(y): round(float(np.nanmedian(g[y][FF & m])), 4) for y in range(2019, 2026)}
                                 for grp, m in (("persistent", pers), ("not_persistent", ~pers))}
res["FF_median_ndvi_aug2018_2025"] = {grp: [round(float(np.nanmedian(nd[2018][FF & m])), 4), round(float(np.nanmedian(nd[2025][FF & m])), 4)]
                                      for grp, m in (("persistent", pers), ("not_persistent", ~pers))}
# FF by n2 x persistence
rows = []
for k in [r["code"] for r in res["FF_by_cos2025_n2"][:8]]:
    m = FF & np.isin(c25, [i for i, c in l25.items() if c.startswith(k + ".")]) if k != "(no COS polygon)" else FF & (c25 == 0)
    rows.append({"cos2025_n2": k, "ha": round(m.sum() / 100, 1), "persistent_share": round(float((m & pers).sum() / max(m.sum(), 1)), 4)})
res["FF_n2_by_persistence"] = rows
# 20 largest FF patches
lab, nlab = ndimage.label(FF, structure=np.ones((3, 3)))
sizes = ndimage.sum(np.ones_like(lab), lab, index=np.arange(1, nlab + 1))
top = np.argsort(-sizes)[:20] + 1
objs = ndimage.find_objects(lab)
to3857 = Transformer.from_crs(32629, 3857, always_xy=True).transform
patches = []
for rank, L in enumerate(top, 1):
    sl = objs[L - 1]; m = lab[sl] == L
    cc = Counter(code25[c25[sl][m]]).most_common(1)[0][0]
    x0 = X0 + 10 * sl[1].start - 50; x1 = X0 + 10 * sl[1].stop + 50
    y1 = Y1 - 10 * sl[0].start + 50; y0 = Y1 - 10 * sl[0].stop - 50
    s = max(x1 - x0, y1 - y0); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    bb = (cx - s / 2, cy - s / 2, cx + s / 2, cy + s / 2)
    patches.append({"rank": rank, "ha": round(sizes[L - 1] / 100, 1), "cos2025_n4": cc, "cos2025_label": lab25.get(cc, ""),
                    "cos2018_n4": Counter(code18[c18[sl][m]]).most_common(1)[0][0],
                    "persistent_share": round(float(pers[sl][m].mean()), 3),
                    "bbox_utm29": [round(v) for v in bb], "centre_utm29": [round(cx), round(cy)],
                    "ndvi_aug2018": round(float(np.nanmedian(nd[2018][sl][m])), 3), "ndvi_aug2025": round(float(np.nanmedian(nd[2025][sl][m])), 3)})
res["top20_FF_patches"] = patches
E3857 = "http://www.opengis.net/def/crs/EPSG/0/3857"
def ortho(coll, bb, px=420):
    a = to3857(bb[0], bb[1]); b = to3857(bb[2], bb[3])
    url = (f"https://ogcapi.dgterritorio.gov.pt/collections/{coll}/map?f=png&crs={E3857}&bbox-crs={E3857}"
           f"&bbox={a[0]:.2f},{a[1]:.2f},{b[0]:.2f},{b[1]:.2f}&width={px}&height={px}")
    for k in range(5):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                if r.headers.get("Content-Type", "").startswith("image/png"):
                    return Image.open(io.BytesIO(r.read())).convert("RGB")
        except Exception:
            pass
        time.sleep(3 * (k + 1))
    return Image.new("RGB", (px, px), (128, 128, 128))
for sheet in range(4):
    canvas = Image.new("RGB", (2 * 420 + 30, 5 * 440), (255, 255, 255)); d = ImageDraw.Draw(canvas)
    for j, pt in enumerate(patches[sheet * 5:(sheet + 1) * 5]):
        for k, coll in enumerate(("ortos2018-rgb", "ortos2025-rgb")):
            canvas.paste(ortho(coll, pt["bbox_utm29"]), (k * 440, j * 440 + 20))
        d.text((4, j * 440 + 3), f"#{pt['rank']} {pt['ha']} ha  left 2018 | right 2025  side {pt['bbox_utm29'][2]-pt['bbox_utm29'][0]} m", fill=(0, 0, 0))
    canvas.save(OUT / f"T47b_ortho_sheet{sheet + 1}.jpg", quality=80)
(OUT / "T47b_analysis.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
print(json.dumps({k: v for k, v in res.items() if k != "top20_FF_patches"}, indent=1, ensure_ascii=False))
for p in patches: print(p["rank"], p["ha"], p["cos2025_n4"], p["cos2025_label"][:40], p["cos2018_n4"], p["persistent_share"], p["ndvi_aug2018"], p["ndvi_aug2025"])
