"""T46 step 1: split the mapped 2018->2025 NDVI increase of each box by COS class and
write per-1-km-block area tables for the water bootstrap.

For each box the published increase mask is rebuilt with the repo's own functions
(public Sentinel-2 L2A COGs, hrefs from the published manifest), at the published
threshold, and checked against the published increase area. COS2018v4/COS2025v1 are
rasterised on the same grid. Alqueva uses the repo's saved COS geojsons; box 2 COS is
fetched from the DGT OGC API and saved.

Usage:
  REPO=<tesis checkout at 8280ef0> python -I t46_areas.py <handover_dir> <outdir>
"""
import json, os, sys
from pathlib import Path
import numpy as np

REPO = Path(os.environ["REPO"])
sys.path.insert(0, str(REPO))
from pipeline.src import case_study as cs          # noqa: E402
from pipeline.src import reference_cos as rc       # noqa: E402

HO = Path(sys.argv[1])
OUT = Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)

CASES = {
    "alqueva_olive": dict(
        config=REPO / "pipeline/case_studies/alqueva_olive.json",
        pub=REPO / "docs/case-study/data/alqueva_olive",
        threshold=0.30, published_inc_ha=2260.19, published_dec_ha=372.39,
        cos_saved=True, first_year=HO / "T20_data/T20_pixel_first_year_published_ends.npy"),
    "alentejo_box2": dict(
        config=HO / "T10_data/alentejo_box2.json",
        pub=HO / "T33_data/cli_outputs",
        threshold=0.15, published_inc_ha=1696.80, published_dec_ha=928.17,
        cos_saved=False, first_year=None),
}

# COS Serie 2 level-4 permanent-crop classes -> water type (labels read from the geojson
# 'n4_l' field: 'Olival em sebe', 'Olival em copa de alta densidade', ...).
TYPE_OF = {
    "2.2.3.3": "olive_hedgerow",       # Olival em sebe
    "2.2.3.2": "olive_canopy_hd",      # Olival em copa de alta densidade
    "2.2.3.1": "olive_canopy_ld",      # Olival em copa de baixa densidade
    "2.2.2.3": "orchard_hedgerow",     # Pomares em sebe
    "2.2.2.2": "orchard_canopy_hd",    # Pomares em copa de alta densidade
    "2.2.2.1": "orchard_canopy_ld",    # Pomares em copa de baixa densidade
    "2.2.1.1": "vineyard",             # Vinhas
}
TYPES = list(TYPE_OF.values()) + ["not_permanent"]
GREEN_2018 = 0.50   # A-11: Aug-2018 NDVI >= 0.50 read as a green (irrigated) summer crop
BLOCK_PX = 100      # 1 km blocks, as T06/T33


def grid_from_results(res):
    from affine import Affine
    from rasterio.crs import CRS
    g = res["aoi"]["grid"]
    return cs.Grid(CRS.from_string(g["crs"]), Affine(*g["transform"]), g["width"], g["height"], tuple(g["bounds"]))


def cos_layers(case, c, cfg, grid):
    out = {}
    for year, (coll, prefix) in rc.COLLECTIONS.items():
        if c["cos_saved"]:
            feats = json.loads((c["pub"] / f"reference_{coll}.geojson").read_text())["features"]
        else:
            f = OUT / f"T46_{case}_{coll}.geojson"
            if f.exists():
                feats = json.loads(f.read_text())["features"]
            else:
                feats = rc.fetch_features(coll, cfg.bbox)
                f.write_text(json.dumps({"type": "FeatureCollection", "features": feats}))
        raster, codes = rc.rasterize_classes(feats, prefix, grid)
        out[year] = (raster, codes)
    return out


def code_grid(raster, codes):
    """raster holds 1-based indices into codes (0 = no polygon)."""
    lut = np.array([""] + list(codes), dtype=object)
    return lut[raster]


