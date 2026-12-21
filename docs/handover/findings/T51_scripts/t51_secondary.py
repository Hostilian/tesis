"""T51 secondary label check (T51_rule.md): D' = D and not P in CDL 2017; target' = P in CDL 2024 and 2025;
pixels of D' that are P in only one of 2024/2025 are left out. Same frozen M1 and same post-processing."""
import json, sys
from pathlib import Path
import lightgbm as lgb, numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent)); from t51_common import features
REPO, S2, MODEL = (Path(a).resolve() for a in sys.argv[1:4])
sys.path.insert(0, str(REPO / "pipeline" / "src")); import case_study as cs
P = [66, 67, 68, 69, 71, 72, 74, 75, 76, 77, 204, 210, 211, 212, 215, 217, 218, 220, 223]; WT = [83, 111]
mdl = lgb.Booster(model_file=str(MODEL)); boxes = [b["cell"] for b in json.loads((S2 / "T51_scenes.json").read_text())["boxes"]]
out = {}; acc = {o: np.zeros(4) for o in ("M1", "B012", "P2")}
for cell in boxes:
    S = dict(np.load(S2 / f"{cell}_bands.npz")); C = dict(np.load(S2 / f"{cell}_cdl.npz"))
    names, X = features(S); H, W = S["pub2018_valid"].shape
    p = mdl.predict(X.reshape(-1, len(names))).reshape(H, W)
    joint = S["pub2018_valid"] & S["pub2025_valid"]; water = S["water_pub2018"] | S["water_pub2025"]
    d_pub = ((S["pub2025_nir"]-S["pub2025_red"])/(S["pub2025_nir"]+S["pub2025_red"])) - ((S["pub2018_nir"]-S["pub2018_red"])/(S["pub2018_nir"]+S["pub2018_red"]))
    g = lambda y: ((S[f"ann{y}_nir"]-S[f"ann{y}_red"])/(S[f"ann{y}_nir"]+S[f"ann{y}_red"])) - ((S["ann2018_nir"]-S["ann2018_red"])/(S["ann2018_nir"]+S["ann2018_red"]))
    post = lambda f: cs.keep_patches_ge(f & joint & ~water, 100)
    flags = {"M1": post(p > 0.5), "B012": post(np.nan_to_num(d_pub, nan=-9) > 0.12), "P2": post((np.nan_to_num(g(2024), nan=-9) > 0.08) & (np.nan_to_num(g(2025), nan=-9) > 0.08))}
    D = joint & ~np.isin(C["cdl2018"], P) & ~np.isin(C["cdl2018"], WT) & ~np.isin(C["cdl2017"], P)
    p24, p25 = np.isin(C["cdl2024"], P), np.isin(C["cdl2025"], P)
    keep = D & (p24 == p25); t = p24 & p25
    for o, f in flags.items():
        acc[o] += [(f & t & keep).sum(), (f & ~t & keep).sum(), (~f & t & keep).sum(), (~f & ~t & keep).sum()]
for o, s in acc.items():
    tp, fp, fn, tn = s; pr = tp / max(tp + fp, 1); rc = tp / max(tp + fn, 1)
    out[o] = {"P": pr, "R": rc, "F1": 2*pr*rc/max(pr+rc, 1e-9), "accuracy": (tp+tn)/s.sum(), "px": int(s.sum())}
Path("/mnt/project-files/sentinel-handover/T51_data/T51_secondary_label_check.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
