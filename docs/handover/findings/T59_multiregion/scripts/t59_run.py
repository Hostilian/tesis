"""T59: neural nets trained on Alqueva + box 2 together (and single-area), frozen, scored on California (4 T51 boxes) and Ribatejo (T57 R3).
Rule: sentinel-handover/T59_multiregion/T59_rule.md. Nothing from California or Ribatejo is used for training."""
import json, sys, time
from pathlib import Path
import numpy as np
import torch, torch.nn as nn
import lightgbm as lgb
import rasterio
from rasterio.warp import reproject, Resampling
from rasterio.transform import Affine
from rasterio.features import rasterize
from scipy import ndimage
from shapely.geometry import shape
from shapely.ops import transform as stransform
from pyproj import Transformer
sys.path.insert(0, "/tmp/t59/code")
from t51_common import features, YEARS

SRC = "/mnt/project-files/sentinel-handover"
BANDS = Path("/tmp/t59/bands"); CDL = Path("/tmp/t59/cdl"); COS = Path("/tmp/t59/cos/cos_cache")
OUT = Path("/tmp/t59/out"); T0 = time.time()
M1_FILE = f"{SRC}/T51_data/T51_M1_frozen_lgbm.txt"
SEEDS = [45, 46, 47]; EPOCHS = 6; NPOOL = 100_000; NSINGLE = 200_000
P_CODES = [66, 67, 68, 69, 71, 72, 74, 75, 76, 77, 204, 210, 211, 212, 215, 217, 218, 220, 223]
W_CODES = [83, 111]
CA_BOXES = ["i18j12", "i04j27", "i16j10", "i15j19"]
to_utm = Transformer.from_crs("EPSG:4326", "EPSG:32629", always_xy=True).transform

def log(*a):
    print(f"[{time.time()-T0:7.1f}s]", *a, flush=True)

# ---------- architectures (copied unchanged from T52b nn_run.py) ----------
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

def seq_index(names):
    return np.stack([[names.index(f"{k}_{y}") for y in YEARS] for k in ("ndvi", "ndmi", "bsi")], 0)

def prep(X, sidx, mu, sd):
    Xs = np.where(np.isfinite(X), (X - mu) / sd, 0.0).astype("float32")
    return torch.from_numpy(np.ascontiguousarray(Xs[:, sidx])), torch.from_numpy(Xs)

def train(kind, seq, xs, y, seed):
    torch.manual_seed(seed)
    net = (TempCNN if kind == "tempcnn" else TSTrans)(xs.shape[1])
    opt = torch.optim.Adam(net.parameters(), lr=1e-3)
    lossf = nn.BCEWithLogitsLoss(); n = len(y); rng = np.random.default_rng(seed)
    yt = torch.from_numpy(y.astype("float32"))
    for ep in range(EPOCHS):
        net.train(); perm = rng.permutation(n)
        for i in range(0, n, 1024):
            b = perm[i:i + 1024]
            opt.zero_grad(); l = lossf(net(seq[b], xs[b]), yt[b]); l.backward(); opt.step()
    return net.eval()

@torch.no_grad()
def predict(net, seq, xs):
    return np.concatenate([torch.sigmoid(net(seq[i:i + 65536], xs[i:i + 65536])).numpy()
                           for i in range(0, len(xs), 65536)])

def patch_filter(f2d, min_px=100):
    lab, n = ndimage.label(f2d, structure=np.ones((3, 3)))
    if n == 0:
        return f2d
    sizes = np.bincount(lab.ravel()); keep = sizes >= min_px; keep[0] = False
    return keep[lab]

def metrics(flag, tgt, dom):
    f, t = flag[dom], tgt[dom]
    tp = float((f & t).sum()); fp = float((f & ~t).sum()); fn = float((~f & t).sum())
    p = tp / max(tp + fp, 1); r = tp / max(tp + fn, 1); f1 = 2 * p * r / max(p + r, 1e-9)
    return dict(precision=round(p, 4), recall=round(r, 4), f1=round(f1, 4),
                accuracy=round(float((f == t).mean()), 4), majority=round(float(max(t.mean(), 1 - t.mean())), 4),
                n_dom=int(dom.sum()), pos_share=round(float(t.mean()), 4))

