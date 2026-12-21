"""T47 step 5: canopy maturity by establishment cohort (observation-derived proxy for committed water demand).

Usage: python -I t47_cohorts.py <T47_scores.json> <outdir>
Writes T47_cohorts.csv and T47_cohort_trajectories.png.
Mature reference = median NDVI gain of the 2019 cohort averaged over 2023-2025 (sensitivity: its max, and
its 2025 value). Canopy fraction of a cohort = its 2025 median gain / reference (capped at 1).
"""
import csv, json, sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = json.loads(Path(sys.argv[1]).read_text()); OUT = Path(sys.argv[2])
coh = [c for c in R["establishment_cohorts_P2_W_D"] if c["ha_flagged_D"] > 0]
g19 = coh[0]["median_g_by_year"]
refs = {"mean_2019cohort_2023_2025": sum(g19[str(y)] for y in (2023, 2024, 2025)) / 3,
        "max_2019cohort": max(g19.values()), "2019cohort_2025": g19["2025"]}
rows, summ = [], {}
for name, ref in refs.items():
    tot = eq = 0.0
    for c in coh:
        f = min(c["median_g2025"] / ref, 1.0)
        tot += c["ha_flagged_D"]; eq += c["ha_flagged_D"] * f
        if name == "mean_2019cohort_2023_2025":
            rows.append(dict(cohort=c["year"], ha=c["ha_flagged_D"], ha_also_cos2025_perm=c["ha_flagged_and_cos25perm"],
                             median_gain_2025=c["median_g2025"], canopy_fraction_2025=round(f, 3)))
    summ[name] = dict(ref=round(ref, 4), flagged_ha=round(tot, 1), mature_equivalent_ha=round(eq, 1),
                      share_not_yet_reached=round(1 - eq / tot, 3), demand_multiplier_at_maturity=round(tot / eq, 3))
with open(OUT / "T47_cohorts.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
(OUT / "T47_cohorts_summary.json").write_text(json.dumps(summ, indent=1))
print(json.dumps(summ, indent=1))

blues = ["#84b9f3", "#519ced", "#257de0", "#2370cd", "#1757ac", "#0e3d7e"][::-1]  # older cohort = darker
fig, ax = plt.subplots(figsize=(7.5, 4.5), dpi=150)
for c, col in zip(coh, blues):
    ys = [0.0] + [c["median_g_by_year"][str(y)] for y in range(2019, 2026)]
    ax.plot(range(2018, 2026), ys, color=col, lw=2, marker="o", ms=4)
    ax.annotate(f"{c['year']} cohort, {c['ha_flagged_D']:,.0f} ha", (2025, ys[-1]), xytext=(6, 0),
                textcoords="offset points", va="center", fontsize=8, color="#191919")
ax.axhline(0.08, color="#666666", lw=1, ls="--")
ax.text(2018.05, 0.09, "P2 threshold 0.08", fontsize=8, color="#666666")
ax.set_xlim(2018, 2027.6); ax.set_xticks(range(2018, 2026))
ax.set_ylabel("Median NDVI gain since Aug 2018", color="#191919")
ax.set_title("New-orchard canopy by year first detected (pilot window, 2,277 km2 of farmland)", fontsize=10, loc="left")
for s in ("top", "right"): ax.spines[s].set_visible(False)
ax.grid(axis="y", color="#e6e6e6", lw=0.8); ax.set_axisbelow(True)
fig.tight_layout(); fig.savefig(OUT / "T47_cohort_trajectories.png")
