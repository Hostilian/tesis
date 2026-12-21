"""T41 summary: spread over pairs and rank of the published pair. python summarise.py T41_pairs.csv OUT_DIR"""
import json, sys
import pandas as pd, numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
d = pd.read_csv(sys.argv[1]); out = sys.argv[2]
PUB = (d.before == "2018-08-18") & (d.after == "2025-08-21")
COLS = ["control_p99", "threshold", "inc_ha", "dec_ha", "f1", "fixedctrl_inc_ha", "fixedctrl_dec_ha", "fixedctrl_f1"]
def spread(s):
    res = {}
    for c in COLS:
        v = s[c]; p = float(d.loc[PUB, c].iloc[0])
        res[c] = dict(n=int(len(v)), min=float(v.min()), q25=float(v.quantile(.25)), median=float(v.median()),
                      q75=float(v.quantile(.75)), max=float(v.max()), published=p,
                      published_percentile=float((v < p).mean() * 100 + (v == p).mean() * 50))
    return res
sets = {
    "main_all_84": d[d.main_set],
    "main_excl_june_controls_72": d[d.main_set & ~d.after.isin(["2025-07-02", "2025-07-07"])],
    "before_2018-08-18_only_14": d[d.before == "2018-08-18"],
    "extended_98": d,
}
summ = {k: spread(v) for k, v in sets.items()}
m = d[d.main_set]
summ["threshold_counts_main"] = m.threshold.value_counts().sort_index().to_dict()
summ["by_threshold_main"] = m.groupby("threshold")[["inc_ha", "dec_ha", "f1"]].median().round(3).to_dict(orient="index")
summ["spearman_p99_inc_main"] = float(m[["control_p99", "inc_ha"]].corr("spearman").iloc[0, 1])
summ["by_after_date"] = d[d.before == "2018-08-18"][["after", "control_before", "control_p99", "threshold", "inc_ha", "dec_ha", "f1", "inc_jaccard_pub", "fixedctrl_inc_ha", "fixedctrl_f1"]].to_dict(orient="records")
summ["by_before_date_median"] = d.groupby("before")[["raw_median_delta", "inc_ha", "fixedctrl_inc_ha", "fixedctrl_f1"]].median().round(4).to_dict(orient="index")
json.dump(summ, open(f"{out}/T41_summary.json", "w"), indent=1, default=float)

fig, ax = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
afters = sorted(d.after.unique()); x = {a: i for i, a in enumerate(afters)}
for k, (col, title) in enumerate([("inc_ha", "Own control pair (repo rule)"), ("fixedctrl_inc_ha", "Published control pair, threshold 0.30")]):
    for _, r in d.iterrows():
        pub = r.before == "2018-08-18" and r.after == "2025-08-21"
        ax[k].scatter(x[r.after] + np.random.default_rng(hash(r.before) % 999).uniform(-.2, .2), r[col],
                      s=60 if pub else 14, c="#d62728" if pub else ("#1f77b4" if r.main_set else "#999999"),
                      zorder=3 if pub else 2, edgecolor="k" if pub else "none")
    ax[k].axhline(2260.19, color="#d62728", lw=.8, ls="--")
    ax[k].set_xticks(range(len(afters))); ax[k].set_xticklabels([a[5:] for a in afters], rotation=60, fontsize=8)
    ax[k].set_title(title, fontsize=10); ax[k].set_xlabel("2025 after date (points = 2018 before dates)")
    if k == 0:
        for a in afters:
            t = d[d.after == a].threshold.iloc[0]
            ax[0].text(x[a], -230, f"{t:.2f}", ha="center", fontsize=7, color="#555")
ax[0].set_ylabel("NDVI increase area (ha)"); ax[0].set_ylim(-320, 3200)
fig.suptitle("Alqueva: increase area for every cloud-free Jul-Sep 2018 x 2025 scene pair (red = published 18 Aug -> 21 Aug; grey = 13 Aug 2018, PB 02.08). Numbers under left panel = threshold.", fontsize=8)
fig.tight_layout(); fig.savefig(f"{out}/T41_pairs_increase.png", dpi=130)