def main():
    summary = {}
    for case, c in CASES.items():
        cfg = cs.CaseStudyConfig.from_file(c["config"])
        res = json.loads((c["pub"] / "results.json").read_text())
        man = json.loads((c["pub"] / "manifest.json").read_text())
        meta = {m["id"]: m for m in man["inputs"]}
        grid = grid_from_results(res)
        g2 = cs.reference_grid(meta[cfg.before_item], cfg.bbox)
        assert g2.as_dict() == grid.as_dict()
        obs = {i: cs.load_observation(meta[i], grid, cfg.index, cfg.valid_scl)
               for i in (cfg.before_item, cfg.after_item)}
        b, a = obs[cfg.before_item], obs[cfg.after_item]
        delta, joint = cs.difference(b.index, a.index, b.valid, a.valid)
        min_px = max(1, int(np.ceil(cfg.min_patch_ha * 10_000 / grid.pixel_size ** 2)))
        inc, dec = cs.flag_changes(delta, c["threshold"])
        water = (b.scl == 6) | (a.scl == 6)
        inc = cs.keep_patches_ge(inc & ~water, min_px)
        dec = cs.keep_patches_ge(dec & ~water, min_px)
        px_ha = grid.pixel_size ** 2 / 10_000
        inc_ha, dec_ha = round(inc.sum() * px_ha, 2), round(dec.sum() * px_ha, 2)
        assert abs(inc_ha - c["published_inc_ha"]) < 0.01, (case, inc_ha)
        assert abs(dec_ha - c["published_dec_ha"]) < 0.01, (case, dec_ha)

        L = cos_layers(case, c, cfg, grid)
        c18 = code_grid(*L["2018"]); c25 = code_grid(*L["2025"])
        perm18 = np.char.startswith(c18.astype(str), "2.2.")
        perm25 = np.char.startswith(c25.astype(str), "2.2.")
        covered = (c18 != "") & (c25 != "")
        type25 = np.full(c25.shape, len(TYPES) - 1, np.uint8)
        for code, t in TYPE_OF.items():
            type25[c25 == code] = TYPES.index(t)
        # cos change class: 0 new perm, 1 stable perm, 2 perm lost, 3 other (not perm either year), 4 no COS
        cchg = np.full(c25.shape, 3, np.uint8)
        cchg[perm25 & ~perm18] = 0
        cchg[perm25 & perm18] = 1
        cchg[~perm25 & perm18] = 2
        cchg[~covered] = 4
        ndvi18 = b.index
        green18 = np.where(np.isfinite(ndvi18), ndvi18 >= GREEN_2018, False)
        if c["first_year"] is not None:
            fy = np.load(c["first_year"])
            assert fy.shape == inc.shape
            young = (fy >= 2022)                      # first crossed +0.30 in 2022-2025
        else:
            young = np.zeros_like(inc)

        np.savez_compressed(OUT / f"T46_{case}_pixels.npz", inc=inc, dec=dec, cchg=cchg, type25=type25,
                            green18=green18, young=young, joint=joint)

        # per-block table: one row per (block, flag, cchg, type25, green18, young) with pixel count
        H, W = inc.shape
        rows = []
        by, bx = np.divmod(np.arange(H * W), W)
        blk = (by // BLOCK_PX) * int(np.ceil(W / BLOCK_PX)) + (bx // BLOCK_PX)
        key = np.stack([blk.reshape(H, W).ravel(), inc.ravel().astype(int), cchg.ravel(), type25.ravel(),
                        green18.ravel().astype(int), young.ravel().astype(int)], 1)
        uniq, cnt = np.unique(key, axis=0, return_counts=True)
        import csv
        with open(OUT / f"T46_{case}_blocks.csv", "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["block", "inc", "cos_change", "type25", "green_aug2018", "young_first_cross_2022plus", "pixels"])
            for u, n in zip(uniq, cnt):
                w.writerow([u[0], u[1], ["new_perm", "stable_perm", "perm_lost", "other", "no_cos"][u[2]],
                            TYPES[u[3]], u[4], u[5], n])

        # headline split
        def ha(m): return round(float(m.sum()) * px_ha, 2)
        s = dict(threshold=c["threshold"], increase_ha=inc_ha, decrease_ha=dec_ha,
                 n_blocks=int(blk.max()) + 1,
                 inc_by_cos_change={k: ha(inc & (cchg == i)) for i, k in enumerate(["new_perm", "stable_perm", "perm_lost", "other", "no_cos"])},
                 inc_new_perm_by_type={t: ha(inc & (cchg == 0) & (type25 == i)) for i, t in enumerate(TYPES)},
                 inc_stable_perm_by_type={t: ha(inc & (cchg == 1) & (type25 == i)) for i, t in enumerate(TYPES)},
                 cos_new_perm_all_by_type={t: ha((cchg == 0) & (type25 == i)) for i, t in enumerate(TYPES)},
                 cos_new_perm_all_ha=ha(cchg == 0),
                 cos_new_perm_green_aug2018_ha=ha((cchg == 0) & green18),
                 cos_new_perm_flagged_dec_ha=ha((cchg == 0) & dec),
                 inc_new_perm_green_aug2018_ha=ha(inc & (cchg == 0) & green18),
                 inc_young_ha=ha(inc & young) if c["first_year"] is not None else None,
                 inc_new_perm_young_ha=ha(inc & (cchg == 0) & young) if c["first_year"] is not None else None)
        summary[case] = s
        print(case, json.dumps(s, indent=1))
    json.dump(summary, open(OUT / "T46_area_split.json", "w"), indent=1)


if __name__ == "__main__":
    main()
