"""T43: side-by-side of the Neves-Corvo case with and without median centring.

Usage (repo root = 8280ef0 + T24 series + T43 scratch config, both cases already run with
run / evaluate-cos / run_robustness.py / verify_independent.py):
    python -I t43_compare.py <repo> <out_dir> [<published_commit>]
Reads only files the CLI wrote; recomputes decrease areas at other thresholds, the mine-patch
check and COS class shares from the local delta_bsi.tif rasters.
"""
import csv, json, subprocess, sys
from pathlib import Path
import numpy as np
import rasterio
from rasterio import features
from scipy import ndimage

REPO, OUT = Path(sys.argv[1]), Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
PUBC = sys.argv[3] if len(sys.argv) > 3 else "HEAD~1"
D = REPO / "docs/case-study/data"
CASES = {"centred": "neves_corvo_mine", "uncentred": "neves_corvo_mine_uncentred"}
J = lambda p: json.loads(Path(p).read_text())

def load(case):
    pub = D / case
    r, cos, rob, man = (J(pub / f) for f in ("results.json", "reference_cos.json", "robustness.json", "manifest.json"))
    run = REPO / "pipeline/data/case_studies" / case / r["run_id"]
    with rasterio.open(run / "delta_bsi.tif") as s:
        delta = s.read(1).astype("float64"); tr, crs = s.transform, s.crs
        if s.nodata is not None: delta[delta == s.nodata] = np.nan
    return dict(r=r, cos=cos, rob=rob, man=man, delta=delta, tr=tr, crs=crs, pub=pub)

S = {k: load(v) for k, v in CASES.items()}
shape, tr = S["centred"]["delta"].shape, S["centred"]["tr"]
valid = np.isfinite(S["centred"]["delta"])
assert np.array_equal(valid, np.isfinite(S["uncentred"]["delta"]))
shift = S["centred"]["r"]["delta_centering"]["raw_median_delta_main"]
dd = S["uncentred"]["delta"] - S["centred"]["delta"]
check_shift = float(np.nanmax(np.abs(dd - shift)))  # uncentred = centred + raw median

def patches(mask, min_px=100):
    lab, n = ndimage.label(mask, structure=np.ones((3, 3)))
    if n == 0: return mask & False
    sz = np.bincount(lab.ravel()); keep = sz >= min_px; keep[0] = False
    return keep[lab]

# COS 2025 / 2018 level-4 rasters, burned with the repo's own function from the clipped copies the run used
sys.path.insert(0, str(REPO))
from pipeline.src import reference_cos as rc_mod
from types import SimpleNamespace
GRID = SimpleNamespace(crs=S["centred"]["crs"], height=shape[0], width=shape[1], transform=tr)
def cos_raster(coll, prefix):
    arr, codes = rc_mod.rasterize_classes(J(D / "neves_corvo_mine" / f"reference_{coll}.geojson")["features"], prefix, GRID)
    lut = np.array([""] + codes, dtype=object)
    return lut[arr]
cos25 = cos_raster("cos2025v1", "cos25v1")
cos18 = cos_raster("cos2018v4", "cos18v4")
mine25 = np.array([str(c).startswith("1.6") for c in cos25.ravel()]).reshape(shape)
lvl1 = np.vectorize(lambda c: str(c)[:1] if c else "none", otypes=[object])(cos25)

rows = []
def add(sec, metric, c, u, note=""):
    rows.append(dict(section=sec, metric=metric, centred=c, uncentred=u, note=note))

for k in ("centred", "uncentred"): pass
rc, ru = S["centred"]["r"], S["uncentred"]["r"]
add("main", "delta_centering", rc["delta_centering"]["method"], ru["delta_centering"]["method"])
add("main", "raw median delta (main pair)", shift, ru["delta_centering"]["raw_median_delta_main"])
add("main", "control p99 |delta|", rc["index_summary"]["abs_delta_control_p99"], ru["index_summary"]["abs_delta_control_p99"])
add("main", "control median (before centring)", None, ru["index_summary"]["delta_control"]["median"], "centred control median is 0 by construction")
add("main", "threshold", rc["threshold"]["value"], ru["threshold"]["value"])
for f in ("increase_pixels_raw", "decrease_pixels_raw", "increase_area_ha", "decrease_area_ha",
          "increase_share_of_valid", "decrease_share_of_valid", "control_flagged_share_at_threshold"):
    add("main", f, rc["change"][f], ru["change"][f])
