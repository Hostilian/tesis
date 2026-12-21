"""T38 (from T34): compare a case's increase/decrease patches with OSM orchard/vineyard/farmland polygons.
Usage: python -I t34_osm.py <case_data_dir> <osm_land_use.geojson> <out_dir>"""
import json, sys, os, numpy as np
from collections import defaultdict
from shapely.geometry import shape, mapping, box
from shapely.ops import transform, unary_union
from pyproj import Transformer
from rasterio.features import rasterize
from rasterio.transform import Affine

case, osmf, out = sys.argv[1:4]
res = json.load(open(f"{case}/results.json"))
g = res["aoi"]["grid"]; T = Affine(*g["transform"]); W, H = g["width"], g["height"]
tr = Transformer.from_crs(4326, 32629, always_xy=True).transform
grid_box = box(*g["bounds"])
def utm(geom): return transform(tr, shape(geom)).buffer(0)  # noqa
def ras(geoms):
    geoms=[x for x in geoms if not x.is_empty]
    if not geoms: return np.zeros((H,W),bool)
    return rasterize([(x,1) for x in geoms], out_shape=(H,W), transform=T, fill=0, dtype="uint8").astype(bool)

patches = json.load(open(f"{case}/patches.geojson"))["features"]
P = [(f["properties"]["patch_id"], f["properties"]["change_class"], f["properties"]["area_ha"], utm(f["geometry"])) for f in patches]
inc = ras([p[3] for p in P if p[1]=="increase"]); dec = ras([p[3] for p in P if p[1]=="decrease"])

cos18 = json.load(open(f"{case}/reference_cos2018v4.geojson"))["features"]
cos25 = json.load(open(f"{case}/reference_cos2025v1.geojson"))["features"]
c18perm = ras([utm(f["geometry"]) for f in cos18 if f["properties"]["cos18v4_n4_c"].startswith("2.2")])
c25perm = ras([utm(f["geometry"]) for f in cos25 if f["properties"]["cos25v1_n4_c"].startswith("2.2")])
c18water = ras([utm(f["geometry"]) for f in cos18 if f["properties"]["cos18v4_n4_c"].startswith("9")])

osm = json.load(open(osmf))
fields = []
for f in osm["features"]:
    p = f["properties"]
    if p["class"] not in ("orchard","vineyard","farmland"): continue
    geom = utm(f["geometry"]).intersection(grid_box)
    if geom.is_empty or geom.area < 1: continue
    rec = p["osm_record"][0] if p["osm_record"] else ""
    ver = int(rec.split("@")[1]) if "@" in rec else None
    fields.append(dict(osm_record=rec.split("@")[0], osm_version=ver, osm_last_edit=p["osm_update_time"][0][:10],
                       cls=p["class"], geom=geom))
perm_geoms = [x["geom"] for x in fields if x["cls"] in ("orchard","vineyard")]
osm_perm = ras(perm_geoms); osm_farm = ras([x["geom"] for x in fields if x["cls"]=="farmland"]) & ~osm_perm
ha = 0.01  # one 10 m pixel = 0.01 ha
box_ha = W*H*ha

def share(a,b): return float((a&b).sum()/max(a.sum(),1))
out_stats = {"data_status":"observation_derived_result (patches) vs public_observation (OSM, COS)",
  "grid_pixels": W*H, "box_ha": round(box_ha,2),
  "osm_fields_in_box": {c: sum(1 for x in fields if x["cls"]==c) for c in ("orchard","vineyard","farmland")},
  "osm_perm_ha": round(osm_perm.sum()*ha,2), "osm_farmland_only_ha": round(osm_farm.sum()*ha,2),
  "osm_perm_share_of_box": round(osm_perm.mean(),4)}

# --- 1. patch level
rows=[]
for pid, cc, a, geom in P:
    m = ras([geom]); n = m.sum()
    rows.append(dict(patch_id=pid, change_class=cc, area_ha=a, pixels=int(n),
        frac_osm_orchard_vineyard=round(share(m,osm_perm),3), frac_osm_farmland=round(share(m,osm_farm),3),
        frac_cos2018_perm=round(share(m,c18perm),3), frac_cos2025_perm=round(share(m,c25perm),3)))
def summ(cls, thr):
    r=[x for x in rows if x["change_class"]==cls]
    hit=[x for x in r if x["frac_osm_orchard_vineyard"]>=thr]
    return dict(patches=len(r), hits=len(hit), hit_rate_count=round(len(hit)/len(r),3),
                area_ha=round(sum(x["area_ha"] for x in r),2), hit_area_ha=round(sum(x["area_ha"] for x in hit),2),
                hit_rate_area=round(sum(x["area_ha"] for x in hit)/sum(x["area_ha"] for x in r),3))
