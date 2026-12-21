"""Rebuild the alqueva_olive main/control flags and COS reference on the published grid.

STAC (earth-search.aws.element84.com) is blocked in this sandbox, so item metadata
(hrefs, scale, offset) is read from the published manifest.json 'inputs' block and
the same COGs are read from the public sentinel-cogs S3 bucket with the repo's own
case_study functions. COS polygons come from the repo's saved reference geojsons.
"""
import json, sys, os, time
from pathlib import Path
import numpy as np
REPO = Path(os.environ.get("REPO", "/tmp/w/repo"))
sys.path.insert(0, str(REPO))
from pipeline.src import case_study as cs
from pipeline.src import reference_cos as rc
PUB = REPO / "docs/case-study/data/alqueva_olive"
CACHE = Path("/tmp/w/cache")

def grid_from_results(res):
    from affine import Affine
    from rasterio.crs import CRS
    g = res["aoi"]["grid"]
    return cs.Grid(CRS.from_string(g["crs"]), Affine(*g["transform"]), g["width"], g["height"], tuple(g["bounds"]))

def load_all():
    cfg = cs.CaseStudyConfig.from_file(REPO / "pipeline/case_studies/alqueva_olive.json")
    res = json.loads((PUB / "results.json").read_text())
    man = json.loads((PUB / "manifest.json").read_text())
    meta = {m["id"]: m for m in man["inputs"]}
    grid_pub = grid_from_results(res)
    grid = cs.reference_grid(meta[cfg.before_item], cfg.bbox)
    assert grid.as_dict() == grid_pub.as_dict(), (grid.as_dict(), grid_pub.as_dict())
    f = CACHE / "obs.npz"
    if f.exists():
        z = np.load(f); arrs = {k: z[k] for k in z.files}
    else:
        arrs = {}
        for iid in [cfg.before_item, cfg.after_item, cfg.control_before_item]:
            o = cs.load_observation(meta[iid], grid, cfg.index, cfg.valid_scl)
            arrs[iid + "|idx"] = o.index; arrs[iid + "|valid"] = o.valid; arrs[iid + "|scl"] = o.scl
        np.savez(f, **arrs)
    return cfg, res, grid, meta, arrs

def build(cfg, grid, arrs, threshold=None):
    g = lambda i, k: arrs[f"{i}|{k}"]
    b, a = cfg.before_item, cfg.after_item
    cb, ca = cfg.control_before_item, cfg.control_after_item
    delta, joint = cs.difference(g(b,"idx"), g(a,"idx"), g(b,"valid"), g(a,"valid"))
    control, cjoint = cs.difference(g(cb,"idx"), g(ca,"idx"), g(cb,"valid"), g(ca,"valid"))
    t, rule = cs.resolve_threshold(cfg.primary_threshold, cfg.thresholds, control)
    if threshold is not None: t = threshold
    min_px = max(1, int(np.ceil(cfg.min_patch_ha * 10_000 / grid.pixel_size**2)))
    water = (g(b,"scl") == 6) | (g(a,"scl") == 6)
    cwater = (g(cb,"scl") == 6) | (g(ca,"scl") == 6)
    return dict(delta=delta, joint=joint, control=control, cjoint=cjoint, t=t, rule=rule,
                min_px=min_px, water=water, cwater=cwater)

def flags(delta, t, water, min_px):
    inc, dec = cs.flag_changes(delta, t)
    inc &= ~water; dec &= ~water
    return cs.keep_patches_ge(inc, min_px), cs.keep_patches_ge(dec, min_px)

def load_cos(grid):
    out = {}
    for year, (coll, prefix) in rc.COLLECTIONS.items():
        feats = json.loads((PUB / f"reference_{coll}.geojson").read_text())["features"]
        raster, codes = rc.rasterize_classes(feats, prefix, grid)
        out[year] = (feats, prefix, raster, codes)
    _, _, r18, c18 = out["2018"]; f25, p25, r25, c25 = out["2025"]
    perm = lambda c: c.startswith(rc.PERMANENT_CROP_PREFIX)
    return dict(perm18=rc.code_mask(r18, c18, perm), perm25=rc.code_mask(r25, c25, perm),
                covered=(r18 > 0) & (r25 > 0), units25=rc.polygon_units(f25, p25, grid),
                n18=len(out["2018"][0]), n25=len(f25))
