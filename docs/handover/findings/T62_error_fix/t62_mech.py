"""T62 mechanism check: box 2 recall on young canopy and FP counts by arm (frozen models, same domain)."""
import sys, json
import numpy as np, lightgbm as lgb
sys.path.insert(0, "/tmp/nn/scripts")
import nn_run as nr
B = nr.load("box2"); names = B["names"]; X = B["X"]
D = (B["joint"] & ~B["c18"]).ravel(); T = B["c25"].ravel(); ok = (B["joint"] & ~B["water"]).ravel()
young = X[:, names.index("ndvi_max")] < 0.30
rows = {}
def rep(tag, p):
    f = (p > 0.5) & ok
    rows[tag] = {"recall_young": round(float((f & T & D & young).sum() / max((T & D & young).sum(), 1)), 3),
                 "recall_all": round(float((f & T & D).sum() / max((T & D).sum(), 1)), 3),
                 "FP_px": int((f & ~T & D).sum()), "FP_pasture_crop_px": None}
rep("C0 frozen M1", lgb.Booster(model_file=nr.M1_FILE).predict(X))
for arm in ["C1", "F1", "F2", "F3", "F1b"]:
    ps = [lgb.Booster(model_file=f"/tmp/t62/fix/models/{arm}_seed{s}.txt").predict(X) for s in [62, 63, 64]]
    rep(f"{arm} (seed 62 only)", ps[0])
print(json.dumps(rows, indent=1))
