"""T46 addendum: irrigation demand of the P2 new-orchard flags on the T47 pilot window W (2,977 km2).

Inputs:
  T47_data/T47_masks.npz          P2, D (new-land domain), c25perm, c18perm, est (establishment year)
  <cos>/cos2025v1_perm_water_W.geojson  from T47_scripts/t47_cos_fetch.py (cos2025v1 only), for level-4 type
  2018-08-13 Sentinel-2 B04/B08 (the P2 baseline scene, PB 02.08, no BOA offset) for Aug-2018 greenness
  T46_data/T46_rates.csv and T46_et0_annual.csv (Alqueva rates; same MERRA-2 cell covers most of W)
Uncertainty: 2 km block bootstrap (T47's CI block size), 2,000 replicates, seed 1, plus weather year and
drip efficiency for FAO, as in t46_water.py.
Usage: python -I t46_t47window.py <handover_dir> <cos_dir> <t46_datadir> [M1]
  With M1: flags = T47_data/T47_ml_masks.npz M1 (frozen T45 LightGBM on W), est = est_M1; output suffix _M1.
"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
import rasterio
from rasterio.windows import from_bounds
from rasterio.features import rasterize
from rasterio.transform import Affine
from shapely.geometry import shape
from shapely.ops import transform as stransform
from pyproj import Transformer

HO, COS, D = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
MAP = sys.argv[4] if len(sys.argv) > 4 else "P2"
X0, X1, Y0, Y1 = 560000.0, 609780.0, 4190220.0, 4250000.0
TR = Affine(10, 0, X0, 0, -10, Y1)
m = np.load(HO / "T47_data/T47_masks.npz")
H, W = m["P2"].shape
fetch = json.load(open(HO / "T47_data/T47_fetch.json"))["layers"]["2018"]

# Aug-2018 NDVI on W (same scene as P2 baseline)
def read(href):
    with rasterio.open(href) as src:
        win = from_bounds(X0, Y0, X1, Y1, src.transform)
        a = src.read(1, window=win).astype("float32")
    assert a.shape == (H, W), a.shape
    return a
red, nir = read(fetch["hrefs"]["red"]), read(fetch["hrefs"]["nir"])
with np.errstate(invalid="ignore", divide="ignore"):
    ndvi18 = np.where((red > 0) & (nir > 0), (nir - red) / (nir + red), np.nan)
green18 = np.nan_to_num(ndvi18, nan=0) >= 0.50

# COS 2025 level-4 permanent-crop type raster
TYPE_OF = {"2.2.3.3": 1, "2.2.3.2": 2, "2.2.3.1": 3, "2.2.2.3": 4, "2.2.2.2": 5, "2.2.2.1": 6, "2.2.1.1": 7}
TYPES = ["none", "olive_hedgerow", "olive_canopy_hd", "olive_canopy_ld", "orchard_hedgerow", "orchard_canopy_hd", "orchard_canopy_ld", "vineyard"]
tf = Transformer.from_crs(4326, 32629, always_xy=True).transform
fc = json.loads((COS / "cos2025v1_perm_water_W.geojson").read_text())
shapes = [(stransform(tf, shape(f["geometry"])), TYPE_OF[f["properties"]["cos25v1_n4_c"]])
          for f in fc["features"] if f["properties"]["cos25v1_n4_c"] in TYPE_OF]
type25 = rasterize(shapes, out_shape=(H, W), transform=TR, fill=0, dtype="uint8")
assert ((type25 > 0) == m["c25perm"]).mean() > 0.999, ((type25 > 0) != m["c25perm"]).sum()

rates = pd.read_csv(D / "T46_rates.csv").query("case=='alqueva_olive'").set_index("type")
EAD = np.array([0] + [rates.loc[t, "edia_adult"] for t in TYPES[1:7]] + [0], float)
EYG = np.array([0] + [rates.loc[t, "edia_young"] for t in TYPES[1:7]] + [0], float)
et = pd.read_csv(D / "T46_et0_annual.csv").query("case=='alqueva_olive'")
YEARS = sorted(et.year.unique())
fao_net = {c: et[et.crop == c].set_index("year").net_irrigation_mm * 10 for c in ("olive", "almond")}
FAO = np.array([[0] + [fao_net["olive"][y]] * 3 + [fao_net["almond"][y]] * 3 + [0] for y in YEARS])  # net m3/ha
YR = np.divide(EYG, EAD, out=np.zeros_like(EAD), where=EAD > 0)

P2, Dm, c18 = m["P2"], m["D"], m["c18perm"]
est = m["est"]
if MAP == "M1":
    ml = np.load(HO / "T47_data/T47_ml_masks.npz")
    P2, est = ml["M1"].astype(bool), ml["est_M1"]   # variable name kept: P2 = the flag map in use
newo = P2 & Dm & m["c25perm"]
comps = {"new_dry": newo & ~green18, "new_green": newo & green18, "stable": P2 & c18, "cos_new_all": Dm & m["c25perm"]}
for y in range(2019, 2026):
    comps[f"new_est{y}"] = newo & (est == y)
comps["new_est_none"] = newo & ~((est >= 2019) & (est <= 2025))
for y in range(2019, 2026):   # dry / green split of the dated cohorts (for the 2026-12-21 gap check)
    comps[f"dry_est{y}"] = newo & ~green18 & (est == y)
    comps[f"green_est{y}"] = newo & green18 & (est == y)
comps["dry_est_none"] = newo & ~green18 & ~((est >= 2019) & (est <= 2025))
comps["green_est_none"] = newo & green18 & ~((est >= 2019) & (est <= 2025))

nbx = int(np.ceil(W / 200)); nb = int(np.ceil(H / 200)) * nbx
blk = (np.arange(H)[:, None] // 200) * nbx + (np.arange(W)[None, :] // 200)
A = {}
for k, mk in comps.items():
    a = np.zeros((nb, len(TYPES)))
    idx = blk[mk] * len(TYPES) + type25[mk]
    a.ravel()[:] = np.bincount(idx, minlength=nb * len(TYPES)) / 100.0
    A[k] = a

def q(areas, fao_t, eff):
    r = {}
    nd, ng, st = areas["new_dry"], areas["new_green"], areas["stable"]
    new = nd + ng
    r["area_new_ha"] = new[1:7].sum(); r["area_new_dry_ha"] = nd[1:7].sum(); r["area_new_green_ha"] = ng[1:7].sum()
    r["area_stable_ha"] = st.sum()
    r["new_edia"] = new @ EAD; r["new_fao"] = new @ (fao_t / eff)
    r["new_dry_edia"] = nd @ EAD; r["new_dry_fao"] = nd @ (fao_t / eff)
    r["new_green_gross_edia"] = ng @ EAD
    r["new_green_net_edia_sunflower"] = ng @ EAD - ng[1:7].sum() * 4900
    r["new_green_net_edia_maize"] = ng @ EAD - ng[1:7].sum() * 8200
    r["cos_new_all_ha"] = areas["cos_new_all"][1:7].sum(); r["cos_new_all_edia"] = areas["cos_new_all"] @ EAD
    r["maturation_edia"] = (st * (1 - YR)) @ EAD
    cum = 0
    for y in range(2019, 2026):
        cum = cum + areas[f"new_est{y}"]
        r[f"cum_est{y}_ha"] = cum[1:7].sum(); r[f"cum_est{y}_edia"] = cum @ EAD; r[f"cum_est{y}_fao"] = cum @ (fao_t / eff)
    r["est_none_ha"] = areas["new_est_none"][1:7].sum(); r["est_none_edia"] = areas["new_est_none"] @ EAD
    for tag in ("dry", "green"):
        dated = sum(areas[f"{tag}_est{y}"] for y in range(2019, 2026))
        und = areas[f"{tag}_est_none"]
        r[f"{tag}_dated_ha"] = dated[1:7].sum(); r[f"{tag}_dated_edia"] = dated @ EAD
        r[f"{tag}_undated_ha"] = und[1:7].sum(); r[f"{tag}_undated_edia"] = und @ EAD
    return r

pt = q({k: v.sum(0) for k, v in A.items()}, FAO.mean(0), 0.90)
rng = np.random.default_rng(1)
draws = []
for _ in range(2000):
    i = rng.integers(0, nb, nb); yi = rng.integers(0, len(YEARS)); eff = rng.uniform(0.85, 0.95)
    draws.append(q({k: v[i].sum(0) for k, v in A.items()}, FAO[yi], eff))
dd = pd.DataFrame(draws)
out = {"map": MAP, "window": [X0, Y0, X1, Y1], "blocks_2km": nb, "n_rep": 2000, "seed": 1,
       "green18_share_of_W_valid": round(float(green18.mean()), 4),
       "type_raster_vs_T47_c25perm_agreement": round(float(((type25 > 0) == m["c25perm"]).mean()), 6),
       "new_by_type_ha": {TYPES[t]: round(float(A["new_dry"].sum(0)[t] + A["new_green"].sum(0)[t]), 1) for t in range(len(TYPES))},
       "results": {}}
for k, v in pt.items():
    s = 1 if k.endswith("_ha") else 1e-6
    out["results"][k] = {"point": round(v * s, 2), "p2_5": round(dd[k].quantile(.025) * s, 2), "p97_5": round(dd[k].quantile(.975) * s, 2)}
json.dump(out, open(D / ("T46_T47window_water.json" if MAP == "P2" else f"T46_T47window_water_{MAP}.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
