"""T23: effect of the 2018 provider/processing baseline on the Alqueva run.
Usage: python -I t23.py <repo> <outdir> <dir with PC crops B04.tif B08.tif SCL.tif>"""
import sys, json, time, platform, hashlib
from pathlib import Path
import numpy as np
REPO = Path(sys.argv[1]).resolve(); OUT = Path(sys.argv[2]).resolve(); OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(REPO))
from pipeline import run_sensitivity as rs
from pipeline.src import case_study as cs, sensitivity as sv, robustness as rb, reference_cos as rc, provider_pc as pp

CASE = "alqueva_olive"
# COS from the published clipped copies (same polygons as reference_cos.json)
local = {c: json.loads((REPO/"docs/case-study/data"/CASE/f"reference_{c}.geojson").read_text())["features"] for c in ("cos2018v4","cos2025v1")}
rc.fetch_features = lambda collection, bbox, **kw: local[collection]

t0 = time.perf_counter()
loader = rs.Loader(OUT/"_cache")
base = rs._baseline(loader, CASE, keep_obs=True)
cfg = rs.base_config(CASE)
grid = base.grid
print("baseline reproduces", base.summary["reproduces_published_results_json"], base.summary["threshold"], base.summary["increase_area_ha"], base.summary["decrease_area_ha"])

# PC 2018 scene: STAC metadata from the PC STAC API; pixels from the PC data API crop endpoint
# (planetarycomputer.microsoft.com/api/data/v1/item/crop), because the blob host is not reachable here.
# The crop is requested on the exact run grid (EPSG:32629, 584100..594240 E, 4195920..4206040 N, 1014x1012, nearest).
import rasterio
DL = Path(sys.argv[3]).resolve()
roles = {"before": cfg["before_item"], "after": cfg["after_item"], "control_before": cfg["control_before_item"]}
item, rep = pp.find_pc_match(loader.meta[cfg["before_item"]])
p = item.properties
pcmeta = {"before": {"id": item.id, "datetime": p.get("datetime"), "processing_baseline": p.get("s2:processing_baseline"),
    "product_uri": p.get("s2:product_uri"), "granule_id": p.get("s2:granule_id"), "generation_time": p.get("s2:generation_time"),
    "eo_cloud_cover": p.get("eo:cloud_cover"),
    "calibration": {"boa_quantification_value": 10000.0, "boa_add_offset_dn": None,
                    "source": "baseline 02.12 < 04.00: no BOA_ADD_OFFSET (MTD_MSIL2A.xml read by the repo's interop run, interop_planetary_computer.json)"}}}
pcmatch = {"before": rep}
dn = {}
for k, a in (("red","B04"),("nir","B08"),("scl","SCL")):
    with rasterio.open(DL/f"{a}.tif") as r:
        assert r.crs.to_epsg()==32629 and tuple(r.transform)[:6]==(10.0,0.0,584100.0,0.0,-10.0,4206040.0) and (r.width,r.height)==(grid.width,grid.height), (r.transform, grid)
        dn[k] = r.read(1)
bands = {k: cs.to_reflectance(dn[k], 1e-4, 0.0, 0) for k in ("red","nir")}
valid = cs.scl_valid_mask(dn["scl"], cfg["valid_scl"])
for arr in bands.values(): valid &= np.isfinite(arr)
pcobs = {"before": pp.PCObservation(cs.Observation(pcmeta["before"], bands, dn["scl"], valid, cs.compute_index("ndvi", bands)), dn)}
print("PC before", item.id, pcmeta["before"]["processing_baseline"], "valid", int(valid.sum()))

es = {r: base.obs[i] for r, i in {**roles, "control_after": cfg["control_after_item"]}.items()}

def offset_ignored(o):
    # PC 2025 DN = ES DN + 1000 at every pixel (interop_planetary_computer.json, share 1.0), so reading PC DN
    # without BOA_ADD_OFFSET gives ES reflectance + 0.1 in every band.
    bands = {k: o.bands[k] + np.float32(0.1) for k in ("red","nir")}
    return cs.Observation(o.meta, bands, o.scl, o.valid.copy(), cs.compute_index("ndvi", bands))

