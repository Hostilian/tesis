"""T47 step 3: score P2 and C12 on pilot window W against COS 2025 new permanent crop (T47_rule.md).

Usage: python -I -W ignore t47_score.py <repo> <workdir with T47_stack.npz> <cos dir> <cos tag> <outdir>
"""
import json, sys, time
from pathlib import Path
import numpy as np
from scipy import ndimage
from shapely.geometry import shape
from shapely.ops import transform as stransform
from pyproj import Transformer
from rasterio.features import rasterize
from rasterio.transform import Affine

REPO = Path(sys.argv[1]); WORK = Path(sys.argv[2]); COSDIR = Path(sys.argv[3]); TAG = sys.argv[4]; OUT = Path(sys.argv[5]); OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(REPO / "pipeline" / "src"))
import case_study as cs  # noqa: E402

T0 = time.time()
X0, X1, Y0, Y1 = 560000.0, 609780.0, 4190220.0, 4250000.0
TR = Affine(10, 0, X0, 0, -10, Y1)
st = np.load(WORK / "T47_stack.npz")
H, W = st["ndvi2018"].shape
YEARS = list(range(2018, 2026))
ndvi = {y: np.where(st[f"ndvi{y}"] == -32768, np.nan, st[f"ndvi{y}"] / 10000.0).astype("float32") for y in YEARS}
water = st["water2018"] | st["water2025"]

# --- COS rasters on W
tf = Transformer.from_crs(4326, 32629, always_xy=True).transform
def raster(col, pref, test):
    fc = json.loads((COSDIR / f"{col}_perm_water_{TAG}.geojson").read_text())
    geoms = []
    for f in fc["features"]:
        if test(f["properties"], pref):
            g = stransform(tf, shape(f["geometry"]))
            b = g.bounds
            if b[2] < X0 or b[0] > X1 or b[3] < Y0 or b[1] > Y1:
                continue
            geoms.append(g)
    if not geoms:
        return np.zeros((H, W), bool), 0
    return rasterize(((g, 1) for g in geoms), out_shape=(H, W), transform=TR, dtype="uint8").astype(bool), len(geoms)
perm = lambda p, k: p[f"{k}_n2_c"] == "22"
wat = lambda p, k: p[f"{k}_n1_c"] == "9"
c18perm, n1 = raster("cos2018v4", "cos18v4", perm)
c18water, n2 = raster("cos2018v4", "cos18v4", wat)
c25perm, n3 = raster("cos2025v1", "cos25v1", perm)
print("cos polys in W", n1, n2, n3, round(time.time() - T0, 1), flush=True)

valid = np.isfinite(ndvi[2018]) & np.isfinite(ndvi[2025])
D = valid & ~c18perm & ~c18water & ~water
yy, xx = np.mgrid[0:H, 0:W]
xs = X0 + 10 * xx + 5; ys = Y1 - 10 * yy - 5
in_alq = (xs >= 584100) & (xs <= 594240) & (ys >= 4195920) & (ys <= 4206040)
in_b2 = (xs >= 554151) & (xs <= 564096) & (ys >= 4195675) & (ys <= 4205734)
HO = D & ~in_alq & ~in_b2
del xs, ys
g = {y: ndvi[y] - ndvi[2018] for y in YEARS[1:]}
base_ok = valid & ~water

def p2(t):
    with np.errstate(invalid="ignore"):
        m = (g[2024] > t) & (g[2025] > t) & base_ok
    return cs.keep_patches_ge(m, 100)
def c12(t=0.12):
    with np.errstate(invalid="ignore"):
        m = (g[2025] > t) & base_ok
    return cs.keep_patches_ge(m, 100)

def counts(flag, dom, tgt):
    return dict(tp=int((flag & tgt & dom).sum()), fp=int((flag & ~tgt & dom).sum()),
                fn=int((~flag & tgt & dom).sum()), tn=int((~flag & ~tgt & dom).sum()))
def mets(c):
    tp, fp, fn, tn = c["tp"], c["fp"], c["fn"], c["tn"]
    P = tp / (tp + fp) if tp + fp else float("nan"); R = tp / (tp + fn) if tp + fn else float("nan")
    F = 2 * P * R / (P + R) if P + R else float("nan")
    n = tp + fp + fn + tn
    return dict(P=round(P, 4), R=round(R, 4), F1=round(F, 4), OA=round((tp + tn) / n, 4),
                OA_majority=round(max(tp + fn, fp + tn) / n, 4), kappa=round(kappa(tp, fp, fn, tn), 4),
                flagged_ha=round((tp + fp) / 100, 1), target_ha=round((tp + fn) / 100, 1), n_px=n)
