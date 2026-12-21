"""T56 (arm A5): TempCNN with the T42 Sentinel-1 features added to the static branch, vs the same TempCNN on S2 only (A1)
and the frozen M1. Train on Alqueva only, freeze, score box 2 unchanged. Rule: T55_neural_plus_rule.md.
Usage: python3 t56_fusion.py <seed>
"""
import json, sys, time
from pathlib import Path
import numpy as np, torch, torch.nn as nn, lightgbm as lgb
SEED = int(sys.argv[1])
sys.path.insert(0, "/tmp/t56/scripts")
from t51_common import features, YEARS

torch.set_num_threads(4); torch.manual_seed(SEED)
SH = Path("/mnt/attach/project-files/sentinel-handover")
BANDS = {"alqueva": "/tmp/t56/bands/alqueva_olive_bands.npz", "box2": "/tmp/t56/bands/alentejo_box2_bands.npz"}
S1 = {"alqueva": "/tmp/t56/s1/alqueva_olive_s1_stack.npz", "box2": "/tmp/t56/s1/alentejo_box2_s1_stack.npz"}
MASKS = {"alqueva": SH / "T34_data/T34_masks.npz", "box2": SH / "T38_data/T38_box2_t015_masks.npz"}
M1_FILE = SH / "T51_data/T51_M1_frozen_lgbm.txt"
OUT = Path("/tmp/t56/out"); OUT.mkdir(parents=True, exist_ok=True)
S1_NAMES = ["s1_dVH", "s1_dVV", "s1_dXR"]


def load(case):
    z = np.load(BANDS[case])
    S = {k: z[k] for k in z.files if k.endswith(("_blue", "_red", "_nir", "_swir16"))}
    names, X = features(S)
    H, W = z["pub2018_valid"].shape
    X = X.reshape(H * W, -1)
    s = np.load(S1[case])
    with np.errstate(invalid="ignore", divide="ignore"):
        dVH = 10 * np.log10(s["med2025_VH"] / s["med2018_VH"])
        dVV = 10 * np.log10(s["med2025_VV"] / s["med2018_VV"])
    dXR = dVH - dVV
    assert dVH.shape == (H, W), (dVH.shape, (H, W))
    s1 = np.stack([dVH, dVV, dXR], -1).reshape(H * W, 3).astype("float32")
    joint = (z["pub2018_valid"] & z["pub2025_valid"]).ravel()
    water = (z["water_pub2018"] | z["water_pub2025"]).ravel()
    m = np.load(MASKS[case])
    return dict(names=names, X=X, S1=s1, s1ok=np.isfinite(s1).all(1), joint=joint, water=water,
                c18=m["c18perm"].ravel(), c25=m["c25perm"].ravel(), shape=(H, W))


def seq_index(names):
    return np.stack([[names.index(f"{k}_{y}") for y in YEARS] for k in ("ndvi", "ndmi", "bsi")], 0)


class TempCNN(nn.Module):
    def __init__(s, nf):
        super().__init__()
        c = lambda i, o: [nn.Conv1d(i, o, 5, padding=2), nn.BatchNorm1d(o), nn.ReLU()]
        s.conv = nn.Sequential(*c(3, 64), nn.Dropout(0.1), *c(64, 64), nn.Dropout(0.1), *c(64, 64))
        s.head = nn.Sequential(nn.Flatten(), nn.Linear(64 * 8, 128), nn.ReLU(), nn.Dropout(0.2))
        s.stat = nn.Sequential(nn.Linear(nf, 64), nn.ReLU())
        s.out = nn.Linear(128 + 64, 1)

    def forward(s, seq, x):
        return s.out(torch.cat([s.head(s.conv(seq)), s.stat(x)], 1)).squeeze(1)


def prep(X, sidx, mu, sd):
    Xs = np.where(np.isfinite(X), (X - mu) / sd, 0.0).astype("float32")
    return torch.from_numpy(np.ascontiguousarray(Xs[:, sidx])), torch.from_numpy(Xs)


def train(seq, xs, y, epochs=6):
    net = TempCNN(xs.shape[1]); opt = torch.optim.Adam(net.parameters(), lr=1e-3)
    lossf = nn.BCEWithLogitsLoss(); rng = np.random.default_rng(SEED); n = len(y)
    yt = torch.from_numpy(y.astype("float32"))
    for ep in range(epochs):
        net.train(); perm = rng.permutation(n); tot = 0.0
        for i in range(0, n, 1024):
            b = perm[i:i + 1024]
            opt.zero_grad(); l = lossf(net(seq[b], xs[b]), yt[b]); l.backward(); opt.step(); tot += float(l) * len(b)
        print("epoch", ep + 1, round(tot / n, 4), flush=True)
    return net.eval()


@torch.no_grad()
def predict(net, seq, xs):
    return np.concatenate([torch.sigmoid(net(seq[i:i + 65536], xs[i:i + 65536])).numpy()
                           for i in range(0, len(xs), 65536)])


def main():
    t0 = time.time()
    A = load("alqueva"); B = load("box2")
    XA = np.hstack([A["X"], A["S1"]]); XB = np.hstack([B["X"], B["S1"]])
    names = A["names"] + S1_NAMES; sidx = seq_index(A["names"])
    domA = A["joint"] & ~A["c18"] & A["s1ok"] & np.isfinite(A["X"]).all(1)
    domB = B["joint"] & ~B["c18"] & B["s1ok"] & np.isfinite(B["X"]).all(1)
    print("train domain", int(domA.sum()), "box2 domain", int(domB.sum()),
          "S1 valid share alq", round(float(A["s1ok"].mean()), 4), "box2", round(float(B["s1ok"].mean()), 4), flush=True)
    rng = np.random.default_rng(45)
    tr = rng.choice(np.flatnonzero(domA), size=200_000, replace=False)
    res = {"seed": SEED, "n_train": int(len(tr)), "features_A5": names, "domain_box2": int(domB.sum())}
    probs = {}
    for arm, ncol in [("A1", 44), ("A5", 47)]:
        XAa = XA[:, :ncol]; XBa = XB[:, :ncol]
        mu = np.nanmean(XAa[tr], 0); sd = np.nanstd(XAa[tr], 0) + 1e-6
        seqA, xA = prep(XAa, sidx, mu, sd); seqB, xB = prep(XBa, sidx, mu, sd)
        net = train(seqA[tr], xA[tr], A["c25"][tr])
        torch.save(net.state_dict(), OUT / f"seed{SEED}_{arm}_frozen.pt")
        probs[arm] = predict(net, seqB, xB)
        print(arm, "done", round(time.time() - t0, 1), flush=True)
    m1 = lgb.Booster(model_file=str(M1_FILE))
    probs["M1"] = m1.predict(B["X"])
    np.savez_compressed(OUT / f"seed{SEED}_box2_probs.npz", **{k: v.astype("float32") for k, v in probs.items()})
    res["runtime_s"] = round(time.time() - t0, 1)
    (OUT / f"seed{SEED}_run.json").write_text(json.dumps(res, indent=1))
    print("saved", res["runtime_s"], flush=True)


if __name__ == "__main__":
    main()
