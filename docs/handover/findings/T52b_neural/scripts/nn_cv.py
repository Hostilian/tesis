"""T52b: Alqueva 5-fold 2 km block CV for TempCNN and transformer, same folds as T45 (alq_fold), 300 m buffer."""
import json, sys, time
from pathlib import Path
import numpy as np, torch
from scipy import ndimage
sys.path.insert(0, "/tmp/nn/scripts")
from nn_run import load, seq_index, TempCNN, TSTrans, prep, train, predict, prf
from t51_common import YEARS
OUT = Path("/tmp/nn/out")
t0 = time.time()
A = load("alqueva")
names = A["names"]; sidx = seq_index(names)
H, W = A["shape"]
fold = np.load("/mnt/project-files/sentinel-handover/T45_data/T45_masks.npz")["alq_fold"].ravel()
print("folds", np.unique(fold), flush=True)
dom = A["joint"] & ~A["c18"] & np.isfinite(A["X"]).all(1)
ok = A["joint"] & ~A["water"]
oof_probs = {}
rows = {}
# scaling: same statistics as the frozen models (training sample of the full Alqueva domain)
rng0 = np.random.default_rng(45)
tr0 = rng0.choice(np.flatnonzero(dom), size=min(200_000, dom.sum()), replace=False)
mu = np.nanmean(A["X"][tr0], 0); sd = np.nanstd(A["X"][tr0], 0) + 1e-6
mu = np.where(np.isfinite(mu), mu, 0); sd = np.where(np.isfinite(sd), sd, 1)
seq, xs = prep(A["X"], sidx, mu, sd)
for kind in ("tempcnn", "transformer"):
    oof = np.full(H * W, np.nan, dtype="float32")
    for f in sorted(set(np.unique(fold)) - {-1}):
        test = (fold == f).reshape(H, W)
        # 300 m = 30 px buffer around the test fold (Chebyshev)
        near = ndimage.binary_dilation(test, structure=np.ones((3, 3)), iterations=30).ravel()
        trm = dom & ~near & (fold != f)
        tr = np.random.default_rng(45).choice(np.flatnonzero(trm), size=min(200_000, trm.sum()), replace=False)
        torch.manual_seed(45)
        net = train(kind, seq[tr], xs[tr], A["c25"][tr], epochs=6)
        te = np.flatnonzero(fold == f)
        oof[te] = predict(net, seq[te], xs[te])
        print(kind, "fold", f, "n_train", len(tr), round(time.time() - t0, 1), flush=True)
    oof_probs[kind] = oof
    flag = (oof.reshape(H, W) > 0.5).ravel() & ok
    rows[kind] = prf(flag, A["c25"], dom)
# M1 out-of-fold from T45 (same folds) and the same pixels, same domain
m1oof = np.load("/mnt/project-files/sentinel-handover/T45_data/T45_masks.npz")["alq_prob_M1_oof"].ravel()
rows["M1_T45_oof"] = prf((m1oof > 0.5) & ok, A["c25"], dom)
np.savez_compressed(OUT / "alq_cv_oof.npz", **{k: v for k, v in oof_probs.items()})
res = {"folds": "T45 alq_fold", "buffer_px": 30, "rows_alqueva_domain_D_block_cv": rows,
       "note": "scaling stats from the full-Alqueva training sample, as in the frozen models; M1 row is T45 out-of-fold probabilities on the same pixels", "runtime_s": round(time.time() - t0, 1)}
(OUT / "alq_cv_scores.json").write_text(json.dumps(res, indent=1))
print(json.dumps(rows, indent=1))