for k, name in (("centred", "centred"), ("uncentred", "uncentred")):
    pass
add("main", "patches (inc/dec)", None, None)
for k in S:
    g = J(S[k]["pub"] / "patches.geojson")["features"]
    n_i = sum(f["properties"]["change_class"] == "increase" for f in g); n_d = len(g) - n_i
    rows[-1][k] = f"{n_i}/{n_d}"
add("main", "independent check", *(J(S[k]["pub"] / "independent_check.json").get("all_match") for k in S))

# COS agreement matrix
for a_c, a_u in zip(S["centred"]["cos"]["agreement_matrix"], S["uncentred"]["cos"]["agreement_matrix"]):
    cat = a_c["reference_category"]; assert cat == a_u["reference_category"]
    for f in ("share_flagged_increase", "share_flagged_decrease", "share_of_all_increase_flags_in_category", "share_of_all_decrease_flags_in_category"):
        add("cos_matrix", f"{cat} | {f}", a_c[f], a_u[f], f"{a_c['pixels']} px")

# mine scoring (robustness reference) + block bootstrap
for k in S: pass
bc, bu = S["centred"]["rob"]["bootstrap"]["results"], S["uncentred"]["rob"]["bootstrap"]["results"]
for blk in bc:
    for m in ("precision", "recall", "f1"):
        c, u = bc[blk][m], bu[blk][m]
        add("bootstrap_mine_1.6x", f"{blk} | {m}", f"{c['estimate']:.3f} [{c['ci_low']:.3f}, {c['ci_high']:.3f}]",
            f"{u['estimate']:.3f} [{u['ci_low']:.3f}, {u['ci_high']:.3f}]", f"{bc[blk]['units']} units")
    add("bootstrap_mine_1.6x", f"{blk} | tp/fp/fn", "/".join(str(bc[blk]["totals"][x]) for x in ("tp", "fp", "fn")),
        "/".join(str(bu[blk]["totals"][x]) for x in ("tp", "fp", "fn")))

# second pair
for k in S: pass
pc, pu = S["centred"]["rob"]["date_pairs"], S["uncentred"]["rob"]["date_pairs"]
sc, su = pc["second_pair"], pu["second_pair"]
add("second_pair", "raw median delta", sc["delta_centering"]["raw_median_delta"], su["delta_centering"]["raw_median_delta"])
add("second_pair", "control p99", sc["abs_delta_control_p99"], su["abs_delta_control_p99"])
add("second_pair", "threshold", sc["threshold"]["value"], su["threshold"]["value"])
add("second_pair", "increase_area_ha", sc["increase_area_ha"], su["increase_area_ha"])
add("second_pair", "decrease_area_ha", sc["decrease_area_ha"], su["decrease_area_ha"])
t2 = str(sc["threshold"]["value"])
add("second_pair", f"mine F1 at own threshold", sc["cos_agreement"][t2]["pixel_level"]["f1"], su["cos_agreement"][t2]["pixel_level"]["f1"])
for key in ("each_pair_at_own_threshold", "both_at_main_threshold_0.05"):
    add("second_pair", f"increase Jaccard main vs second ({key})", pc["increase_overlap_main_vs_second"][key]["jaccard"], pu["increase_overlap_main_vs_second"][key]["jaccard"])