not_flag = ~(inc|dec)
out_stats["patch_level"] = {f"{cls}_thr{t}": summ(cls,t) for cls in ("increase","decrease") for t in (0.5,0.1)}
out_stats["area_shares"] = {
  "increase_area_in_osm_orchard_vineyard": round(share(inc,osm_perm),4),
  "increase_area_in_osm_farmland_only": round(share(inc,osm_farm),4),
  "increase_area_in_no_osm_landuse": round(share(inc,~(osm_perm|osm_farm)),4),
  "decrease_area_in_osm_orchard_vineyard": round(share(dec,osm_perm),4),
  "decrease_area_in_osm_farmland_only": round(share(dec,osm_farm),4),
  "unflagged_area_in_osm_orchard_vineyard": round(share(not_flag,osm_perm),4),
  "lift_increase_vs_unflagged": round(share(inc,osm_perm)/share(not_flag,osm_perm),2)}

# --- 2. field level (orchard + vineyard)
frows=[]
pre_cut = "2018-08-18"
for x in fields:
    if x["cls"] not in ("orchard","vineyard"): continue
    m = ras([x["geom"]]); n=int(m.sum())
    if n==0: continue
    f18 = share(m,c18perm)
    frows.append(dict(osm_record=x["osm_record"], osm_version=x["osm_version"], osm_last_edit=x["osm_last_edit"], osm_class=x["cls"],
        area_ha_in_box=round(x["geom"].area/1e4,2), pixels=n,
        frac_flag_increase=round(share(m,inc),3), frac_flag_decrease=round(share(m,dec),3),
        frac_cos2018_perm=round(f18,3), frac_cos2025_perm=round(share(m,c25perm),3),
        status_2018=("permanent_crop_in_cos2018" if f18>=0.5 else "not_permanent_crop_in_cos2018"),
        mapped_before_2018_scene=(x["osm_version"]==1 and x["osm_last_edit"]<pre_cut)))
def fsum(sel, min_ha=1.0):
    r=[x for x in frows if sel(x) and x["area_ha_in_box"]>=min_ha]
    if not r: return {"fields":0}
    det=[x for x in r if x["frac_flag_increase"]>=0.5]; part=[x for x in r if 0.1<=x["frac_flag_increase"]<0.5]
    A=sum(x["area_ha_in_box"] for x in r); fl=sum(x["frac_flag_increase"]*x["area_ha_in_box"] for x in r)
    return dict(fields=len(r), area_ha=round(A,1), detected_ge50pct=len(det), partly_10_50pct=len(part),
                missed_lt10pct=len(r)-len(det)-len(part), detection_rate_count=round(len(det)/len(r),3),
                area_share_flagged_increase=round(fl/A,3))
out_stats["field_level_min1ha"] = {
  "all_orchard_vineyard": fsum(lambda x: True),
  "new_since_cos2018 (cos2018 not perm)": fsum(lambda x: x["status_2018"]=="not_permanent_crop_in_cos2018"),
  "already_perm_in_cos2018": fsum(lambda x: x["status_2018"]=="permanent_crop_in_cos2018"),
  "osm_v1_last_edit_before_2018-08-18": fsum(lambda x: x["mapped_before_2018_scene"]),
  "orchard_only": fsum(lambda x: x["osm_class"]=="orchard"),
  "vineyard_only": fsum(lambda x: x["osm_class"]=="vineyard")}

# --- 3. pixel scores against OSM-derived target, same style as reference_cos.json
def prf(pred, tgt, valid):
    p=pred&valid; t=tgt&valid; tp=int((p&t).sum()); fp=int((p&~t).sum()); fn=int((~p&t).sum())
    pr=tp/max(tp+fp,1); rc=tp/max(tp+fn,1); return dict(tp=tp,fp=fp,fn=fn,precision=round(pr,3),recall=round(rc,3),f1=round(2*pr*rc/max(pr+rc,1e-9),3))
valid = ~c18water
out_stats["pixel_scores_increase_patches"] = {
 "target_osm_perm_not_cos2018_perm": prf(inc, osm_perm & ~c18perm, valid),
 "target_osm_perm_any": prf(inc, osm_perm, valid),
 "target_cos_new_perm_patch_mask (for comparison)": prf(inc, c25perm & ~c18perm, valid),
 "osm_vs_cos2025_perm_agreement": prf(osm_perm, c25perm, valid),
 "published_domain__not_cos2018_perm__target_osm_perm": prf(inc, osm_perm, valid & ~c18perm),
 "published_domain__not_cos2018_perm__target_cos2025_perm (reproduces reference_cos.json style)": prf(inc, c25perm, valid & ~c18perm)}

os.makedirs(out, exist_ok=True)
json.dump(out_stats, open(f"{out}/T38_osm_summary.json","w"), indent=1)
import csv
for name, rr in (("T38_patches_vs_osm.csv", rows), ("T38_osm_fields.csv", frows)):
    with open(f"{out}/{name}","w",newline="") as fh:
        w=csv.DictWriter(fh, fieldnames=list(rr[0].keys())); w.writeheader(); w.writerows(rr)
np.savez_compressed(f"{out}/T38_masks.npz", inc=inc, dec=dec, osm_perm=osm_perm, osm_farm=osm_farm, c18perm=c18perm, c25perm=c25perm)
print(json.dumps(out_stats, indent=1))
