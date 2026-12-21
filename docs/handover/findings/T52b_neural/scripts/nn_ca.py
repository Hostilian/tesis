"""T52b: score frozen M1, TempCNN, transformer, B012 and P2 on the four California boxes (CDL 2025 target)."""
import json, sys
from pathlib import Path
import numpy as np, torch, lightgbm as lgb, rasterio
from rasterio.warp import reproject, Resampling
from rasterio.transform import Affine
from scipy import ndimage
sys.path.insert(0, "/tmp/nn/scripts")
from nn_run import load, seq_index, TempCNN, TSTrans, prep, predict, prf, M1_FILE
from t51_common import features, YEARS

BOXES = ["i18j12", "i04j27", "i16j10", "i15j19"]
P_CODES = [66, 67, 68, 69, 71, 72, 74, 75, 76, 77, 204, 210, 211, 212, 215, 217, 218, 220, 223]
W_CODES = [83, 111]
OUT = Path("/tmp/nn/out")

def train_stats():
    A = load("alqueva")
    domA = A["joint"] & ~A["c18"] & np.isfinite(A["X"]).all(1)
    rng = np.random.default_rng(45)
    tr = np.flatnonzero(domA); tr = rng.choice(tr, size=min(200_000, len(tr)), replace=False)
    Xtr = A["X"][tr]
    mu = np.nanmean(Xtr, 0); sd = np.nanstd(Xtr, 0) + 1e-6
    mu = np.where(np.isfinite(mu), mu, 0); sd = np.where(np.isfinite(sd), sd, 1)
    return mu, sd, A["names"]

def cdl_on_grid(cid, year, grid):
    with rasterio.open(f"/tmp/nn/cdl/cdl_{cid}_{year}.tif") as src:
        dst = np.zeros(grid["shape"], dtype="int32")
        reproject(rasterio.band(src, 1), dst, src_transform=src.transform, src_crs=src.crs,
                  dst_transform=grid["transform"], dst_crs=grid["crs"], resampling=Resampling.nearest)
    return dst

def load_box(cid):
    z = np.load(f"/tmp/nn/ca/bands/ca_{cid}_bands.npz")
    fetch = json.load(open(f"/tmp/nn/ca/bands/ca_{cid}_fetch.json"))
    g = fetch["grid"]
    grid = {"transform": Affine(*g["transform"][:6]), "crs": g["crs"], "shape": (g["height"], g["width"])}
    S = {k: z[k] for k in z.files if k.endswith(("_blue", "_red", "_nir", "_swir16"))}
    names, X = features(S)
    H, W = grid["shape"]
    X = X.reshape(H * W, -1)
    joint = (z["pub2018_valid"] & z["pub2025_valid"]).ravel()
    water = (z["water_pub2018"] | z["water_pub2025"]).ravel()
    c18 = cdl_on_grid(cid, 2018, grid).ravel(); c25 = cdl_on_grid(cid, 2025, grid).ravel()
    P18 = np.isin(c18, P_CODES); W18 = np.isin(c18, W_CODES); P25 = np.isin(c25, P_CODES)
    D = joint & ~P18 & ~W18
    return dict(X=X, names=names, joint=joint, water=water, D=D, tgt=P25, shape=(H, W))

def patch_filter(flag2d, min_px=100):
    lab, n = ndimage.label(flag2d, structure=np.ones((3, 3)))
    if n == 0:
        return flag2d
    sizes = np.bincount(lab.ravel())
    keep = sizes >= min_px; keep[0] = False
    return keep[lab]

