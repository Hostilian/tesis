"""T16b: stratified accuracy sample with an omission-buffer stratum (Olofsson et al. 2020).

Usage: python -I T16b_make_sample.py <ndvi_mask.npz> <outdir> [--seed 20261220] [--buffer-m 100]
Rule: ../T16b_rule.md (written before the draw).
"""
import argparse, csv, hashlib, json
from pathlib import Path
import numpy as np
from pyproj import Transformer
from scipy import ndimage as nd

STRATA = ["increase", "decrease", "buffer", "no_change_rest"]
MAP_CLASS = {"increase": "increase", "decrease": "decrease", "buffer": "no_change", "no_change_rest": "no_change"}
ALLOCATION = {"increase": 75, "decrease": 75, "buffer": 75, "no_change_rest": 200}
LABEL_COLUMNS = ["point_id", "lon", "lat", "x_utm29n", "y_utm29n",
                 "ref_class", "confidence", "ref_source_2018", "ref_date_2018",
                 "ref_source_2025", "ref_date_2025", "interpreter", "label_date", "notes"]


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def strata_masks(z, buffer_m):
    inc, dec, joint = z["inc"], z["dec"], z["joint"]
    t = z["transform"]
    assert abs(t[0]) == abs(t[4])
    dist = nd.distance_transform_edt(~(inc | dec)) * abs(t[0])
    nc = joint & ~inc & ~dec
    buf = nc & (dist <= buffer_m)
    return {"increase": inc, "decrease": dec, "buffer": buf, "no_change_rest": nc & ~buf}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mask"); ap.add_argument("outdir")
    ap.add_argument("--seed", type=int, default=20261220)
    ap.add_argument("--buffer-m", type=float, default=100.0)
    a = ap.parse_args()
    out = Path(a.outdir); out.mkdir(parents=True, exist_ok=True)
    z = np.load(a.mask)
    t = z["transform"]; crs = str(z["crs"]); assert crs == "EPSG:32629"
    sm = strata_masks(z, a.buffer_m)
    N = {s: int(m.sum()) for s, m in sm.items()}
    assert sum(N.values()) == int(z["joint"].sum())
    pixel_ha = abs(t[0] * t[4]) / 10_000

    rng = np.random.default_rng(a.seed)
    to_ll = Transformer.from_crs(crs, "EPSG:4326", always_xy=True)
    pts = []
    for s in STRATA:
        flat = np.flatnonzero(sm[s].ravel())
        pick = np.sort(rng.choice(flat, size=ALLOCATION[s], replace=False))
        rows, cols = np.unravel_index(pick, sm[s].shape)
        for r, c in zip(rows, cols):
            x = t[2] + (c + 0.5) * t[0]; y = t[5] + (r + 0.5) * t[4]
            lon, lat = to_ll.transform(x, y)
            pts.append(dict(stratum=s, row=int(r), col=int(c), x=float(x), y=float(y),
                            lon=round(lon, 7), lat=round(lat, 7)))
    order = rng.permutation(len(pts)); pts = [pts[i] for i in order]
    for k, p in enumerate(pts, 1):
        p["point_id"] = f"ALQ{k:03d}"

    gj = {"type": "FeatureCollection", "name": "T16b_sample_points",
          "crs_note": "WGS84 lon/lat; x_utm29n/y_utm29n are EPSG:32629 pixel centres",
          "features": [{"type": "Feature", "geometry": {"type": "Point", "coordinates": [p["lon"], p["lat"]]},
                        "properties": {"point_id": p["point_id"], "map_stratum": p["stratum"],
                                       "map_class": MAP_CLASS[p["stratum"]], "row": p["row"], "col": p["col"],
                                       "x_utm29n": p["x"], "y_utm29n": p["y"]}} for p in pts]}
    (out / "T16b_answer_key_points.geojson").write_text(json.dumps(gj, indent=1))
    with open(out / "T16b_labelling_sheet.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(LABEL_COLUMNS)
        for p in pts:
            w.writerow([p["point_id"], p["lon"], p["lat"], p["x"], p["y"]] + [""] * 9)
    design = {"task": "T16b stratified accuracy sample with omission-buffer stratum, Alqueva 2018-2025",
              "method": "Olofsson et al. 2014 (doi:10.1016/j.rse.2014.02.015); buffer stratum per Olofsson et al. 2020 "
                        "(doi:10.1016/j.rse.2019.111492); estimators for strata != map classes per Stehman 2014 "
                        "(doi:10.1080/01431161.2014.930207)",
              "rule_file": "T16b_rule.md", "rule_sha256": sha256(Path(__file__).resolve().parent.parent / "T16b_rule.md"),
              "mask_file": Path(a.mask).name, "mask_sha256": sha256(a.mask),
              "grid": {"crs": crs, "transform": [float(v) for v in t], "shape": list(z["inc"].shape), "pixel_area_ha": pixel_ha},
              "buffer_m": a.buffer_m,
              "strata": {s: {"map_class": MAP_CLASS[s], "N_pixels": N[s], "area_ha": N[s] * pixel_ha,
                             "n": ALLOCATION[s]} for s in STRATA},
              "N_pixels_total": sum(N.values()), "seed": a.seed,
              "rng": "numpy.random.default_rng (PCG64), numpy " + np.__version__}
    design["output_sha256"] = {fn: sha256(out / fn) for fn in ("T16b_answer_key_points.geojson", "T16b_labelling_sheet.csv")}
    (out / "T16b_design.json").write_text(json.dumps(design, indent=1))
    print(json.dumps(design["strata"], indent=1))


if __name__ == "__main__":
    main()
