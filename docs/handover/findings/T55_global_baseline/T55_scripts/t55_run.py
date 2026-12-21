"""T55: score the frozen M1 flags with CLC 2018 instead of COS 2018 as the exclusion (T55_rule.md).
Usage: python -I t55_run.py <sentinel-handover dir> <out dir>
"""
import json, sys
from pathlib import Path
import numpy as np
from pyproj import Transformer

HO_DIR = Path(sys.argv[1]); OUT = Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
CLC_CODES = [111,112,121,122,123,124,131,132,133,141,142,211,212,213,221,222,223,231,241,242,243,244,
             311,312,313,321,322,323,324,331,332,333,334,335,411,412,421,422,423,511,512,521,522,523]
PERM = {221, 222, 223}; WATER = {511, 512, 521, 522, 523}
colours = json.load(open(OUT / "clc_colours.json"))  # legend swatch RGBA, in CLC order (see below)
legend_rgba = [tuple(v) for v in colours.values()]
assert len(legend_rgba) == 45  # 44 classes + NODATA

def clc_grid(npz, x0, y0, shape):
    z = np.load(npz); img = z["rgba"]; bx0, by0, bx1, by1 = z["bbox"]
    H, W = shape
    yy, xx = np.mgrid[0:H, 0:W]
    X = x0 + (xx + 0.5) * 10.0; Y = y0 - (yy + 0.5) * 10.0
    tf = Transformer.from_crs(32629, 3035, always_xy=True)
    E, N = tf.transform(X, Y)
    col = np.floor((E - bx0) / 100.0).astype(int); row = np.floor((by1 - N) / 100.0).astype(int)
    inside = (col >= 0) & (col < img.shape[1]) & (row >= 0) & (row < img.shape[0])
    code = np.zeros(shape, dtype=np.int16)  # 0 = outside export / no class
    lut = {}
    for i, c in enumerate(CLC_CODES):
        lut[legend_rgba[i]] = c
    cell = img[np.clip(row, 0, img.shape[0]-1), np.clip(col, 0, img.shape[1]-1)]
    flat = cell.reshape(-1, 4)
    uniq, inv = np.unique(flat, axis=0, return_inverse=True)
    lab = np.array([lut.get(tuple(u), 0) for u in uniq], dtype=np.int16)
    code = lab[inv].reshape(shape); code[~inside] = 0
    unmatched = int(((code == 0) & inside).sum())
    return code, dict(outside_export=int((~inside).sum()), unmatched_colour_px=unmatched)

def mets(tp, fp, fn, tn):
    n = tp + fp + fn + tn
    P = tp / (tp + fp) if tp + fp else 0.0; R = tp / (tp + fn) if tp + fn else 0.0
    F1 = 2 * P * R / (P + R) if P + R else 0.0
    return dict(P=round(P, 4), R=round(R, 4), F1=round(F1, 4), OA=round((tp + tn) / n, 4),
                OA_majority=round(max(tp + fn, fp + tn) / n, 4), flagged_ha=round((tp + fp) / 100, 1),
                target_ha=round((tp + fn) / 100, 1), tp=int(tp), fp=int(fp), fn=int(fn), tn=int(tn))

def counts(flag, dom, t):
    return (int((flag & t & dom).sum()), int((flag & ~t & dom).sum()), int((~flag & t & dom).sum()), int((~flag & ~t & dom).sum()))

def boot_ci(flag, dom, t, bid, reps=1000, seed=55):
    nb = int(bid.max()) + 1
    b = {k: np.bincount(bid[m], minlength=nb).astype("int64") for k, m in
         (("tp", flag & t & dom), ("fp", flag & ~t & dom), ("fn", ~flag & t & dom))}
    ids = np.flatnonzero(sum(b.values()) > 0); rng = np.random.default_rng(seed); f = []
    for _ in range(reps):
        s = rng.choice(ids, ids.size, replace=True)
        tp, fp, fn = b["tp"][s].sum(), b["fp"][s].sum(), b["fn"][s].sum()
        f.append(2 * tp / (2 * tp + fp + fn))
    return [round(float(np.percentile(f, 2.5)), 4), round(float(np.percentile(f, 97.5)), 4)]

