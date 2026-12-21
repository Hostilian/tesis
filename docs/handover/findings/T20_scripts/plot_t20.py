"""Figure for T20. Usage: python -I plot_t20.py <outdir>"""
import csv
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import BoundaryNorm, ListedColormap  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

OUT = Path(sys.argv[1])
rows = list(csv.DictReader(open(OUT / "T20_patch_trajectories.csv")))
YEARS = list(range(2018, 2026))
GROUPS = [("new permanent crop 2025", "#257de0", "New permanent crop by 2025"),
          ("already permanent crop 2018", "#f47230", "Permanent crop 2018 and 2025"),
          ("not permanent crop 2025", "#00b894", "Not permanent crop 2025")]
INK, INK2 = "#191919", "#666666"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False})

fig = plt.figure(figsize=(13, 4.6), constrained_layout=True)
gs = fig.add_gridspec(1, 3, width_ratios=[1.05, 1.0, 1.0])

# (a) area-weighted median NDVI per COS group
ax = fig.add_subplot(gs[0])
for key, col, lab in GROUPS:
    g = [r for r in rows if r["cos_group"] == key]
    w = np.array([float(r["area_ha"]) for r in g])
    med, lo, hi = [], [], []
    for y in YEARS:
        v = np.array([float(r[f"ndvi_{y}"]) if r[f"ndvi_{y}"] else np.nan for r in g])
        ok = np.isfinite(v)
        o = np.argsort(v[ok]); vv, ww = v[ok][o], w[ok][o]
        c = np.cumsum(ww) / ww.sum()
        med.append(vv[np.searchsorted(c, 0.5)]); lo.append(vv[np.searchsorted(c, 0.25)])
        hi.append(vv[np.searchsorted(c, 0.75)])
    ax.fill_between(YEARS, lo, hi, color=col, alpha=0.15, lw=0)
    ax.plot(YEARS, med, color=col, lw=2, marker="o", ms=4,
            label=f"{lab} (n={len(g)}, {w.sum():,.0f} ha)")
ax.set_xticks(YEARS)
ax.set_ylabel("Patch median NDVI (area-weighted median, IQR band)")
ax.set_title("a  NDVI of 2018-2025 increase patches, one August scene per year", loc="left", color=INK, fontsize=9.5)
ax.grid(axis="y", color="#e6e6e6", lw=0.6)
ax.legend(frameon=False, fontsize=7.5, loc="lower right", title="COS group (both panels a, b)", title_fontsize=7.5)

# (b) area by first-crossing year, stacked by COS group
ax = fig.add_subplot(gs[1])
cats = [str(y) for y in YEARS[1:]] + [""]
xl = [str(y) for y in YEARS[1:]] + ["never"]
bottom = np.zeros(len(cats))
for key, col, lab in GROUPS:
    a = np.array([sum(float(r["area_ha"]) for r in rows if r["cos_group"] == key and r["first_cross_year"] == c)
                  for c in cats])
    ax.bar(xl, a, bottom=bottom, color=col, width=0.7, edgecolor="white", linewidth=2, label=lab)
    bottom += a
for i, t in enumerate(bottom):
    n = sum(1 for r in rows if r["first_cross_year"] == cats[i])
    ax.text(i, t + 12, f"{t:,.0f} ha\n{n} p.", ha="center", va="bottom", fontsize=7, color=INK2)
ax.set_ylabel("Patch area (ha)")
ax.set_ylim(0, bottom.max() * 1.18)
ax.set_title("b  Year the patch median first rose > 0.30 above 2018", loc="left", color=INK, fontsize=9.5)
ax.grid(axis="y", color="#e6e6e6", lw=0.6)

# (c) per-pixel first-crossing year map
ax = fig.add_subplot(gs[2])
pf = np.load(OUT / "T20_pixel_first_year.npy")
ramp = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
img = np.ma.masked_where(pf == 0, pf)
lab = np.load(OUT / "T20_patch_mask.npy")
ax.imshow(np.where(lab > 0, 1, np.nan), cmap=ListedColormap(["#d9d9d9"]), interpolation="nearest")
im = ax.imshow(img, cmap=ListedColormap(ramp), norm=BoundaryNorm(np.arange(2018.5, 2026.5), 7),
               interpolation="nearest")
cb = fig.colorbar(im, ax=ax, ticks=YEARS[1:], shrink=0.8, pad=0.01)
cb.set_label("First year pixel NDVI > 2018 + 0.30")
ax.legend(handles=[Patch(color="#d9d9d9", label="in patch, never crossed")], frameon=False, fontsize=7.5,
          loc="lower left")
ax.set_xticks([]); ax.set_yticks([])
for s in ax.spines.values():
    s.set_visible(False)
ax.set_title("c  Per-pixel first-crossing year (10 m, Alqueva box)", loc="left", color=INK, fontsize=9.5)
fig.text(0.0, -0.02, "Observation-derived result. Sentinel-2 L2A, tile 29SNC, orbit R037; scenes picked by the rule in "
         "T20_selection_rule.md. COS classes: DGT COS2018v4 / COS2025v1 (dominant class by area).",
         fontsize=7, color=INK2)
fig.savefig(OUT / "T20_ndvi_series.png", dpi=160, bbox_inches="tight")
