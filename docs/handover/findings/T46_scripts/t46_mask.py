"""T46 addendum: per-block area tables for any boolean flag mask on the published grids.
Usage: python -I t46_mask.py <t46_datadir> <masks.npz> <alqueva_key> <box2_key> <suffix>
e.g.   python -I t46_mask.py T46_data T45_data/T45_masks.npz alq_M1_lgbm_F1 box2_M1_lgbm_F1 _M1
Checks the grid by requiring the npz to hold a mask equal to the published increase mask
(alq_B030 / box2_B015 for T45). Writes T46_<case><suffix>_blocks.csv and T46<suffix>_area_split.json."""
import sys, csv, json
from pathlib import Path
import numpy as np
D, NPZ, KA, KB, SUF = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5]
CHECK = {"alqueva_olive": "alq_B030", "alentejo_box2": "box2_B015"}
TYPES = ["olive_hedgerow", "olive_canopy_hd", "olive_canopy_ld", "orchard_hedgerow", "orchard_canopy_hd",
         "orchard_canopy_ld", "vineyard", "not_permanent"]
CCHG = ["new_perm", "stable_perm", "perm_lost", "other", "no_cos"]
M = np.load(NPZ); summ = {}
for case, key in (("alqueva_olive", KA), ("alentejo_box2", KB)):
    z = np.load(D / f"T46_{case}_pixels.npz")
    if CHECK[case] in M:
        assert (M[CHECK[case]] == z["inc"]).all(), case
    f = M[key].astype(bool)
    H, W = f.shape; nbx = int(np.ceil(W / 100))
    blk = (np.arange(H)[:, None] // 100) * nbx + (np.arange(W)[None, :] // 100)
    k = np.stack([blk.ravel(), f.ravel().astype(int), z["cchg"].ravel(), z["type25"].ravel(),
                  z["green18"].ravel().astype(int), np.zeros(H * W, int)], 1)
    u, n = np.unique(k, axis=0, return_counts=True)
    with open(D / f"T46_{case}{SUF}_blocks.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["block", "inc", "cos_change", "type25", "green_aug2018", "young_first_cross_2022plus", "pixels"])
        for r, c in zip(u, n):
            w.writerow([r[0], r[1], CCHG[r[2]], TYPES[r[3]], r[4], r[5], c])
    ha = lambda x: round(float(x.sum()) / 100, 2)
    cc, g = z["cchg"], z["green18"]
    summ[case] = dict(mask_key=key, flagged_ha=ha(f), on_cos_new_perm_ha=ha(f & (cc == 0)),
                      on_cos_new_perm_dry2018_ha=ha(f & (cc == 0) & ~g), on_cos_new_perm_green2018_ha=ha(f & (cc == 0) & g),
                      on_stable_perm_ha=ha(f & (cc == 1)), other_ha=ha(f & (cc >= 2)),
                      new_perm_by_type={t: ha(f & (cc == 0) & (z["type25"] == i)) for i, t in enumerate(TYPES)})
json.dump(summ, open(D / f"T46{SUF}_area_split.json", "w"), indent=1)
print(json.dumps(summ, indent=1))
