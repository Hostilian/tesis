"""T50 shared code: loads the T45 definitions (features, load_case, finish, prf, ...) unchanged.

The T45 model script is split at its run marker and only the definitions are executed, so the
features and post-processing are byte-for-byte the T45 code.
"""
import sys
from pathlib import Path

HO = Path(__file__).resolve().parent.parent  # sentinel-handover/
MARK = "# ================================================================ run"


def load_t45(repo, outdir):
    src = (HO / "T45_scripts/t45_model.py").read_text()
    head = src.split(MARK)[0]
    old = sys.argv
    sys.argv = ["t45_model.py", str(repo), str(HO), str(outdir)]
    ns = {"__name__": "t45defs"}
    exec(compile(head, "t45_model.py(defs)", "exec"), ns)
    sys.argv = old
    return ns


GROUPS = {
    "ANN": lambda n: any(n.startswith(p) for p in ("ndvi_20", "ndmi_20", "bsi_20")),
    "GAIN": lambda n: n.startswith("gain_ndvi_") or n in ("ndvi_slope", "ndvi_std", "ndvi_max", "min_g2024_g2025",
                                                          "n_years_gain_gt_012", "year_of_max_ndvi"),
    "PAIR": lambda n: n in ("pub_ndvi_2018", "pub_ndvi_2025", "d_pub", "d_pub_ndmi"),
    "SEASON": lambda n: n in ("may2025_ndvi", "amp", "abs_amp"),
}


def group_cols(names, g):
    if g == "NDMI":
        return [i for i, n in enumerate(names) if "ndmi" in n]
    if g == "BSI":
        return [i for i, n in enumerate(names) if "bsi" in n]
    if g == "NDVI":
        return [i for i, n in enumerate(names) if "ndmi" not in n and "bsi" not in n]
    return [i for i, n in enumerate(names) if GROUPS[g](n)]