def main():
    mu, sd, names = train_stats()
    sidx = seq_index(names)
    nets = {}
    for kind in ("tempcnn", "transformer"):
        net = (TempCNN if kind == "tempcnn" else TSTrans)(44)
        net.load_state_dict(torch.load(OUT / f"{kind}_frozen.pt")); nets[kind] = net.eval()
    m1 = lgb.Booster(model_file=M1_FILE)
    flags_all, D_all, T_all, bid_all = {}, [], [], []
    per_box = {}
    for bi, cid in enumerate(BOXES):
        B = load_box(cid)
        assert B["names"] == names
        H, W = B["shape"]
        X = B["X"]
        seq, xs = prep(X, sidx, mu, sd)
        probs = {"M1": m1.predict(X), "tempcnn": predict(nets["tempcnn"], seq, xs), "transformer": predict(nets["transformer"], seq, xs)}
        dpub = X[:, names.index("d_pub")]
        g24 = X[:, names.index("gain_ndvi_2024")]; g25 = X[:, names.index("gain_ndvi_2025")]
        ok = B["joint"] & ~B["water"]
        flags = {"M1": probs["M1"] > 0.5, "tempcnn": probs["tempcnn"] > 0.5, "transformer": probs["transformer"] > 0.5,
                 "B012": dpub > 0.12, "P2": (g24 > 0.08) & (g25 > 0.08)}
        D = B["D"]; T = B["tgt"]
        per_box[cid] = {"target_share_D": round(float(T[D].mean()), 4), "n_D": int(D.sum())}
        for k, f in flags.items():
            f2 = f & ok
            per_box[cid][k + "_pixel"] = prf(f2, T, D)
            pf = patch_filter(f2.reshape(H, W)).ravel() & ok
            per_box[cid][k + "_patch"] = prf(pf, T, D)
            flags_all.setdefault(k, []).append((f2, pf))
        D_all.append(D); T_all.append(T)
        blocks = (np.arange(H * W) // W // 100) * 100 + (np.arange(H * W) % W) // 100
        bid_all.append(blocks + bi * 100000)
        print(cid, "M1 f1", per_box[cid]["M1_pixel"]["f1"], "tempcnn", per_box[cid]["tempcnn_pixel"]["f1"],
              "transformer", per_box[cid]["transformer_pixel"]["f1"], flush=True)
    D = np.concatenate(D_all); T = np.concatenate(T_all); bid = np.concatenate(bid_all)
    pooled = {}
    for k in flags_all:
        for variant, idx in (("pixel", 0), ("patch", 1)):
            f = np.concatenate([x[idx] for x in flags_all[k]])
            pooled[f"{k}_{variant}"] = prf(f, T, D)
    ub = np.unique(bid[D]); ids = np.searchsorted(ub, bid)
    cnt = {}
    for k in ("M1", "tempcnn", "transformer", "B012", "P2"):
        f = np.concatenate([x[0] for x in flags_all[k]]) & D
        tp = np.bincount(ids, weights=(f & T), minlength=len(ub))
        fp = np.bincount(ids, weights=(f & ~T), minlength=len(ub))
        fn = np.bincount(ids, weights=(~f & T & D), minlength=len(ub))
        cnt[k] = (tp, fp, fn)
    rng = np.random.default_rng(52)
    boot = {}
    def f1(name, s):
        tp, fp, fn = cnt[name]
        a, b, c = tp[s].sum(), fp[s].sum(), fn[s].sum()
        return 2 * a / max(2 * a + b + c, 1e-9)
    for k in ("tempcnn", "transformer", "B012", "P2"):
        d = []
        for _ in range(1000):
            s = rng.integers(0, len(ub), len(ub))
            d.append(f1(k, s) - f1("M1", s))
        d = np.array(d)
        boot[f"{k}_minus_M1_pixel_F1_ci95"] = [round(float(np.percentile(d, 2.5)), 4), round(float(np.percentile(d, 97.5)), 4)]
    res = {"boxes": per_box, "pooled": pooled, "bootstrap_1km_pixel": boot,
           "majority_accuracy_pooled": round(float(max(T[D].mean(), 1 - T[D].mean())), 4), "n_D_total": int(D.sum())}
    (OUT / "ca_scores.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({"pooled": pooled, "bootstrap": boot}, indent=1))

if __name__ == "__main__":
    main()
