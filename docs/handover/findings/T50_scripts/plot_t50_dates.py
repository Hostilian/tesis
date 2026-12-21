"""Figure: mapped area and COS F1 across the 84 Alqueva summer scene pairs, frozen model M1 vs the calibrated threshold.

Usage: python -I plot_t50_dates.py <out.png>
Reads T50_data/T50_dates.csv (M1, variant A) and T41_data/T41_pairs.csv (threshold rule, main set, own control pair).
"""
import csv
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HO = Path(__file__).resolve().parent.parent
BLUE, ORANGE, INK, INK2 = "#257de0", "#f47230", "#191919", "#666666"
m1 = [r for r in csv.DictReader(open(HO / "T50_data/T50_dates.csv")) if r["box"] == "alqueva_olive" and r["variant"] == "A"]
th = [r for r in csv.DictReader(open(HO / "T41_data/T41_pairs.csv")) if r["main_set"] == "True"]
d25 = sorted({r["d2025"] for r in m1})
xpos = {d: i for i, d in enumerate(d25)}
pub_m1 = next(r for r in m1 if r["published_pair"] == "True")
pub_th = next(r for r in th if r["before"] == "2018-08-18" and r["after"] == "2025-08-21")
s = {"m1": [], "th": []}
for r in m1:
    s["m1"].append((xpos[r["d2025"]], 100 * float(r["flag_ha_D"]) / float(pub_m1["flag_ha_D"]), float(r["cos_F1"])))
for r in th:
    d = r["after"].replace("-", "")
    s["th"].append((xpos[d], 100 * float(r["inc_ha"]) / float(pub_th["inc_ha"]), float(r["f1"])))
plt.rcParams.update({"font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2})
fig, ax = plt.subplots(1, 2, figsize=(9, 3.6), dpi=200)
for k, col, lab, off in (("th", ORANGE, "Calibrated threshold (own control pair)", 0.12), ("m1", BLUE, "Frozen model M1", -0.12)):
    xs = [p[0] + off for p in s[k]]
    ax[0].scatter(xs, [p[1] for p in s[k]], s=16, color=col, edgecolor="white", linewidth=0.6, label=lab, zorder=3)
    ax[1].scatter(xs, [p[2] for p in s[k]], s=16, color=col, edgecolor="white", linewidth=0.6, zorder=3)
labels = [f"{d[6:]}.{d[4:6]}" for d in d25]
for a, yl in ((ax[0], "Mapped area, % of published pair"), (ax[1], "Pixel F1 against COS new permanent crop")):
    a.set_xticks(range(len(d25)))
    a.set_xticklabels(labels, rotation=60)
    a.set_xlabel("2025 scene date (day.month); dots = six 2018 dates")
    a.set_ylabel(yl)
    a.grid(axis="y", color="#e6e6e6", linewidth=0.6)
    a.set_axisbelow(True)
    for sp in ("top", "right"):
        a.spines[sp].set_visible(False)
    a.axvline(xpos["20250821"], color=INK2, linewidth=0.8, linestyle=":")
ax[0].axhline(100, color=INK2, linewidth=0.6)
ax[0].set_ylim(0, 150)
ax[1].set_ylim(0, 1)
ax[0].text(xpos["20250821"] + 0.15, 4, "published\npair", color=INK2, fontsize=7)
ax[0].text(-0.3, 140, "A", fontsize=11, weight="bold", color=INK)
ax[1].text(-0.3, 0.93, "B", fontsize=11, weight="bold", color=INK)
fig.legend(loc="upper center", ncol=2, frameon=False, bbox_to_anchor=(0.5, 1.02))
fig.text(0.01, -0.02, "Alqueva box, 84 scene pairs (T41 main set). M1 area = new permanent crop in D; threshold area = NDVI increase over the box. "
         "Each is shown relative to its own published-pair value. Threshold data: T41; model: T50.", fontsize=6.5, color=INK2)
fig.tight_layout(rect=(0, 0.02, 1, 0.94))
fig.savefig(sys.argv[1], bbox_inches="tight")
