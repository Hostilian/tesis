"""T46 add-on: Alqueva detected new-orchard demand by first year NDVI crossed +0.30 (T20 annual
Aug series, a proxy for planting/establishment year). EDIA adult allocation and FAO-56 mean gross rate,
1 km block bootstrap (2,000 reps, seed 1). Usage: python -I t46_by_year.py <datadir> <handover_dir>"""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd
D, HO = Path(sys.argv[1]), Path(sys.argv[2])
z = np.load(D / "T46_alqueva_olive_pixels.npz")
fy = np.load(HO / "T20_data/T20_pixel_first_year_published_ends.npy")
rates = pd.read_csv(D / "T46_rates.csv").query("case=='alqueva_olive'").set_index("type")
TYPES = ["olive_hedgerow", "olive_canopy_hd", "olive_canopy_ld", "orchard_hedgerow", "orchard_canopy_hd", "orchard_canopy_ld", "vineyard", "not_permanent"]
sel = z["inc"] & (z["cchg"] == 0)
H, W = sel.shape; nbx = int(np.ceil(W / 100))
blk = (np.arange(H)[:, None] // 100) * nbx + (np.arange(W)[None, :] // 100)
nb = int(blk.max()) + 1
years = [0] + list(range(2019, 2026))
ed = np.zeros((len(years), nb)); fa = np.zeros_like(ed); ar = np.zeros_like(ed)
for ti, t in enumerate(TYPES[:6]):
    m = sel & (z["type25"] == ti)
    for yi, y in enumerate(years):
        c = np.bincount(blk[m & (fy == y)], minlength=nb) / 100.0
        ar[yi] += c; ed[yi] += c * rates.loc[t, "edia_adult"]; fa[yi] += c * rates.loc[t, "fao_gross_mean"]
rng = np.random.default_rng(1)
idx = rng.integers(0, nb, (2000, nb))
rows = []
for yi, y in enumerate(years):
    q = lambda a: np.percentile(a[yi][idx].sum(1), [2.5, 97.5])
    rows.append(dict(first_cross_year=y if y else "never/unknown", area_ha=round(ar[yi].sum(), 2),
                     area_p2_5=round(q(ar)[0], 1), area_p97_5=round(q(ar)[1], 1),
                     edia_hm3=round(ed[yi].sum() / 1e6, 3), edia_p2_5=round(q(ed)[0] / 1e6, 3), edia_p97_5=round(q(ed)[1] / 1e6, 3),
                     fao_hm3=round(fa[yi].sum() / 1e6, 3), fao_p2_5=round(q(fa)[0] / 1e6, 3), fao_p97_5=round(q(fa)[1] / 1e6, 3)))
df = pd.DataFrame(rows); df.to_csv(D / "T46_alqueva_by_first_year.csv", index=False)
# cumulative adult demand by year (orchards established up to year Y)
cum = []
for k in range(1, len(years)):
    sl = slice(1, k + 1)
    e = ed[sl].sum(0); f = fa[sl].sum(0)
    cum.append(dict(up_to_year=years[k], area_ha=round(ar[sl].sum(), 1), edia_hm3=round(e.sum() / 1e6, 2),
                    edia_p2_5=round(np.percentile(e[idx].sum(1), 2.5) / 1e6, 2), edia_p97_5=round(np.percentile(e[idx].sum(1), 97.5) / 1e6, 2),
                    fao_hm3=round(f.sum() / 1e6, 2), fao_p2_5=round(np.percentile(f[idx].sum(1), 2.5) / 1e6, 2), fao_p97_5=round(np.percentile(f[idx].sum(1), 97.5) / 1e6, 2)))
pd.DataFrame(cum).to_csv(D / "T46_alqueva_cumulative_by_year.csv", index=False)
print(df.to_string()); print(pd.DataFrame(cum).to_string())
