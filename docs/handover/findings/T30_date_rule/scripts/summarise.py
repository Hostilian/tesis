"""T30: summarise base vs 13-Aug variants (run from repo root)."""
import json, sys, glob, csv
import numpy as np, rasterio
R = "docs/case-study/data"
def latest(c, v):
    d = sorted(glob.glob(f"pipeline/data/case_studies/{c}_{v}/*/change_classes.tif"))[-1]
    with rasterio.open(d) as s: return s.read(1)
out = []
for c in ["alqueva_olive", "neves_corvo_mine"]:
    base_cls = latest(c, "base")
    for v in ["base", "a13", "a13c"]:
        r = json.load(open(f"{R}/{c}_{v}/results.json")); cos = json.load(open(f"{R}/{c}_{v}/reference_cos.json"))
        pats = json.load(open(f"{R}/{c}_{v}/patches.geojson"))["features"]
        ch = r["change"]; cls = latest(c, v)
        vals = np.unique(base_cls)
        row = dict(case=c, variant=v, after=r["dates"].get("after"), control=f'{r["dates"].get("control_before","")[:10]}->{r["dates"].get("control_after","")[:10]}',
                   p99=r["threshold"]["rule"].split("=")[-1].strip(), threshold=r["threshold"]["value"],
                   raw_median_delta=round(r["delta_centering"].get("raw_median_delta_main", float("nan")), 4),
                   inc_ha=ch["increase_area_ha"], dec_ha=ch["decrease_area_ha"],
                   n_inc_patches=sum(1 for f in pats if f["properties"].get("change_class") == "increase"),
                   n_dec_patches=sum(1 for f in pats if f["properties"].get("change_class") == "decrease"))
        for name, code in (("inc", 1), ("dec", 2)):
            a, b = base_cls == code, cls == code
            row[f"{name}_jaccard_vs_published"] = round(float((a & b).sum() / max((a | b).sum(), 1)), 3)
            row[f"{name}_share_of_published_kept"] = round(float((a & b).sum() / max(a.sum(), 1)), 3)
        s30 = [s for s in r["sensitivity"] if abs(s["threshold"] - 0.30 if c.startswith("alq") else s["threshold"] - 0.05) < 1e-9]
        if s30: row["raw_inc_px_at_published_t"] = s30[0]["main_increase_pixels"]; row["raw_dec_px_at_published_t"] = s30[0]["main_decrease_pixels"]
        if "new_permanent_crop_vs_ndvi_increase" in cos:
            p = cos["new_permanent_crop_vs_ndvi_increase"]
            row.update(pixel_f1=round(p["pixel_level"]["f1"], 3), pixel_precision=round(p["pixel_level"]["precision"], 3), pixel_recall=round(p["pixel_level"]["recall"], 3), polygon_f1=round(p["polygon_level"]["f1"], 3))
        for m in cos["agreement_matrix"]:
            if "mining" in m["reference_category"]:
                row[f'{m["reference_category"][:30]}_share_flag_inc'] = m["share_flagged_increase"]; row[f'{m["reference_category"][:30]}_share_flag_dec'] = m["share_flagged_decrease"]
        out.append(row)
json.dump(out, open(sys.argv[1], "w"), indent=1)
for o in out: print(o)
