"""T16: stratified random accuracy sample for the Alqueva NDVI change map.

Design follows Olofsson et al. (2014, RSE 148:42-57): strata = map classes,
sample size from eq. 13, allocation compared by expected standard errors,
simple random sampling of pixels without replacement inside each stratum.

Usage:
    python T16_make_sample.py <ndvi_mask.npz> <outdir> [--seed 20261219]

Inputs: ndvi_mask.npz from sentinel-handover (written by scripts/t03.py),
holding boolean rasters inc, dec, joint on the published 10 m grid
(EPSG:32629) plus the grid transform.

Outputs (in outdir):
    T16_sample_points.geojson   all points with map stratum (the answer key)
    T16_labelling_sheet.csv     blind sheet: no stratum column, rows shuffled
    T16_design.json             strata sizes, sample-size calc, allocation, seed, hashes
"""
import argparse, csv, hashlib, json
from pathlib import Path
import numpy as np
from pyproj import Transformer

STRATA = ["increase", "decrease", "no_change"]
# Conjectured user's accuracies (Olofsson 2014 eq. 13). increase from the COS
# precision of the published map (0.807); decrease and no_change are guesses.
U_CONJ = {"increase": 0.80, "decrease": 0.60, "no_change": 0.85}
TARGET_SE_OA = 0.02
N_TOTAL = 350                      # eq. 13 gives ~345; rounded up
ALLOCATION = {"increase": 75, "decrease": 75, "no_change": 200}
# Conjectured reference composition of each map stratum, used only to compare
# allocations by expected SE (rows = map stratum, cols = reference class).
P_CONJ = {"increase": [0.80, 0.02, 0.18],
          "decrease": [0.02, 0.60, 0.38],
          "no_change": [0.13, 0.02, 0.85]}
CANDIDATES = {"proportional": None, "equal": [117, 117, 116],
              "100/100/150": [100, 100, 150], "75/75/200 (chosen)": [75, 75, 200],
              "100/50/200": [100, 50, 200], "50/50/250": [50, 50, 250]}