cos = rs.cos_for(CASE, cfg["bbox"], grid)
def run(name, obs, note):
    b, a, cb, ca = obs["before"], obs["after"], obs["control_before"], obs["control_after"]
    delta, joint = cs.difference(b.index, a.index, b.valid, a.valid)
    control, cj = cs.difference(cb.index, ca.index, cb.valid, ca.valid)
    t, rule = cs.resolve_threshold(cfg["primary_threshold"], cfg["thresholds"], control)
    water = (b.scl == 6) | (a.scl == 6)
    s, inc, dec = sv.change_summary(delta, control, joint, water, t, cfg["min_patch_ha"], 100.0, True)
    s30, inc30, dec30 = sv.change_summary(delta, control, joint, water, 0.30, cfg["min_patch_ha"], 100.0, True)
    ref, dom, _ = rb.reference_definition("ndvi", cos, np.isfinite(delta))
    px = rc.binary_agreement(inc[dom], ref[dom]); poly = rc.polygon_agreement(cos.units25, inc & dom, ref & dom, dom, min_pixels=50)
    bi = b.index[joint]
    return dict(name=name, note=note, threshold=t, threshold_rule=rule,
        control_abs_p99=sv.continuous_p99(control), control_valid=int(cj.sum()),
        before_valid=int(b.valid.sum()), joint_valid=int(joint.sum()),
        before_ndvi_mean=float(np.mean(bi)), before_ndvi_median=float(np.median(bi)),
        delta_median=float(np.nanmedian(delta)), delta_mean=float(np.nanmean(delta)),
        increase_ha=s["increase_area_ha"], decrease_ha=s["decrease_area_ha"],
        increase_patches=s["increase_patches_ge_min"], decrease_patches=s["decrease_patches_ge_min"],
        increase_ha_at_030=s30["increase_area_ha"], decrease_ha_at_030=s30["decrease_area_ha"],
        pixel_f1_cos=px["f1"], polygon_f1_cos=poly["f1"],
        _inc=inc, _dec=dec, _delta=delta, _joint=joint)

pc_ign = {r: offset_ignored(es[r]) for r in ("after","control_before")}
V = [
  run("A_earth_search", es, "published run: ES 2018 PB 05.00 + ES 2025 PB 05.11"),
  run("B_pc2018_es2025", {**es, "before": pcobs["before"].observation}, "only the 2018 scene swapped to PC PB 02.12"),
  run("D_pc_offset_ignored", {"before": pcobs["before"].observation, "after": pc_ign["after"], "control_before": pc_ign["control_before"], "control_after": pc_ign["after"]},
      "error case: PC 2018 PB 02.12 + PC 2025 PB 05.11 read without BOA_ADD_OFFSET (+0.1 reflectance in 2025)"),
]
def double_offset(o):
    # ES COGs are already offset-corrected (earthsearch:boa_offset_applied = true) but the STAC raster:bands
    # still list offset -0.1; applying it again gives ES reflectance - 0.1.
    bands = {k: o.bands[k] - np.float32(0.1) for k in ("red","nir")}
    return cs.Observation(o.meta, bands, o.scl, o.valid.copy(), cs.compute_index("ndvi", bands))
dbl = {r: double_offset(es[r]) for r in ("before","after","control_before")}
V.append(run("E_es_stac_offset_applied_again", {**dbl, "control_after": dbl["after"]},
    "error case: all ES, STAC raster:bands offset -0.1 applied on top of already-corrected DN (all four scenes)"))
A = V[0]
def agree(m1, m2):
    u = (m1 | m2).sum(); return {"jaccard": float((m1 & m2).sum()/u) if u else None, "only_A_ha": float((m1 & ~m2).sum()/100), "only_variant_ha": float((m2 & ~m1).sum()/100)}
rows = []
for v in V:
    r = {k: v[k] for k in v if not k.startswith("_")}
    r["increase_vs_A"] = agree(A["_inc"], v["_inc"]); r["decrease_vs_A"] = agree(A["_dec"], v["_dec"])
    r["increase_ha_diff_vs_A"] = v["increase_ha"] - A["increase_ha"]; r["decrease_ha_diff_vs_A"] = v["decrease_ha"] - A["decrease_ha"]
    rows.append(r)

