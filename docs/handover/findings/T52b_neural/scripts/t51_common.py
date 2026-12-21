"""T51 shared code: the T45 F1 feature set (copied unchanged from T47_scripts/t47_ml.py, itself == T45 features(S, context=False))."""
import numpy as np

YEARS = list(range(2018, 2026))


def nd(a, b):
    with np.errstate(invalid="ignore", divide="ignore"):
        return (a - b) / (a + b)


def features(S):  # == T45 features(S, context=False)
    L = {}; names, cols = [], []
    def add(n, a):
        names.append(n); cols.append(a.astype("float32"))
    for lay in ["pub2018", "pub2025", "may2025"] + [f"ann{y}" for y in YEARS]:
        b = {k: S[f"{lay}_{k}"] for k in ("blue", "red", "nir", "swir16")}
        L[lay] = {"ndvi": nd(b["nir"], b["red"]), "ndmi": nd(b["nir"], b["swir16"]),
                  "bsi": nd(b["swir16"] + b["red"], b["nir"] + b["blue"])}
    for y in YEARS:
        for k in ("ndvi", "ndmi", "bsi"):
            add(f"{k}_{y}", L[f"ann{y}"][k])
    g = {y: L[f"ann{y}"]["ndvi"] - L["ann2018"]["ndvi"] for y in YEARS[1:]}
    for y in YEARS[1:]:
        add(f"gain_ndvi_{y}", g[y])
    d_pub = L["pub2025"]["ndvi"] - L["pub2018"]["ndvi"]; amp = L["pub2025"]["ndvi"] - L["may2025"]["ndvi"]
    add("pub_ndvi_2018", L["pub2018"]["ndvi"]); add("pub_ndvi_2025", L["pub2025"]["ndvi"]); add("d_pub", d_pub)
    add("d_pub_ndmi", L["pub2025"]["ndmi"] - L["pub2018"]["ndmi"]); add("may2025_ndvi", L["may2025"]["ndvi"])
    add("amp", amp); add("abs_amp", np.abs(amp))
    stack = np.stack([L[f"ann{y}"]["ndvi"] for y in YEARS], 0); ok = np.isfinite(stack); n = ok.sum(0)
    x = np.array(YEARS, "float64")[:, None, None]
    with np.errstate(invalid="ignore", divide="ignore"):
        xm = np.where(ok, x, 0).sum(0) / n; ym = np.nansum(stack, 0) / n
        sxy = np.where(ok, (x - xm) * (np.nan_to_num(stack) - ym), 0).sum(0); sxx = np.where(ok, (x - xm) ** 2, 0).sum(0)
        slope = np.where(n >= 3, sxy / sxx, np.nan)
    allnan = n == 0
    add("ndvi_slope", slope)
    add("ndvi_std", np.where(n >= 3, np.nanstd(np.where(ok, stack, np.nan), 0), np.nan))
    add("ndvi_max", np.where(allnan, np.nan, np.nanmax(np.where(ok, stack, -9), 0)))
    add("min_g2024_g2025", np.minimum(g[2024], g[2025]))
    add("n_years_gain_gt_012", sum(np.nan_to_num(g[y], nan=-9) > 0.12 for y in YEARS[1:]).astype("float32"))
    add("year_of_max_ndvi", np.where(allnan, np.nan, np.argmax(np.where(ok, stack, -9), 0) + 2018.0))
    return names, np.stack(cols, -1)
