"""NN rule (/tmp/nn/NN_rule.md): train TempCNN and transformer on Alqueva, freeze, score box 2 unchanged."""
import json, sys, time
from pathlib import Path
import numpy as np, torch, torch.nn as nn, lightgbm as lgb
sys.path.insert(0, "/tmp/nn/scripts")
from t51_common import features, YEARS

torch.set_num_threads(4); torch.manual_seed(45)
BANDS = {"alqueva": "/tmp/nn/bands/alqueva_olive_bands.npz", "box2": "/tmp/nn/bands/alentejo_box2_bands.npz"}
MASKS = {"alqueva": "/mnt/project-files/sentinel-handover/T34_data/T34_masks.npz",
         "box2": "/mnt/project-files/sentinel-handover/T38_data/T38_box2_t015_masks.npz"}
M1_FILE = "/mnt/project-files/sentinel-handover/T51_data/T51_M1_frozen_lgbm.txt"
OUT = Path("/tmp/nn/out")

def load(case):
    z = np.load(BANDS[case])
    S = {k: z[k] for k in z.files if k.endswith(("_blue", "_red", "_nir", "_swir16"))}
    names, X = features(S)
    joint = z["pub2018_valid"] & z["pub2025_valid"]
    water = z["water_pub2018"] | z["water_pub2025"]
    m = np.load(MASKS[case])
    c18, c25 = m["c18perm"], m["c25perm"]
    H, W = joint.shape
    X = X.reshape(H * W, -1)
    return dict(names=names, X=X, joint=joint.ravel(), water=water.ravel(), c18=c18.ravel(), c25=c25.ravel(), shape=(H, W))

def seq_index(names):
    idx = {}
    for k in ("ndvi", "ndmi", "bsi"):
        idx[k] = [names.index(f"{k}_{y}") for y in YEARS]
    return np.stack([idx["ndvi"], idx["ndmi"], idx["bsi"]], 0)  # (3, 8)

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

class TSTrans(nn.Module):
    def __init__(s, nf, d=64):
        super().__init__()
        s.emb = nn.Linear(3, d); s.pos = nn.Parameter(torch.zeros(1, 8, d))
        s.enc = nn.TransformerEncoder(nn.TransformerEncoderLayer(d, 4, 128, dropout=0.1, batch_first=True), 2)
        s.stat = nn.Sequential(nn.Linear(nf, 64), nn.ReLU())
        s.out = nn.Linear(d + 64, 1)
    def forward(s, seq, x):
        h = s.enc(s.emb(seq.transpose(1, 2)) + s.pos).mean(1)
        return s.out(torch.cat([h, s.stat(x)], 1)).squeeze(1)

def prep(X, sidx, mu, sd):
    Xs = np.where(np.isfinite(X), (X - mu) / sd, 0.0).astype("float32")
    seq = Xs[:, sidx]  # (N, 3, 8)
    return torch.from_numpy(np.ascontiguousarray(seq)), torch.from_numpy(Xs)

def train(kind, seq, xs, y, epochs=6):
    net = (TempCNN if kind == "tempcnn" else TSTrans)(xs.shape[1])
    opt = torch.optim.Adam(net.parameters(), lr=1e-3)
    lossf = nn.BCEWithLogitsLoss(); n = len(y); rng = np.random.default_rng(45)
    yt = torch.from_numpy(y.astype("float32"))
    for ep in range(epochs):
        net.train(); perm = rng.permutation(n); tot = 0.0
        for i in range(0, n, 1024):
            b = perm[i:i + 1024]
            opt.zero_grad(); l = lossf(net(seq[b], xs[b]), yt[b]); l.backward(); opt.step(); tot += float(l) * len(b)
        print(kind, "epoch", ep + 1, round(tot / n, 4), flush=True)
    return net.eval()

@torch.no_grad()
def predict(net, seq, xs):
    out = []
    for i in range(0, len(xs), 65536):
        out.append(torch.sigmoid(net(seq[i:i + 65536], xs[i:i + 65536])).numpy())
    return np.concatenate(out)

def prf(flag, tgt, dom):
    f, t = flag[dom], tgt[dom]
    tp = (f & t).sum(); fp = (f & ~t).sum(); fn = (~f & t).sum()
    p = tp / max(tp + fp, 1); r = tp / max(tp + fn, 1); f1 = 2 * p * r / max(p + r, 1e-9)
    return dict(precision=round(float(p), 4), recall=round(float(r), 4), f1=round(float(f1), 4),
                accuracy=round(float((f == t).mean()), 4), n_dom=int(dom.sum()), pos_share=round(float(t.mean()), 4))

def run():
    t0 = time.time()
    A = load("alqueva"); B = load("box2")
    names = A["names"]; assert names == B["names"]
    sidx = seq_index(names)
    domA = A["joint"] & ~A["c18"] & np.isfinite(A["X"]).all(1)
    domB = B["joint"] & ~B["c18"]
    rng = np.random.default_rng(45)
    tr = np.flatnonzero(domA)
    tr = rng.choice(tr, size=min(200_000, len(tr)), replace=False)
    Xtr = A["X"][tr]
    mu = np.nanmean(Xtr, 0); sd = np.nanstd(Xtr, 0) + 1e-6
    mu = np.where(np.isfinite(mu), mu, 0); sd = np.where(np.isfinite(sd), sd, 1)
    seqA, xA = prep(A["X"], sidx, mu, sd)
    seqB, xB = prep(B["X"], sidx, mu, sd)
    ytr = A["c25"][tr]
    res = {"n_train": int(len(tr)), "train_pos_share": round(float(ytr.mean()), 4), "names": names}
    probs = {}
    for kind in ("tempcnn", "transformer"):
        net = train(kind, seqA[tr], xA[tr], ytr)
        torch.save(net.state_dict(), OUT / f"{kind}_frozen.pt")
        probs[kind] = {"box2": predict(net, seqB, xB), "alqueva": predict(net, seqA, xA)}
        print(kind, "done", round(time.time() - t0, 1), flush=True)
    # M1 frozen LightGBM on the same 44 features (no NaN fill: LightGBM handles NaN)
    m1 = lgb.Booster(model_file=M1_FILE)
    probs["M1"] = {"box2": m1.predict(B["X"]), "alqueva": m1.predict(A["X"])}
    # threshold baselines on d_pub (feature 'd_pub' from the 44-set)
    dpub_B = B["X"][:, names.index("d_pub")]
    rows = {}
    for name, flag in [("B012", dpub_B > 0.12), ("B030", dpub_B > 0.30)]:
        rows[name] = prf(flag & B["joint"] & ~B["water"], B["c25"], domB)
    for name, p in probs.items():
        flag = (p["box2"] > 0.5) & B["joint"] & ~B["water"]
        rows[name] = prf(flag, B["c25"], domB)
        pa = (p["alqueva"] > 0.5) & A["joint"] & ~A["water"]
        rows[name + "_alqueva_insample"] = prf(pa, A["c25"], domA)
    res["box2_rows"] = {k: v for k, v in rows.items() if "alqueva" not in k}
    res["alqueva_rows_insample"] = {k: v for k, v in rows.items() if "alqueva" in k}
    res["runtime_s"] = round(time.time() - t0, 1)
    np.savez_compressed(OUT / "box2_probs.npz", **{f"{k}": v["box2"].astype("float32") for k, v in probs.items()})
    (OUT / "nn_scores.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res["box2_rows"], indent=1))
    print(json.dumps(res["alqueva_rows_insample"], indent=1))

if __name__ == "__main__":
    run()