# threshold curve, both directions, from the rasters (patch filter 1 ha, no water exclusion, as published)
curve = []
for t in S["centred"]["rob"]["threshold_curve"]["thresholds"]:
    row = {"threshold": t}
    for k in S:
        d = np.nan_to_num(S[k]["delta"], nan=0.0)
        inc, dec = patches(d > t), patches(d < -t)
        tc = next(x for x in S[k]["rob"]["threshold_curve"]["main_pair"] if abs(x["threshold"] - t) < 1e-9)
        assert abs(inc.sum() / 100 - tc["flagged_area_ha"]) < 1e-6, (k, t)
        row.update({f"{k}_increase_ha": inc.sum() / 100, f"{k}_decrease_ha": dec.sum() / 100,
                    f"{k}_decrease_share_of_valid": float(dec.sum() / valid.sum()),
                    f"{k}_mine_precision": tc["precision"], f"{k}_mine_recall": tc["recall"], f"{k}_mine_f1": tc["f1"],
                    f"{k}_control_flagged_share": tc["control_flagged_share"]})
    curve.append(row)
with open(OUT / "T43_threshold_curve.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(curve[0])); w.writeheader(); w.writerows(curve)
for t in (0.05, 0.075, 0.1):
    r = next(x for x in curve if abs(x["threshold"] - t) < 1e-9)
    add("threshold_alternatives", f"t={t} increase/decrease ha", f"{r['centred_increase_ha']:.2f}/{r['centred_decrease_ha']:.2f}",
        f"{r['uncentred_increase_ha']:.2f}/{r['uncentred_decrease_ha']:.2f}", "0.075 = T26 block-bootstrap alternative (41 % of reps)")
    add("threshold_alternatives", f"t={t} mine F1", r["centred_mine_f1"], r["uncentred_mine_f1"])
# smallest threshold at which the uncentred decrease map drops below 10 % of the valid box
lim = next((x["threshold"] for x in curve if x["uncentred_decrease_share_of_valid"] < 0.10), None)
add("threshold_alternatives", "smallest fine-grid t with uncentred decrease < 10 % of box", None, lim)

# mine patch increase-19 (178 ha) and other centred increase patches
g = J(S["centred"]["pub"] / "patches.geojson")["features"]
from pyproj import Transformer
from shapely.geometry import mapping, shape as shp
from shapely.ops import transform as shp_transform
to_grid = Transformer.from_crs("EPSG:4326", GRID.crs, always_xy=True).transform
poly = features.rasterize([(mapping(shp_transform(to_grid, shp(f["geometry"]))), i + 1) for i, f in enumerate(g)], out_shape=shape, transform=tr, fill=0, dtype="int32")
# patch pixels = the 8-connected component of the centred flags that the (simplified) outline overlaps most
dcen = np.nan_to_num(S["centred"]["delta"])
comp_lab = {}
for cls, m in (("increase", patches(dcen > 0.05)), ("decrease", patches(dcen < -0.05))):
    comp_lab[cls], _ = ndimage.label(m, structure=np.ones((3, 3)))
lab = np.zeros(shape, "int32")
for i, f in enumerate(g):
    cl = comp_lab[f["properties"]["change_class"]]
    ids = cl[(poly == i + 1) & (cl > 0)]
    if ids.size: lab[cl == np.bincount(ids).argmax()] = i + 1
inc_u = patches(np.nan_to_num(S["uncentred"]["delta"]) > 0.05)
dec_u = patches(np.nan_to_num(S["uncentred"]["delta"]) < -0.05)
pt = []
for i, f in enumerate(g):
    m = (lab == i + 1) & valid
    if not m.any(): continue
    du = S["uncentred"]["delta"][m]
    pt.append(dict(patch_id=f["properties"]["patch_id"], change_class=f["properties"]["change_class"],
                   area_ha=f["properties"]["area_ha"], px=int(m.sum()), px_matches_area=bool(abs(m.sum() / 100 - f["properties"]["area_ha"]) < 0.006),
                   median_delta_centred=float(np.median(S["centred"]["delta"][m])), median_delta_raw=float(np.median(du)),
                   share_raw_gt_t=float((du > 0.05).mean()), share_raw_lt_minus_t=float((du < -0.05).mean()),
                   share_in_uncentred_inc_patches=float(inc_u[m].mean()), share_in_uncentred_dec_patches=float(dec_u[m].mean()),
                   share_cos25_mine=float(mine25[m].mean())))
with open(OUT / "T43_centred_patches_raw.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(pt[0])); w.writeheader(); w.writerows(pt)
mp = next(p for p in pt if p["patch_id"] == "increase-19")
for k, v in mp.items():
    if k not in ("patch_id", "change_class"): add("mine_patch_increase-19", k, None, v, "computed on the centred patch outline")
for cls in ("increase", "decrease"):
    sel = [p for p in pt if p["change_class"] == cls]; a = sum(p["area_ha"] for p in sel)
    kept = sum(p["area_ha"] * (p["share_in_uncentred_inc_patches"] if cls == "increase" else p["share_in_uncentred_dec_patches"]) for p in sel)
    add("centred_patches_kept_uncentred", f"{cls}: area of centred patches also flagged {cls} uncentred (ha)", a, round(kept, 2))

# who is in the uncentred decrease map: COS 2025 level 1 (1 artificial incl. mine, 2 agri, 3 pasture, 4 agroforestry, 5 forest, 6 scrub, 9 water)
dec_c = patches(np.nan_to_num(S["centred"]["delta"]) < -0.05)
comp = []
for c in sorted(set(lvl1[valid])):
    m = (lvl1 == c) & valid
    comp.append(dict(cos25_level1=c, valid_px=int(m.sum()), centred_dec_share=float(dec_c[m].mean()), uncentred_dec_share=float(dec_u[m].mean()),
                     uncentred_inc_share=float(inc_u[m].mean()), median_raw_delta=float(np.median(S["uncentred"]["delta"][m]))))
with open(OUT / "T43_cos_level1_composition.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(comp[0])); w.writeheader(); w.writerows(comp)
# stable COS (same level-4 code 2018 and 2025, not water): what share is flagged at all
stable = (cos25 == cos18) & (cos25 != "") & valid & (lvl1 != "9")
add("stable_cos", "share of COS-stable pixels (same level-4 code, not water) flagged decrease", float(dec_c[stable].mean()), float(dec_u[stable].mean()), f"{int(stable.sum())} px")
add("stable_cos", "share of COS-stable pixels flagged increase", float(patches(np.nan_to_num(S['centred']['delta']) > 0.05)[stable].mean()), float(inc_u[stable].mean()))

# reproduction of the published (T24) centred numbers
pub = {f: json.loads(subprocess.run(["git", "-C", str(REPO), "show", f"{PUBC}:docs/case-study/data/neves_corvo_mine/{f}"], capture_output=True, text=True, check=True).stdout) for f in ("results.json", "robustness.json")}
repro = {
    "threshold": pub["results.json"]["threshold"]["value"] == rc["threshold"]["value"],
    "change_block_equal": {k: v for k, v in pub["results.json"]["change"].items()} == rc["change"],
    "bootstrap_block_equal": pub["robustness.json"]["bootstrap"] == S["centred"]["rob"]["bootstrap"],
    "threshold_curve_equal": pub["robustness.json"]["threshold_curve"] == S["centred"]["rob"]["threshold_curve"],
    "second_pair_areas_equal": all(pub["robustness.json"]["date_pairs"]["second_pair"][x] == sc[x] for x in ("threshold", "increase_area_ha", "decrease_area_ha")),
}
with open(OUT / "T43_comparison.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["section", "metric", "centred", "uncentred", "note"]); w.writeheader(); w.writerows(rows)
summary = dict(published_commit=PUBC, uncentred_minus_centred_equals_raw_median_maxerr=check_shift, reproduction_vs_published=repro,
               run_ids={k: S[k]["r"]["run_id"] for k in S}, manifests_code={k: S[k]["man"]["code"] for k in S},
               environment=S["uncentred"]["man"]["environment"], rows=rows, mine_patch=mp, cos_level1=comp)
(OUT / "T43_summary.json").write_text(json.dumps(summary, indent=1, default=str))
print(json.dumps(dict(repro=repro, shift_err=check_shift, mine_patch=mp), indent=1, default=str))
for r in rows: print(r["section"], "|", r["metric"], "|", r["centred"], "|", r["uncentred"], "|", r["note"])
