"""T58 arm A6: masked-time-series pretraining on unlabelled Alqueva pixels, then TempCNN fine-tuned on Alqueva labels.
Rule: sentinel-handover/T58_ssl_pretrain/T58_rule.md. Usage: python t58_a6.py <outdir>
Stage 'pretrain' writes encoder; stage 'finetune' trains seeds 45,46,47 and A1 reference (seed 45, no pretraining);
stage 'box2' scores box 2 and the 1 km block bootstrap."""
import hashlib, json, sys, time
from pathlib import Path
import numpy as np, torch, torch.nn as nn, lightgbm as lgb
sys.path.insert(0, "/tmp/nn/scripts")
from nn_run import load, seq_index, TempCNN, prep, predict, prf, M1_FILE
torch.set_num_threads(4)
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
T0 = time.time()
def log(*a):
    print(f"[{time.time()-T0:7.1f}s]", *a, flush=True)
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

A = load("alqueva"); B = load("box2")
names = A["names"]; assert names == B["names"]
sidx = seq_index(names)
domA = A["joint"] & ~A["c18"] & np.isfinite(A["X"]).all(1)
rng45 = np.random.default_rng(45)
tr = rng45.choice(np.flatnonzero(domA), size=min(200_000, int(domA.sum())), replace=False)
Xtr = A["X"][tr]
mu = np.nanmean(Xtr, 0); sd = np.nanstd(Xtr, 0) + 1e-6
mu = np.where(np.isfinite(mu), mu, 0); sd = np.where(np.isfinite(sd), sd, 1)
seqA, xA = prep(A["X"], sidx, mu, sd)
seqB, xB = prep(B["X"], sidx, mu, sd)
ytr = A["c25"][tr]
del Xtr

class Encoder(nn.Module):
    def __init__(s):
        super().__init__()
        c = lambda i, o: [nn.Conv1d(i, o, 5, padding=2), nn.BatchNorm1d(o), nn.ReLU()]
        s.conv = nn.Sequential(*c(3, 64), nn.Dropout(0.1), *c(64, 64), nn.Dropout(0.1), *c(64, 64))
    def forward(s, seq):
        return s.conv(seq)

def pretrain():
    # unlabelled pool: jointly valid, not water, finite in all years; labels never read
    pool = np.flatnonzero(A["joint"] & ~A["water"] & np.isfinite(A["X"]).all(1))
    rng = np.random.default_rng(58)
    pool = rng.choice(pool, size=min(200_000, len(pool)), replace=False)
    seq = seqA[pool]
    log("pretrain pool", len(pool))
    torch.manual_seed(58)
    enc = Encoder(); dec = nn.Sequential(nn.Flatten(), nn.Linear(64 * 8, 24))
    opt = torch.optim.Adam(list(enc.parameters()) + list(dec.parameters()), lr=1e-3)
    lossf = nn.MSELoss(); n = len(pool)
    for ep in range(6):
        enc.train(); dec.train(); perm = rng.permutation(n); tot = 0.0
        for i in range(0, n, 1024):
            b = perm[i:i + 1024]; x = seq[b].clone()
            m = torch.zeros(len(b), 8, dtype=torch.bool)
            for r in range(len(b)):
                m[r, rng.choice(8, 3, replace=False)] = True
            mt = m.unsqueeze(1).expand(-1, 3, -1)
            x[mt] = 0.0
            pred = dec(enc(x)).view(-1, 3, 8)
            opt.zero_grad(); l = ((pred - seq[b]) ** 2)[mt].mean(); l.backward(); opt.step()
            tot += float(l) * len(b)
        log("pretrain epoch", ep + 1, round(tot / n, 5))
    torch.save(enc.state_dict(), OUT / "a6_encoder_pretrained.pt")
    return sha(OUT / "a6_encoder_pretrained.pt")

def train(seed, init_enc=None):
    torch.manual_seed(seed)
    net = TempCNN(44)
    if init_enc is not None:
        sd_ = torch.load(init_enc)
        net.conv.load_state_dict({k[len("conv."):]: v for k, v in sd_.items()})
    opt = torch.optim.Adam(net.parameters(), lr=1e-3)
    lossf = nn.BCEWithLogitsLoss(); n = len(ytr); r = np.random.default_rng(seed)
    yt = torch.from_numpy(ytr.astype("float32")); s_ = seqA[tr]; x_ = xA[tr]
    net.train()
    for ep in range(6):
        perm = r.permutation(n); tot = 0.0
        for i in range(0, n, 1024):
            b = perm[i:i + 1024]
            opt.zero_grad(); l = lossf(net(s_[b], x_[b]), yt[b]); l.backward(); opt.step(); tot += float(l) * len(b)
        log(f"seed {seed} init={'pre' if init_enc else 'rand'} epoch {ep+1}", round(tot / n, 4))
    return net.eval()

