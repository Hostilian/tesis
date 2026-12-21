"""Figure for T25. Usage: python -I plot_t25.py <outdir>"""
import csv, json, sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT = Path(sys.argv[1])
run = json.load(open(OUT / "T25_run.json"))
rows = list(csv.DictReader(open(OUT / "T25_patch_trajectories.csv")))
Y = list(range(2019, 2026))
B, O, A, G, TXT, TX2 = "#257de0", "#f47230", "#00b894", "#9c9c9c", "#191919", "#666666"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": G, "axes.labelcolor": TXT, "xtick.color": TX2,
                     "ytick.color": TX2, "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(1, 3, figsize=(15, 4.6))
# (a) scene shift
sh = run["scene_shift"]["main"]
for key, c, lab in (("box_median_delta_vs_2018", B, "whole box"), ("open_land_median_delta_vs_2018", O, "COS 2025 open land")):
    v = [sh[key][str(y)] for y in Y]
    ax[0].plot(Y, v, color=c, lw=2, marker="o", ms=5)
    ax[0].annotate(lab, (Y[-1], v[-1]), xytext=(6, 0), textcoords="offset points", color=TXT, va="center")
pv = run["scene_shift"]["published_ends"]["box_median_delta_vs_2018"]["2025"]
ax[0].plot([2025], [pv], marker="D", ms=6, color=TXT, ls="none")
ax[0].annotate("published 21 Aug 2025 end\n(T21: -0.0540)", (2025, pv), xytext=(-110, -4), textcoords="offset points", color=TX2, fontsize=8)
ax[0].axhline(0, color=G, lw=0.8)
ax[0].set_xlim(2018.6, 2026.6)
ax[0].set_title("(a) Scene-wide BSI shift: median pixel delta vs 18 Aug 2018", loc="left", color=TXT, fontsize=9.5)
ax[0].set_ylabel("median BSI delta")
# (b) mine patch increase-19 raw vs centred
r = next(r for r in rows if r["patch_id"] == "increase-19")
raw = [float(r[f"raw_delta_{y}"]) for y in Y]; cen = [float(r[f"centred_delta_{y}"]) for y in Y]
ax[1].plot(Y, raw, color=B, lw=2, marker="o", ms=5); ax[1].plot(Y, cen, color=O, lw=2, marker="o", ms=5)
ax[1].annotate("raw", (2025, raw[-1]), xytext=(6, -2), textcoords="offset points", color=TXT, va="center")
ax[1].annotate("median-centred", (2025, cen[-1]), xytext=(6, 2), textcoords="offset points", color=TXT, va="center")
ax[1].axhline(0.05, color=TX2, lw=1, ls="--"); ax[1].annotate("t = 0.05", (2019, 0.052), color=TX2, fontsize=8)
ax[1].axhline(0, color=G, lw=0.8)
ax[1].set_xlim(2018.6, 2026.8)
ax[1].set_title("(b) Largest patch, increase-19 (178 ha, COS 1.6.1.1 mine)", loc="left", color=TXT, fontsize=9.5)
ax[1].set_ylabel("patch median BSI delta vs 2018")
# (c) area by first-crossing year
cats = [str(y) for y in Y] + ["never"]
x = np.arange(len(cats)); w = 0.2
series = [("increase", "raw", B, "increase, raw"), ("increase", "centred", "#84b9f3", "increase, centred"),
          ("decrease", "raw", O, "decrease, raw"), ("decrease", "centred", "#f8b08b", "decrease, centred")]
for k, (cc, mode, c, lab) in enumerate(series):
    v = [sum(float(q["area_ha"]) for q in rows if q["change_class"] == cc and (q[f"first_cross_{mode}"] or "never") == cat) for cat in cats]
    ax[2].bar(x + (k - 1.5) * w, v, w * 0.9, color=c, label=lab)
ax[2].set_xticks(x, cats)
ax[2].set_ylabel("patch area (ha)")
ax[2].legend(frameon=False, fontsize=8)
ax[2].set_title("(c) Patch area by first year past t", loc="left", color=TXT, fontsize=9.5)
for a in ax[:2]: a.set_xticks(Y)
for a in ax: a.grid(axis="y", color="#e6e6e6", lw=0.6); a.set_axisbelow(True)
fig.text(0.01, 0.005, "Neves-Corvo box, Sentinel-2 L2A tile 29SNB, orbit R037, one August scene per year (T25 rule). Observation-derived results.",
         color=TX2, fontsize=8)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(OUT / "T25_bsi_series.png", dpi=150)
