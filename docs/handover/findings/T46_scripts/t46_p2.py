"""T46 addendum: per-block area tables for the frozen persistence rule P2 (T39: g2024 > 0.08 and
g2025 > 0.08 vs the 13 Aug 2018 annual scene, joint-valid, not SCL water, patches >= 1 ha), read from
T39_data/T39_<case>_masks.npz (key P2_0p08). COS class, type and Aug-2018 greenness come from
T46_<case>_pixels.npz (same published grid; checked via T39 C1_own == T46 published increase mask).
Writes T46_<case>_P2_blocks.csv in the T46 block format (young column = 0: no establishment year for P2 here).
Usage: python -I t46_p2.py <t46_datadir> <handover_dir>"""
import sys, csv, json
from pathlib import Path
import numpy as np
D, HO = Path(sys.argv[1]), Path(sys.argv[2])
TYPES = ["olive_hedgerow", "olive_canopy_hd", "olive_canopy_ld", "orchard_hedgerow", "orchard_canopy_hd",
         "orchard_canopy_ld", "vineyard", "not_permanent"]
CCHG = ["new_perm", "stable_perm", "perm_lost", "other", "no_cos"]
summ = {}
for case in ["alqueva_olive", "alentejo_box2"]:
    z = np.load(D / f"T46_{case}_pixels.npz")
    m = np.load(HO / f"T39_data/T39_{case}_masks.npz")
    assert (m["C1_own"] == z["inc"]).all(), case          # same grid and same published flags
    p2 = m["P2_0p08"]
    H, W = p2.shape; nbx = int(np.ceil(W / 100))
    blk = (np.arange(H)[:, None] // 100) * nbx + (np.arange(W)[None, :] // 100)
    key = np.stack([blk.ravel(), p2.ravel().astype(int), z["cchg"].ravel(), z["type25"].ravel(),
                    z["green18"].ravel().astype(int), np.zeros(H * W, int)], 1)
    u, n = np.unique(key, axis=0, return_counts=True)
    with open(D / f"T46_{case}_P2_blocks.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["block", "inc", "cos_change", "type25", "green_aug2018", "young_first_cross_2022plus", "pixels"])
        for r, c in zip(u, n):
            w.writerow([r[0], r[1], CCHG[r[2]], TYPES[r[3]], r[4], r[5], c])
    ha = lambda x: round(float(x.sum()) / 100, 2)
    cc = z["cchg"]
    summ[case] = dict(p2_ha=ha(p2), p2_on_cos_new_perm_ha=ha(p2 & (cc == 0)), p2_on_stable_perm_ha=ha(p2 & (cc == 1)),
                      p2_other_ha=ha(p2 & (cc >= 2)), p2_new_perm_green_aug2018_ha=ha(p2 & (cc == 0) & z["green18"]),
                      published_new_perm_ha=ha(z["inc"] & (cc == 0)),
                      p2_new_perm_by_type={t: ha(p2 & (cc == 0) & (z["type25"] == i)) for i, t in enumerate(TYPES)})
json.dump(summ, open(D / "T46_P2_area_split.json", "w"), indent=1)
print(json.dumps(summ, indent=1))