# ---------- training areas ----------
def load_bands(name):
    z = np.load(BANDS / f"{name}_bands.npz")
    S = {k: z[k] for k in z.files if k.endswith(("_blue", "_red", "_nir", "_swir16"))}
    names, X = features(S)
    joint = z["pub2018_valid"] & z["pub2025_valid"]
    water = z["water_pub2018"] | z["water_pub2025"]
    H, W = joint.shape
    return names, X.reshape(H * W, -1), joint.ravel(), water.ravel(), (H, W), z

def train_area(name, maskfile):
    names, X, joint, water, shp, _ = load_bands(name)
    m = np.load(maskfile)
    c18, c25 = m["c18perm"].ravel(), m["c25perm"].ravel()
    dom = joint & ~c18 & np.isfinite(X).all(1)
    return dict(names=names, X=X, dom=dom, y=c25)

# ---------- test areas ----------
def grid_of(fetch_path):
    g = json.load(open(fetch_path))["grid"]
    return {"transform": Affine(*g["transform"][:6]), "crs": g["crs"], "shape": (g["height"], g["width"])}

def cdl_on_grid(year, grid):
    with rasterio.open(CDL / f"cdl_{year}.tif") as src:
        dst = np.zeros(grid["shape"], dtype="int32")
        reproject(rasterio.band(src, 1), dst, src_transform=src.transform, src_crs=src.crs,
                  dst_transform=grid["transform"], dst_crs=grid["crs"], resampling=Resampling.nearest)
    return dst

def cos_mask(path, grid, pred):
    feats = json.load(open(path))
    shp = []
    for f in feats:
        if not pred(f["properties"]): continue
        g = stransform(to_utm, shape(f["geometry"]))
        if not g.is_valid: g = g.buffer(0)
        if not g.is_empty: shp.append((g, 1))
    if not shp:
        return np.zeros(grid["shape"], bool)
    return rasterize(shp, out_shape=grid["shape"], transform=grid["transform"], fill=0, dtype="uint8").astype(bool)

def test_ca(cid):
    names, X, joint, water, shp, _ = load_bands(f"ca_{cid}")
    grid = grid_of(BANDS / f"ca_{cid}_fetch.json")
    assert grid["shape"] == shp
    c18 = cdl_on_grid(2018, grid).ravel(); c25 = cdl_on_grid(2025, grid).ravel()
    P18 = np.isin(c18, P_CODES); W18 = np.isin(c18, W_CODES); P25 = np.isin(c25, P_CODES)
    return dict(id=cid, names=names, X=X, ok=joint & ~water, D=joint & ~P18 & ~W18, tgt=P25, shp=shp)

def test_ribatejo():
    names, X, joint, water, shp, _ = load_bands("ribatejo_r3")
    grid = grid_of(BANDS / "ribatejo_r3_fetch.json")
    cf = COS / "cos2018v4_-8.726_39.167_-8.612_39.257.json"; c25 = COS / "cos2025v1_-8.726_39.167_-8.612_39.257.json"
    perm18 = cos_mask(cf, grid, lambda p: str(p["cos18v4_n4_c"]).startswith("2.2."))
    water18 = cos_mask(cf, grid, lambda p: str(p["cos18v4_n1_c"]) == "9")
    perm25 = cos_mask(c25, grid, lambda p: str(p["cos25v1_n4_c"]).startswith("2.2."))
    return dict(id="ribatejo_r3", names=names, X=X, ok=joint & ~water, D=(joint & ~perm18.ravel() & ~water18.ravel()),
                tgt=perm25.ravel(), shp=shp)