if __name__ == "__main__":
    stage = sys.argv[2]
    if stage == "pretrain":
        log("pretrain sha", pretrain())
    elif stage == "finetune":
        res = {}
        for seed in (45, 46, 47):
            net = train(seed, OUT / "a6_encoder_pretrained.pt")
            torch.save(net.state_dict(), OUT / f"a6_finetuned_seed{seed}.pt")
            res[seed] = sha(OUT / f"a6_finetuned_seed{seed}.pt")
        net = train(45, None)
        torch.save(net.state_dict(), OUT / "a1_reference_seed45.pt")
        res["a1_reference_seed45"] = sha(OUT / "a1_reference_seed45.pt")
        (OUT / "frozen_sha256.json").write_text(json.dumps(res, indent=1))
        log("frozen", res)
    elif stage == "box2":
        probs = {}
        for seed in (45, 46, 47):
            net = TempCNN(44); net.load_state_dict(torch.load(OUT / f"a6_finetuned_seed{seed}.pt")); net.eval()
            probs[f"a6_seed{seed}"] = predict(net, seqB, xB)
        probs["a6_mean"] = (probs["a6_seed45"] + probs["a6_seed46"] + probs["a6_seed47"]) / 3
        a1 = TempCNN(44); a1.load_state_dict(torch.load(OUT / "a1_reference_seed45.pt")); a1.eval()
        probs["a1_ref"] = predict(a1, seqB, xB)
        m1 = lgb.Booster(model_file=M1_FILE); probs["M1"] = m1.predict(B["X"])
        np.savez_compressed(OUT / "box2_probs_t58.npz", **probs)
        dom = B["joint"] & ~B["c18"]; tgt = B["c25"] & dom; ok = ~B["water"] & B["joint"]
        H, W = B["shape"]
        blk = ((np.arange(H * W) // W) // 100) * 100 + (np.arange(H * W) % W) // 100
        ids = np.unique(blk[dom])
        def counts(flag):
            f = flag & ok & dom
            return [np.bincount(blk, weights=w, minlength=blk.max() + 1) for w in (f & tgt, f & ~tgt, ~f & tgt)]
        C = {k: counts(v > 0.5) for k, v in probs.items()}
        def sc(c):
            tp, fp, fn = [x.sum() for x in c]
            p = tp / max(tp + fp, 1); r_ = tp / max(tp + fn, 1)
            return dict(precision=round(float(p), 4), recall=round(float(r_), 4), f1=round(float(2*tp/max(2*tp+fp+fn,1)), 4))
        rows = {k: sc(C[k]) for k in C}
        seed_f1 = [rows[f"a6_seed{s}"]["f1"] for s in (45, 46, 47)]
        rng = np.random.default_rng(58); boot = {k: [] for k in C}
        for _ in range(1000):
            s = rng.choice(ids, size=len(ids), replace=True); f1 = {}
            for k in C:
                tp, fp, fn = [x[s].sum() for x in C[k]]; f1[k] = 2*tp/max(2*tp+fp+fn, 1e-9)
            for k in C: boot[k].append(f1[k] - f1["M1"])
        diff = {k: dict(f1_minus_M1=round(rows[k]["f1"] - rows["M1"]["f1"], 4),
                        ci95=[round(float(np.percentile(boot[k], 2.5)), 4), round(float(np.percentile(boot[k], 97.5)), 4)]) for k in C}
        out = dict(rows_box2_pixel=rows, diff_vs_M1=diff, a6_seed_f1=seed_f1,
                   a6_seed_f1_mean=round(float(np.mean(seed_f1)), 4), a6_seed_f1_range=[min(seed_f1), max(seed_f1)],
                   n_dom=int(dom.sum()), n_blocks=int(len(ids)), target_share=round(float(tgt[dom].mean()), 4))
        (OUT / "box2_t58_scores.json").write_text(json.dumps(out, indent=1))
        log(json.dumps(out, indent=1))
