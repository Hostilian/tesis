"""Score the frozen box 2 probabilities on the common domain (S1 valid), per seed, with 1 km block bootstrap."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, "/tmp/t56/scripts")
from t51_common import features
SH = Path("/mnt/attach/project-files/sentinel-handover")
seed = int(sys.argv[1])
B = np.load("/tmp/t56/bands/alentejo_box2_bands.npz")
S = np.load("/tmp/t56/s1/alentejo_box2_s1_stack.npz")
M = np.load(SH / "T38_data/T38_box2_t015_masks.npz")
H, W = B["pub2018_valid"].shape
joint = (B["pub2018_valid"] & B["pub2025_valid"]).ravel()
water = (B["water_pub2018"] | B["water_pub2025"]).ravel()
c18 = M["c18perm"].ravel(); c25 = M["c25perm"].ravel()
s1ok = np.isfinite(np.stack([S["med2018_VH"], S["med2025_VH"], S["med2018_VV"], S["med2025_VV"]], -1)).all(-1).ravel()
_, X = features({k: B[k] for k in B.files if k.endswith(("_blue", "_red", "_nir", "_swir16"))})
X = X.reshape(H * W, -1)
dom = joint & ~c18 & s1ok & np.isfinite(X).all(1)
P = np.load(f"/tmp/t56/out/seed{seed}_box2_probs.npz")
BLK = ((np.arange(H)[:, None] // 100) * 11 + (np.arange(W)[None, :] // 100)).ravel()
flags = {k: (P[k] > 0.5) & joint & ~water for k in P.files}
rows = {}
for k, f in flags.items():
    tp = int((f & c25 & dom).sum()); fp = int((f & ~c25 & dom).sum()); fn = int((~f & c25 & dom).sum())
    p, r = tp / (tp + fp), tp / (tp + fn)
    rows[k] = dict(precision=round(p, 4), recall=round(r, 4), f1=round(2 * p * r / (p + r), 4),
                   accuracy=round(float((f == c25)[dom].mean()), 4))
def per_block(f):
    t = c25 & dom; g = f & dom
    return [np.bincount(BLK[dom], weights=x[dom].astype(float), minlength=110) for x in (g & t, g & ~t, ~g & t)]
def f1s(tp, fp, fn):
    return 2 * tp / np.maximum(2 * tp + fp + fn, 1)
def boot(a, b, reps=1000, seed=45):
    nb = 110; rng = np.random.default_rng(seed); d = []
    ok = np.bincount(BLK[dom], minlength=nb) > 0
    idx = np.flatnonzero(ok)
    for _ in range(reps):
        i = rng.choice(idx, len(idx))
        sa = [x[i].sum() for x in a]; sb = [x[i].sum() for x in b]
        d.append(f1s(*sa) - f1s(*sb))
    return [round(float(v), 4) for v in np.percentile(d, [2.5, 97.5])]
pb = {k: per_block(flags[k]) for k in flags}
boots = {f"{a}-{b}": boot(pb[a], pb[b]) for a, b in [("A5", "M1"), ("A5", "A1"), ("A1", "M1")]}
out = {"seed": seed, "domain_px": int(dom.sum()), "rows": rows, "boot_1km_95_F1_diff": boots}
print(json.dumps(out, indent=1))
(Path("/tmp/t56/out") / f"seed{seed}_scores.json").write_text(json.dumps(out, indent=1))