def blocks(shape, size):
    H, W = shape; yy, xx = np.mgrid[0:H, 0:W]
    nb = (W + size - 1) // size
    return (yy // size) * nb + (xx // size)

def run(region, flag, dom_cos, tgt, clc, dom_extra=None):
    perm = np.isin(clc, list(PERM)); water = np.isin(clc, list(WATER))
    dom_clc = dom_cos & ~perm & ~water
    bid = blocks(flag.shape, 200)
    cos = mets(*counts(flag, dom_cos, tgt)); cos["F1_95ci"] = boot_ci(flag, dom_cos, tgt, bid)
    new = mets(*counts(flag, dom_clc, tgt)); new["F1_95ci"] = boot_ci(flag, dom_clc, tgt, bid)
    removed = dom_cos & ~dom_clc
    dom = dict(
        cos_domain_px=int(dom_cos.sum()), clc_domain_px=int(dom_clc.sum()), removed_px=int(removed.sum()),
        removed_share=round(float(removed.sum() / dom_cos.sum()), 4),
        M1_flags_in_removed_ha=round(float((flag & removed).sum() / 100), 1),
        cos25_target_in_removed_ha=round(float((tgt & removed).sum() / 100), 1),
        cos25_target_in_removed_share=round(float((tgt & removed).sum() / (tgt & dom_cos).sum()), 4),
        clc_perm_in_cos_domain_px=int((perm & dom_cos).sum()), clc_water_in_cos_domain_px=int((water & dom_cos).sum()))
    d = dict(region=region, COS_arm=cos, CLC_arm=new, dF1_CLC_minus_COS=round(new["F1"] - cos["F1"], 4),
             ratio_flagged_ha_CLC_over_COS=round(new["flagged_ha"] / cos["flagged_ha"], 4), domain=dom)
    if dom_extra is not None:
        d["sensitivity_S1_full_domain"] = {}
        dd = dom_extra & ~perm & ~water
        s1 = mets(*counts(flag, dd, tgt)); s1["F1_95ci"] = boot_ci(flag, dd, tgt, bid)
        d["sensitivity_S1_full_domain"] = s1
    return d, dom_clc

def verdict(d):
    c, n = d["COS_arm"], d["CLC_arm"]
    ratio = d["ratio_flagged_ha_CLC_over_COS"]; dF = abs(n["F1"] - c["F1"])
    if dF <= 0.03 and n["P"] >= 0.90 and 0.90 <= ratio <= 1.10: return "holds"
    if dF <= 0.05 and n["P"] >= 0.85: return "partly"
    return "fails"

res = {}
# ---- box 2
Dm = np.load(HO_DIR / "T39_data/T39_alentejo_box2_masks.npz")["D"]
t38 = np.load(HO_DIR / "T38_data/T38_box2_t015_masks.npz"); tgt2 = t38["c25perm"]
flag2 = np.load(HO_DIR / "T45_data/T45_masks.npz")["box2_M1_lgbm_F1"]
clc2, meta2 = clc_grid(OUT / "clc_export_box2.npz", 554080.0, 4205740.0, Dm.shape)
d2, _ = run("box2", flag2, Dm, tgt2, clc2)
d2["clc_grid"] = meta2; d2["verdict"] = verdict(d2)
res["box2"] = d2
print("box2", json.dumps(d2, indent=1), flush=True)

# ---- window (2,977 km2), held-out only
M = np.load(HO_DIR / "T47_data/T47_masks.npz"); ML = np.load(HO_DIR / "T47_data/T47_ml_masks.npz")
HO = M["HO"]; D = M["D"]; tgtW = M["c25perm"]; flagW = ML["M1"]
assert not (HO & ~D).any(), "HO is not inside D"
clcW, metaW = clc_grid(OUT / "clc_export_window.npz", 560000.0, 4250000.0, HO.shape)
# sensitivity S1: full joint-valid domain (adds the pixels COS 2018 excluded), inner held-out areas removed
c18 = M["c18perm"]; joint = ML["joint"]; water = ML["water"]
inner = ~HO & joint & ~water & ~c18
full = joint & ~water & ~inner
cos_dom = full & ~c18
perm = np.isin(clcW, list(PERM)); wclc = np.isin(clcW, list(WATER))
clc_dom = full & ~perm & ~wclc
bidW = blocks(HO.shape, 200)
s1c = mets(*counts(flagW, cos_dom, tgtW)); s1c["F1_95ci"] = boot_ci(flagW, cos_dom, tgtW, bidW)
s1n = mets(*counts(flagW, clc_dom, tgtW)); s1n["F1_95ci"] = boot_ci(flagW, clc_dom, tgtW, bidW)
res["window_S1_full_domain"] = dict(COS_arm=s1c, CLC_arm=s1n,
    dF1_CLC_minus_COS=round(s1n["F1"] - s1c["F1"], 4),
    pixels_added_by_CLC=int((clc_dom & ~cos_dom).sum()), pixels_removed_by_CLC=int((cos_dom & ~clc_dom).sum()),
    verdict=verdict(dict(COS_arm=s1c, CLC_arm=s1n, ratio_flagged_ha_CLC_over_COS=s1n["flagged_ha"]/s1c["flagged_ha"])))
dW, _ = run("window_heldout", flagW, HO, tgtW, clcW)
dW["clc_grid"] = metaW; dW["verdict"] = verdict(dW)
res["window"] = dW
json.dump(res, open(OUT / "T55_scores.json", "w"), indent=1)
print("window", json.dumps(dW, indent=1), flush=True)
print("S1", json.dumps({k:v for k,v in res["window_S1_full_domain"].items()}, indent=1), flush=True)