def main():
    log("loading training areas")
    A = train_area("alqueva_olive", f"{SRC}/T34_data/T34_masks.npz")
    B = train_area("alentejo_box2", f"{SRC}/T38_data/T38_box2_t015_masks.npz")
    assert A["names"] == B["names"]
    names = A["names"]; sidx = seq_index(names)
    domA = np.flatnonzero(A["dom"]); domB = np.flatnonzero(B["dom"])
    # samples (sampling seed 45, fixed)
    rng = np.random.default_rng(45)
    iA = rng.choice(domA, NPOOL, replace=False); iB = rng.choice(domB, NPOOL, replace=False)
    Xp = np.concatenate([A["X"][iA], B["X"][iB]]); yp = np.concatenate([A["y"][iA], B["y"][iB]])
    rng2 = np.random.default_rng(45); iAs = rng2.choice(domA, NSINGLE, replace=False)
    rng3 = np.random.default_rng(45); iBs = rng3.choice(domB, NSINGLE, replace=False)
    single = {"alq": (A["X"][iAs], A["y"][iAs]), "box2": (B["X"][iBs], B["y"][iBs])}
    log("pooled sample", Xp.shape, "pos share", round(float(yp.mean()), 4), "single alq", single["alq"][1].mean().round(4), "box2", single["box2"][1].mean().round(4))

    def std_stats(X):
        mu = np.nanmean(X, 0); sd = np.nanstd(X, 0) + 1e-6
        return np.where(np.isfinite(mu), mu, 0), np.where(np.isfinite(sd), sd, 1)

    models = {}   # (arm, seed) -> callable(X) -> prob
    groups = {"pool": (Xp, yp), "alq": single["alq"], "box2": single["box2"]}
    for gname, (Xt, yt) in groups.items():
        mu, sd = std_stats(Xt)
        seq_t, xs_t = prep(Xt, sidx, mu, sd)
        arm_name = {"pool": "A1_tempcnn_pool", "alq": "A4_tempcnn_alq", "box2": "A5_tempcnn_box2"}[gname]
        for kind, arm in (("tempcnn", arm_name), ("transformer", "A2_transformer_pool")):
            if gname != "pool" and kind == "transformer":
                continue
            for seed in SEEDS:
                net = train(kind, seq_t, xs_t, yt, seed)
                models[(arm, seed)] = (lambda net, mu, sd: (lambda X: predict(net, *prep(X, sidx, mu, sd))))(net, mu, sd)
                log("trained", arm, seed)
        if gname == "pool":
            lg = lgb.LGBMClassifier(n_estimators=400, learning_rate=0.05, num_leaves=31, min_child_samples=100,
                                    colsample_bytree=0.8, subsample=0.8, subsample_freq=1, reg_lambda=1.0,
                                    random_state=45, n_jobs=4, verbose=-1).fit(Xt, yt)
            models[("A3_lgbm_pool", 45)] = lambda X, lg=lg: lg.predict_proba(X)[:, 1]
            log("trained A3 lgbm pooled")
    m1 = lgb.Booster(model_file=M1_FILE)
    models[("M1", 0)] = lambda X: m1.predict(X)
    del A, B
    # ---------- score test sets ----------
    tests = [test_ribatejo()] + [test_ca(c) for c in CA_BOXES]
    keys = sorted(set(models.keys()), key=str)
    # per set: pixel and patch flags concatenated over boxes, with block ids
    sets = {"california": [t for t in tests if t["id"] != "ribatejo_r3"], "ribatejo": [tests[0]]}
    res = {"arms": [str(k) for k in keys], "sets": {}}
    for sname, boxes in sets.items():
        flags_pix = {str(k): [] for k in keys}; flags_pat = {str(k): [] for k in keys}
        Ds, Ts, bids, fit = [], [], [], {}
        for bi, t in enumerate(boxes):
            H, W = t["shp"]
            probs = {str(k): models[k](t["X"]) for k in keys}
            for k in keys:
                f = (probs[str(k)] > 0.5) & t["ok"]
                fp = patch_filter(f.reshape(H, W)).ravel() & t["ok"]
                flags_pix[str(k)].append(f); flags_pat[str(k)].append(fp)
            Ds.append(t["D"]); Ts.append(t["tgt"])
            blk = (np.arange(H * W) // W // 100) * 100 + (np.arange(H * W) % W) // 100
            bids.append(blk + bi * 100000)
            log(sname, t["id"], "pixels in D", int(t["D"].sum()), "target share", round(float(t["tgt"][t["D"]].mean()), 4))
        D = np.concatenate(Ds); T = np.concatenate(Ts); bid = np.concatenate(bids)
        ub = np.unique(bid[D]); ids = np.searchsorted(ub, bid)
        out = {"n_boxes": len(boxes), "n_D": int(D.sum()), "target_share": round(float(T[D].mean()), 4),
               "majority": round(float(max(T[D].mean(), 1 - T[D].mean())), 4), "arms": {}}
        counts = {}
        for k in keys:
            ks = str(k)
            fpat = np.concatenate(flags_pat[ks]); fpix = np.concatenate(flags_pix[ks])
            out["arms"][ks] = {"patch": metrics(fpat, T, D), "pixel": metrics(fpix, T, D)}
            f = fpat & D
            tp = np.bincount(ids, weights=(f & T), minlength=len(ub))
            fpp = np.bincount(ids, weights=(f & ~T), minlength=len(ub))
            fn = np.bincount(ids, weights=(~f & T & D), minlength=len(ub))
            counts[ks] = (tp, fpp, fn)
        sets_out = out
        res["sets"][sname] = sets_out
        # block bootstrap of F1 differences (patch flags), 1 km blocks, 1000 reps
        rng = np.random.default_rng(59)
        samples = [rng.integers(0, len(ub), len(ub)) for _ in range(1000)]
        def f1s(ks, s):
            tp, fp_, fn_ = counts[ks]
            a, b, c = tp[s].sum(), fp_[s].sum(), fn_[s].sum()
            return 2 * a / max(2 * a + b + c, 1e-9)
        def seed_mean(prefix, s):
            ks = [str(k) for k in keys if str(k)[0:len(prefix)] == prefix and str(k)[1:].startswith("")]
            return None
        boot = {}
        def arm_key(arm):
            return [str(k) for k in keys if k[0] == arm]
        def mean_f1(arm, s):
            return float(np.mean([f1s(ks, s) for ks in arm_key(arm)]))
        comparisons = [("A1_tempcnn_pool", "M1"), ("A2_transformer_pool", "M1"), ("A3_lgbm_pool", "M1"),
                       ("A4_tempcnn_alq", "M1"), ("A5_tempcnn_box2", "M1"),
                       ("A1_tempcnn_pool", "A4_tempcnn_alq"), ("A1_tempcnn_pool", "A5_tempcnn_box2")]
        for a, b in comparisons:
            d = np.array([mean_f1(a, s) - mean_f1(b, s) for s in samples])
            point = mean_f1(a, np.arange(len(ub))) - mean_f1(b, np.arange(len(ub)))
            boot[f"{a} minus {b}"] = {"point": round(point, 4),
                                       "ci95": [round(float(np.percentile(d, 2.5)), 4), round(float(np.percentile(d, 97.5)), 4)]}
        sets_out["bootstrap_patch_f1_seedmean"] = boot
        sets_out["seed_f1"] = {str(k): round(f1s(str(k), np.arange(len(ub))), 4) for k in keys}
        log(sname, "done bootstrap")
    # fit checks on Alqueva and box 2 (in-sample, not evidence)
    res["runtime_s"] = round(time.time() - T0, 1)
    (OUT / "t59_scores.json").write_text(json.dumps(res, indent=1))
    log("wrote", OUT / "t59_scores.json")

if __name__ == "__main__":
    main()