def kappa(tp, fp, fn, tn):
    n = tp + fp + fn + tn; po = (tp + tn) / n
    pe = ((tp + fp) * (tp + fn) + (fn + tn) * (fp + tn)) / n / n
    return (po - pe) / (1 - pe)

# 2 km block ids
B2 = 200
bid2 = (yy // B2) * ((W + B2 - 1) // B2) + (xx // B2)
B10 = 1000
bid10 = (yy // B10) * ((W + B10 - 1) // B10) + (xx // B10)
del yy, xx
def block_counts(flag, dom, tgt, bid):
    nb = int(bid.max()) + 1
    out = {}
    for k, m in (("tp", flag & tgt), ("fp", flag & ~tgt), ("fn", ~flag & tgt), ("tn", ~flag & ~tgt)):
        out[k] = np.bincount(bid[dom & m], minlength=nb)
    return out
def boot(bc, reps=1000, seed=47):
    rng = np.random.default_rng(seed)
    tot = bc["tp"] + bc["fp"] + bc["fn"] + bc["tn"]
    ids = np.flatnonzero(tot > 0)
    f1s, Ps, Rs, OAs = [], [], [], []
    for _ in range(reps):
        s = rng.choice(ids, ids.size, replace=True)
        tp, fp, fn, tn = (bc[k][s].sum() for k in ("tp", "fp", "fn", "tn"))
        P = tp / (tp + fp); R = tp / (tp + fn)
        f1s.append(2 * P * R / (P + R)); Ps.append(P); Rs.append(R); OAs.append((tp + tn) / (tp + fp + fn + tn))
    q = lambda a: [round(float(np.nanpercentile(a, 2.5)), 4), round(float(np.nanpercentile(a, 97.5)), 4)]
    return dict(n_blocks=int(ids.size), F1=q(f1s), P=q(Ps), R=q(Rs), OA=q(OAs))

res = {"rule_sha256": cs.sha256_file(Path(__file__).resolve().parent.parent / "T47_rule.md"),
       "cos_polygons_in_W": {"c18perm": n1, "c18water": n2, "c25perm": n3},
       "domain_px": {"valid": int(valid.sum()), "D": int(D.sum()), "held_out": int(HO.sum())}}
tgt = c25perm
F_P2 = p2(0.08); F_C12 = c12()
res["scores_heldout"] = {}
for name, F in (("P2", F_P2), ("C12", F_C12)):
    c = counts(F, HO, tgt)
    res["scores_heldout"][name] = dict(mets(c), counts=c, bootstrap_2km=boot(block_counts(F, HO, tgt, bid2)))
    print(name, res["scores_heldout"][name], flush=True)
res["pre2018_perm_flag_share"] = {n: round(float((F & c18perm & valid & ~water).sum() / (c18perm & valid & ~water).sum()), 4)
                                  for n, F in (("P2", F_P2), ("C12", F_C12))}

# --- threshold curve + 10 km block CV
grid_t = [round(x, 2) for x in np.arange(0.02, 0.301, 0.02)]
bc_t = {}
for t in grid_t:
    bc_t[t] = block_counts(p2(t), HO, tgt, bid10)
curve = []
for t in grid_t:
    s = {k: int(v.sum()) for k, v in bc_t[t].items()}
    curve.append(dict(t=t, **mets(s)))
res["threshold_curve_heldout"] = curve
nb10 = int(bid10.max()) + 1
tot10 = sum(bc_t[grid_t[0]][k] for k in ("tp", "fp", "fn", "tn"))
blocks = np.flatnonzero(tot10 > 0)
rng = np.random.default_rng(47)
perm_b = rng.permutation(blocks)
fold_of = {int(b): i % 5 for i, b in enumerate(perm_b)}
cv = []
agg = dict(tp=0, fp=0, fn=0, tn=0)
for k in range(5):
    test = np.array([b for b in blocks if fold_of[int(b)] == k]); train = np.array([b for b in blocks if fold_of[int(b)] != k])
    def f1_on(t, bs):
        s = {kk: int(bc_t[t][kk][bs].sum()) for kk in ("tp", "fp", "fn", "tn")}
        return mets(s)["F1"], s
    best = max(grid_t, key=lambda t: f1_on(t, train)[0])
    f_test, s_test = f1_on(best, test)
    f_008, _ = f1_on(0.08, test)
    for kk in agg: agg[kk] += s_test[kk]
    cv.append(dict(fold=k, n_test_blocks=int(test.size), t_best_train=best, F1_test_at_best=f_test, F1_test_at_0p08=f_008))
res["block_cv_10km"] = dict(folds=cv, pooled=mets(agg))
print("cv", res["block_cv_10km"], flush=True)

# --- F1 per 10 km cell (P2)
bc = block_counts(F_P2, HO, tgt, bid10)
cells = []
for b in range(nb10):
    tp, fp, fn, tn = (int(bc[k][b]) for k in ("tp", "fp", "fn", "tn"))
    if tp + fn >= 5000:
        cells.append(dict(cell=b, row=b // ((W + B10 - 1) // B10), col=b % ((W + B10 - 1) // B10), **mets(dict(tp=tp, fp=fp, fn=fn, tn=tn))))
res["cells_10km_P2"] = cells
f1c = [c["F1"] for c in cells]
res["cells_10km_P2_summary"] = dict(n=len(cells), F1_min=min(f1c), F1_median=float(np.median(f1c)), F1_max=max(f1c))

# --- field (COS polygon / patch) level
lab_c, nc = ndimage.label(tgt & HO)  # COS new perm regions inside held-out D (contiguous)
sz = ndimage.sum(np.ones_like(lab_c), lab_c, index=np.arange(1, nc + 1))
hit = ndimage.sum(F_P2, lab_c, index=np.arange(1, nc + 1))
big = sz >= 100
lab_f, nf = ndimage.label(F_P2 & HO)
fs = ndimage.sum(np.ones_like(lab_f), lab_f, index=np.arange(1, nf + 1))
fin = ndimage.sum(tgt, lab_f, index=np.arange(1, nf + 1))
fbig = fs >= 100
res["object_level_P2"] = dict(
    cos_new_perm_regions_ge1ha=int(big.sum()),
    detected_ge50pct=int((hit[big] / sz[big] >= 0.5).sum()),
    detected_area_share=round(float(sz[big][(hit[big] / sz[big] >= 0.5)].sum() / sz[big].sum()), 4),
    flag_patches_ge1ha=int(fbig.sum()),
    patches_ge50pct_in_cos=int((fin[fbig] / fs[fbig] >= 0.5).sum()),
    note="regions = 8? no: 4-connected scipy default; held-out D only")

# --- year of establishment (P2 flags, whole W, D)
est = np.zeros((H, W), "int16")
for Y in range(2019, 2026):
    ok = F_P2.copy()
    for Z in range(Y, 2026):
        with np.errstate(invalid="ignore"):
            ok &= ~(np.isfinite(g[Z]) & (g[Z] <= 0.08))
    with np.errstate(invalid="ignore"):
        ok &= np.isfinite(g[Y]) & (g[Y] > 0.08)
    est[(est == 0) & ok] = Y
coh = []
for Y in range(2019, 2026):
    m = (est == Y) & D
    mc = m & tgt
    coh.append(dict(year=Y, ha_flagged_D=round(m.sum() / 100, 1), ha_flagged_and_cos25perm=round(mc.sum() / 100, 1),
                    median_g2025=round(float(np.nanmedian(g[2025][m])), 4) if m.any() else None,
                    median_g_by_year={str(z): round(float(np.nanmedian(g[z][m])), 4) for z in range(2019, 2026)} if m.any() else None))
res["establishment_cohorts_P2_W_D"] = coh
res["establishment_unassigned_ha"] = round(((est == 0) & F_P2 & D).sum() / 100, 1)
res["W_totals_D"] = dict(cos_new_perm_ha=round((tgt & D).sum() / 100, 1), P2_flag_ha=round((F_P2 & D).sum() / 100, 1),
                         C12_flag_ha=round((F_C12 & D).sum() / 100, 1), D_ha=round(D.sum() / 100, 1))
np.savez_compressed(OUT / "T47_masks.npz", P2=F_P2, D=D, HO=HO, c25perm=c25perm, c18perm=c18perm, est=est)
res["runtime_s"] = round(time.time() - T0, 1)
(OUT / "T47_scores.json").write_text(json.dumps(res, indent=1))
print("done", res["runtime_s"])
