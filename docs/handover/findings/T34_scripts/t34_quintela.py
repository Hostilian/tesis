"""T34 part 2: Quintela et al. 2018 labelled sample points (Zenodo 10.5281/zenodo.17077905, CC BY 4.0)
vs the Alqueva increase/decrease masks. Usage: python -I t34_quintela.py <points.csv> <case_dir> <T34_masks.npz> <out_dir>"""
import csv, json, sys, numpy as np
from collections import Counter, defaultdict
from pyproj import Transformer
from math import sqrt
pts, case, masks, out = sys.argv[1:5]
res = json.load(open(f"{case}/results.json")); g = res["aoi"]["grid"]
x0, y0 = g["transform"][2], g["transform"][5]; W, H = g["width"], g["height"]
m = np.load(masks); inc, dec, osm, c18, c25 = m["inc"], m["dec"], m["osm_perm"], m["c18perm"], m["c25perm"]
tr = Transformer.from_crs(4326, 32629, always_xy=True)
names = {1:"vineyard",2:"almond",3:"traditional_olive",4:"high_density_olive",5:"super_high_density_olive",6:"other_permanent",7:"forest",8:"other_occupations"}
r = csv.reader(open(pts)); h = next(r); ix = {k: h.index(k) for k in ("ID","longitude","latitude","LC_class")}
total = 0; inbox = []
for row in r:
    total += 1
    lon = float(row[ix["longitude"]].replace(",", ".")); lat = float(row[ix["latitude"]].replace(",", "."))
    x, y = tr.transform(lon, lat); c = int((x - x0) // 10); rr = int((y0 - y) // 10)
    if 0 <= c < W and 0 <= rr < H:
        inbox.append(dict(cls=int(float(row[ix["LC_class"]].replace(",", "."))), inc=bool(inc[rr, c]), dec=bool(dec[rr, c]),
                          osm=bool(osm[rr, c]), c18=bool(c18[rr, c]), c25=bool(c25[rr, c])))
def wil(k, n, z=1.96):
    if n == 0: return [None, None]
    p = k/n; d = 1+z*z/n; cc = (p+z*z/(2*n))/d; hh = z*sqrt(p*(1-p)/n+z*z/(4*n*n))/d; return [round(cc-hh,3), round(cc+hh,3)]
per = {}
for k, nm in names.items():
    s = [p for p in inbox if p["cls"] == k]; n = len(s)
    if not n: per[nm] = {"points": 0}; continue
    a = sum(p["inc"] for p in s); b = sum(p["dec"] for p in s)
    per[nm] = dict(points=n, flagged_increase=a, increase_rate=round(a/n,3), increase_rate_95ci=wil(a,n),
                   flagged_decrease=b, decrease_rate=round(b/n,3), in_osm_orchard_vineyard=round(sum(p["osm"] for p in s)/n,3),
                   in_cos2018_perm=round(sum(p["c18"] for p in s)/n,3), in_cos2025_perm=round(sum(p["c25"] for p in s)/n,3))
perm18 = [p for p in inbox if p["cls"] <= 6]; other18 = [p for p in inbox if p["cls"] == 8]
incp = [p for p in inbox if p["inc"]]; decp = [p for p in inbox if p["dec"]]
summary = dict(source="Quintela, Campagnolo & Figueira, Zenodo 10.5281/zenodo.17077905 (CC BY 4.0), dataset_plots_land_cover.csv; labels describe 2018 land cover",
  points_total=total, points_in_alqueva_grid=len(inbox), per_2018_class=per,
  agreement_cos2018_perm_vs_quintela_perm=dict(
      quintela_perm_points=len(perm18), perm_share_in_cos2018_perm=round(sum(p["c18"] for p in perm18)/max(len(perm18),1),3),
      quintela_other_points=len(other18), other_share_in_cos2018_perm=round(sum(p["c18"] for p in other18)/max(len(other18),1),3)),
  points_inside_increase_patches=dict(n=len(incp), by_2018_class={names[k]: v for k, v in Counter(p["cls"] for p in incp).most_common()}),
  points_inside_decrease_patches=dict(n=len(decp), by_2018_class={names[k]: v for k, v in Counter(p["cls"] for p in decp).most_common()}),
  other_2018_to_orchard_2025=dict(note="Quintela 'other occupations' in 2018 AND inside OSM orchard/vineyard now: best public proxy for a truly new orchard",
      n=sum(1 for p in other18 if p["osm"]), flagged_increase=sum(1 for p in other18 if p["osm"] and p["inc"])),
  other_2018_not_orchard_now=dict(n=sum(1 for p in other18 if not p["osm"]), flagged_increase=sum(1 for p in other18 if not p["osm"] and p["inc"])))
for k in ("other_2018_to_orchard_2025","other_2018_not_orchard_now"):
    d = summary[k]; d["rate"] = round(d["flagged_increase"]/max(d["n"],1),3); d["rate_95ci"] = wil(d["flagged_increase"], d["n"])
json.dump(summary, open(f"{out}/T34_quintela_points.json","w"), indent=1)
print(json.dumps(summary, indent=1))
