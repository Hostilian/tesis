"""T52 sensitivity: ET contrast (new orchard minus unchanged) vs new-orchard fraction threshold and water trim.
Reads the cell tables written by t52_et_check.py. Run with -I: python -I t52_sensitivity.py <out_dir>"""
import csv, sys
from pathlib import Path
import numpy as np
OUT = Path(sys.argv[1])
rows_out = [["case", "product", "f_new_min", "trim_reservoir_p95", "n_new_cells", "n_unchanged_cells",
             "contrast_mm_per_yr", "contrast_m3_per_ha"]]
for case in ["alqueva_olive", "alentejo_box2"]:
    R = list(csv.DictReader(open(OUT / f"T52_{case}_cells.csv")))
    f = np.array([float(r["f_new_dry2018"]) for r in R]); u = np.array([float(r["f_unchanged"]) for r in R])
    for prod in ["MOD", "MYD"]:
        e18 = np.array([float(r[prod + "_ET2018"]) for r in R]); e25 = np.array([float(r[prod + "_ET2025"]) for r in R])
        d = e25 - e18; ok = np.isfinite(d)
        for ft in [0.5, 0.6, 0.8]:
            for trim in [True, False]:
                gn = (f >= ft) & ok; gu = (u >= 0.9) & (f == 0) & ok
                if trim:
                    gu = gu & (e18 <= np.nanpercentile(e18[gu], 95))
                c = float(d[gn].mean() - d[gu].mean())
                rows_out.append([case, prod, ft, trim, int(gn.sum()), int(gu.sum()), round(c, 1), round(c * 10)])
with open(OUT / "T52_sensitivity.csv", "w", newline="") as fh:
    csv.writer(fh).writerows(rows_out)
print("\n".join(",".join(map(str, r)) for r in rows_out))