LABEL_COLUMNS = ["point_id", "lon", "lat", "x_utm29n", "y_utm29n",
                 "ref_class", "confidence", "ref_source_2018", "ref_date_2018",
                 "ref_source_2025", "ref_date_2025", "interpreter", "label_date", "notes"]


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def expected_se(W, n, pixel_ha, N_pop):
    W = np.asarray(W, float); n = np.asarray(n, float)
    P = np.array([P_CONJ[s] for s in STRATA]); U = np.diag(P)
    out = {"SE_OA": float(np.sqrt((W**2 * U * (1 - U) / (n - 1)).sum()))}
    for i, s in enumerate(STRATA[:2]):
        out[f"SE_UA_{s}"] = float(np.sqrt(U[i] * (1 - U[i]) / (n[i] - 1)))
    for j, s in enumerate(STRATA):
        out[f"SE_area_{s}_ha"] = float(N_pop * pixel_ha *
                                       np.sqrt((W**2 * P[:, j] * (1 - P[:, j]) / (n - 1)).sum()))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mask"); ap.add_argument("outdir")
    ap.add_argument("--seed", type=int, default=20261219)
    a = ap.parse_args()
    out = Path(a.outdir); out.mkdir(parents=True, exist_ok=True)

    z = np.load(a.mask)
    inc, dec, joint = z["inc"], z["dec"], z["joint"]
    t = z["transform"]; crs = str(z["crs"])
    assert crs == "EPSG:32629", crs
    assert not (inc & dec).any() and not (inc & ~joint).any() and not (dec & ~joint).any()
    strata_mask = {"increase": inc, "decrease": dec, "no_change": joint & ~inc & ~dec}
    N = {s: int(m.sum()) for s, m in strata_mask.items()}
    N_pop = sum(N.values()); assert N_pop == int(joint.sum())
    pixel_ha = abs(t[0] * t[4]) / 10_000
    W = [N[s] / N_pop for s in STRATA]

    S = [np.sqrt(U_CONJ[s] * (1 - U_CONJ[s])) for s in STRATA]
    n_eq13 = {str(se): float((np.dot(W, S) / se) ** 2) for se in (0.02, 0.015, 0.01)}

    cand = {}
    for name, n in CANDIDATES.items():
        if n is None:
            n = list(np.round(np.array(W) * N_TOTAL).astype(int))
        cand[name] = {"n": [int(v) for v in n], **expected_se(W, n, pixel_ha, N_pop)}

    # draw: SRS without replacement within each stratum
    rng = np.random.default_rng(a.seed)
    to_ll = Transformer.from_crs(crs, "EPSG:4326", always_xy=True)
    pts = []
    for s in STRATA:
        flat = np.flatnonzero(strata_mask[s].ravel())
        pick = np.sort(rng.choice(flat, size=ALLOCATION[s], replace=False))
        rows, cols = np.unravel_index(pick, inc.shape)
        for r, c in zip(rows, cols):
            x = t[2] + (c + 0.5) * t[0]; y = t[5] + (r + 0.5) * t[4]
            lon, lat = to_ll.transform(x, y)
            pts.append(dict(stratum=s, row=int(r), col=int(c), x=float(x), y=float(y),
                            lon=round(lon, 7), lat=round(lat, 7)))
    order = rng.permutation(len(pts))          # IDs carry no stratum information
    pts = [pts[i] for i in order]
    for k, p in enumerate(pts, 1):
        p["point_id"] = f"ALQ{k:03d}"

    gj = {"type": "FeatureCollection",
          "name": "T16_sample_points",
          "crs_note": "coordinates are WGS84 lon/lat; x_utm29n/y_utm29n are EPSG:32629 pixel centres",
          "features": [{"type": "Feature",
                        "geometry": {"type": "Point", "coordinates": [p["lon"], p["lat"]]},
                        "properties": {"point_id": p["point_id"], "map_stratum": p["stratum"],
                                       "row": p["row"], "col": p["col"],
                                       "x_utm29n": p["x"], "y_utm29n": p["y"]}} for p in pts]}
    (out / "T16_sample_points.geojson").write_text(json.dumps(gj, indent=1))

    with open(out / "T16_labelling_sheet.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(LABEL_COLUMNS)
        for p in pts:
            w.writerow([p["point_id"], p["lon"], p["lat"], p["x"], p["y"]] + [""] * 9)

    design = {
        "task": "T16 stratified accuracy sample, Alqueva NDVI change map 2018-2025",
        "method": "Olofsson et al. 2014, RSE 148:42-57, doi:10.1016/j.rse.2014.02.015",
        "mask_file": Path(a.mask).name, "mask_sha256": sha256(a.mask),
        "grid": {"crs": crs, "transform": [float(v) for v in t], "shape": list(inc.shape),
                 "pixel_area_ha": pixel_ha},
        "population": "joint-valid pixels of the 2018/2025 pair; 1 assessment unit = 1 pixel",
        "strata": {s: {"N_pixels": N[s], "W": W[i], "map_area_ha": N[s] * pixel_ha,
                       "n": ALLOCATION[s]} for i, s in enumerate(STRATA)},
        "N_pixels_total": N_pop,
        "sample_size": {"formula": "n = (sum W_i S_i / S(O))^2, S_i = sqrt(U_i (1 - U_i))  [eq. 13]",
                        "U_conjectured": U_CONJ, "n_by_target_SE_of_OA": n_eq13,
                        "target_SE_OA": TARGET_SE_OA, "n_used": N_TOTAL},
        "allocation_comparison": {"P_conjectured_rows_map_cols_ref": P_CONJ,
                                  "reference_class_order": STRATA, "candidates": cand},
        "seed": a.seed, "rng": "numpy.random.default_rng (PCG64), numpy " + np.__version__,
    }
    for fn in ("T16_sample_points.geojson", "T16_labelling_sheet.csv"):
        design.setdefault("output_sha256", {})[fn] = sha256(out / fn)
    (out / "T16_design.json").write_text(json.dumps(design, indent=1))
    print(json.dumps({k: design[k] for k in ("strata", "sample_size")}, indent=1))
    for k, v in cand.items():
        print(k, {kk: round(vv, 3) if isinstance(vv, float) else vv for kk, vv in v.items()})


if __name__ == "__main__":
    main()