# where the 2018 NDVI difference sits (ES 05.00 minus PC 02.12), by ES NDVI class
eb, pb = es["before"], pcobs["before"].observation
j = eb.valid & pb.valid
d = (eb.index - pb.index)[j]; e = eb.index[j]
bins = [(-1,0.2,"bare/water <0.2"),(0.2,0.4,"sparse 0.2-0.4"),(0.4,0.6,"moderate 0.4-0.6"),(0.6,1.01,"dense >=0.6")]
by = [{"class": n, "pixels": int(((e>=lo)&(e<hi)).sum()), "median_diff": float(np.median(d[(e>=lo)&(e<hi)])) if ((e>=lo)&(e<hi)).any() else None,
       "median_abs_diff": float(np.median(np.abs(d[(e>=lo)&(e<hi)]))) if ((e>=lo)&(e<hi)).any() else None,
       "p95_abs_diff": float(np.percentile(np.abs(d[(e>=lo)&(e<hi)]),95)) if ((e>=lo)&(e<hi)).any() else None} for lo,hi,n in bins]
refl = {}
for k in ("red","nir"):
    dd = (eb.bands[k] - pb.bands[k])[j]
    refl[k] = {"median_diff": float(np.median(dd)), "mean_diff": float(np.mean(dd)), "median_abs_diff": float(np.median(np.abs(dd))),
               "es_median": float(np.median(eb.bands[k][j])), "pc_median": float(np.median(pb.bands[k][j]))}
    es_dn = np.rint(eb.bands[k]/1e-4)[j]; pc_dn = pcobs["before"].dn[k][j].astype(float)
    refl[k]["median_dn_pc_minus_es"] = float(np.median(pc_dn - es_dn))
ndvi_diff = {"n": int(j.sum()), "mean": float(d.mean()), "median": float(np.median(d)), "median_abs": float(np.median(np.abs(d))),
             "p95_abs": float(np.percentile(np.abs(d),95)), "p99_abs": float(np.percentile(np.abs(d),99)),
             "share_abs_gt_0.30": float((np.abs(d)>0.30).mean()), "share_abs_gt_0.10": float((np.abs(d)>0.10).mean())}
scl = {"identical_share": float((eb.scl==pb.scl).mean()), "water_es": int((eb.scl==6).sum()), "water_pc": int((pb.scl==6).sum()),
       "valid_es": int(eb.valid.sum()), "valid_pc": int(pb.valid.sum())}
a_diff = "not re-read; published interop max |NDVI ES-PC| for 2025-08-21 = 2.98e-07"

def strip(m): return {k: m[k] for k in ("id","datetime","processing_baseline","product_uri","granule_id","generation_time","eo_cloud_cover","calibration")}
out = {"task": "T23", "repo_commit": rs.git_state() if hasattr(rs,"git_state") else None,
       "python": platform.python_version(), "platform": platform.platform(),
       "baseline_reproduces_published": base.summary["reproduces_published_results_json"],
       "es_items": {r: {k: es[r].meta[k] for k in ("id","datetime","processing_baseline","product_uri","earthsearch_boa_offset_applied")} for r in roles},
       "pc_items": pcmeta, "pc_crop_sha256": {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(DL.glob("*.tif"))}, "pc_matching": pcmatch,
       "variants": rows, "before_2018_es_minus_pc": {"ndvi": ndvi_diff, "ndvi_by_es_class": by, "reflectance": refl, "scl": scl},
       "after_2025_max_abs_ndvi_es_minus_pc": a_diff,
       "runtime_s": round(time.perf_counter()-t0,1)}
txt = json.dumps(out, indent=2, default=lambda o: o.item() if hasattr(o,"item") else str(o))
assert "sig=" not in txt
(OUT/"T23_run.json").write_text(txt + "\n")
np.savez_compressed(OUT/"T23_masks.npz", **{f"{v['name']}_inc": v["_inc"] for v in V}, **{f"{v['name']}_dec": v["_dec"] for v in V})
for r in rows: print(r["name"], r["threshold"], round(r["control_abs_p99"],4), round(r["before_ndvi_median"],4), round(r["increase_ha"],2), round(r["decrease_ha"],2), round(r["increase_ha_at_030"],2), round(r["decrease_ha_at_030"],2), round(r["pixel_f1_cos"],4), r["increase_vs_A"]["jaccard"], r["decrease_vs_A"]["jaccard"])
print(json.dumps(out["before_2018_es_minus_pc"], indent=1)); print("after max", a_diff, "runtime", out["runtime_s"])
