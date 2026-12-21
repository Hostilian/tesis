"""T34 part 3: Quintela et al. 2018 classification map (model output, Zenodo 10.5281/zenodo.17077905, CC BY 4.0)
resampled (nearest) onto the Alqueva grid; area of increase/decrease patches by 2018 class.
Usage: python -I t34_quintela_map.py <map.tif> <case_dir> <T34_masks.npz> <out_dir>"""
import json, sys, numpy as np, rasterio
from rasterio.warp import reproject, Resampling
from rasterio.transform import Affine
tif, case, masks, out = sys.argv[1:5]
g = json.load(open(f"{case}/results.json"))["aoi"]["grid"]; T = Affine(*g["transform"]); W, H = g["width"], g["height"]
m = np.load(masks)
dst = np.full((H, W), 0, np.float32)
with rasterio.open(tif) as s:
    reproject(rasterio.band(s, 1), dst, dst_transform=T, dst_crs="EPSG:32629", dst_nodata=0, resampling=Resampling.nearest)
cls = np.where(np.isfinite(dst), np.rint(dst), 0).astype(int); cls[(cls < 1) | (cls > 8)] = 0
names = {0:"no_data",1:"vineyard",2:"almond",3:"traditional_olive",4:"high_density_olive",5:"super_high_density_olive",6:"other_permanent",7:"forest",8:"other_occupations"}
outd = {"source":"Quintela et al. map_classification_area.tif (model classification of 2018 from S1+S2; NOT field truth)",
        "resampling":"nearest, EPSG:3035 10 m -> EPSG:32629 10 m analysis grid", "box_pixels_by_class":{}, "increase":{}, "decrease":{}, "unflagged":{}}
nf = ~(m["inc"] | m["dec"])
for k, nm in names.items():
    c = cls == k
    outd["box_pixels_by_class"][nm] = int(c.sum())
    for key, mask in (("increase", m["inc"]), ("decrease", m["dec"]), ("unflagged", nf)):
        outd[key][nm] = dict(ha=round((c & mask).sum()*0.01, 2), share=round((c & mask).sum()/mask.sum(), 4))
perm18 = (cls >= 1) & (cls <= 6)
outd["cos2018_perm_vs_quintela2018_perm"] = dict(
    agree_share_of_box=round(float(((perm18 == m["c18perm"]) & (cls > 0)).sum()/(cls > 0).sum()), 4),
    quintela_perm_ha=round(perm18.sum()*0.01, 1), cos2018_perm_ha=round(m["c18perm"].sum()*0.01, 1))
outd["increase_share_quintela_perm_2018"] = round(float((perm18 & m["inc"]).sum()/m["inc"].sum()), 4)
outd["increase_share_quintela_perm_2018_not_cos2018_perm"] = round(float((perm18 & m["inc"] & ~m["c18perm"]).sum()/m["inc"].sum()), 4)
json.dump(outd, open(f"{out}/T34_quintela_map.json", "w"), indent=1)
print(json.dumps(outd, indent=1))
