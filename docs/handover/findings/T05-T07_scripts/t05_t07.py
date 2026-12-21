import json, time, sys, platform, numpy as np
sys.path.insert(0, "/tmp/w/scripts")
import common as C
from pipeline.src import robustness as rb
OUT = sys.argv[1]
T0 = time.time()
cfg, res, grid, meta, arrs = C.load_all()
B = C.build(cfg, grid, arrs)
cos = C.load_cos(grid)
delta, control = B["delta"], B["control"]
valid = np.isfinite(delta)
dom = valid & cos["covered"] & ~cos["perm18"]
ref = ~cos["perm18"] & cos["perm25"]
BLOCK = 100  # 1 km at 10 m
blk = rb.block_index(delta.shape, BLOCK)
nb = int(blk.max()) + 1
ncol = -(-delta.shape[1] // BLOCK)
f1 = lambda tp, fp, fn: (2*tp/(2*tp+fp+fn) if (2*tp+fp+fn) else float("nan"))
def counts_per_block(pred):
    g = blk[dom]; p = pred[dom]; r = ref[dom]
    return np.stack([np.bincount(g[p & r], minlength=nb), np.bincount(g[p & ~r], minlength=nb),
                     np.bincount(g[~p & r], minlength=nb)], 1)
dom_px = np.bincount(blk[dom], minlength=nb)
present = dom_px > 0

# ---------------- T05 ----------------
t05_t = time.time()
# Variant A: published rule; threshold re-derived from control pixels outside the held-out block
cache = {}
def counts_at(t):
    t = round(float(t), 4)
    if t not in cache:
        inc, _ = C.flags(delta, t, B["water"], B["min_px"])
        cache[t] = counts_per_block(inc)
    return cache[t]
cvalid = np.isfinite(control)
thrA = np.full(nb, np.nan)
heldA = np.zeros((nb, 3), int)
for b in np.where(present)[0]:
    c_other = np.where(cvalid & (blk != b), control, np.nan)
    t, _ = C.cs.resolve_threshold(cfg.primary_threshold, cfg.thresholds, c_other)
    thrA[b] = t
    heldA[b] = counts_at(t)[b]
# Variant B: threshold tuned to maximise F1 vs COS on the other blocks (0.05..0.50 step 0.01)
grid_t = [round(x, 2) for x in np.arange(0.05, 0.5001, 0.01)]
allc = np.stack([counts_at(t) for t in grid_t])  # (T, nb, 3)
tot = allc.sum(1)
f1_all = np.array([f1(*r) for r in tot])
t_insample = grid_t[int(np.nanargmax(f1_all))]
thrB = np.full(nb, np.nan); heldB = np.zeros((nb, 3), int)
for b in np.where(present)[0]:
    other = tot - allc[:, b, :]
    fo = np.array([f1(*r) for r in other])
    k = int(np.nanargmax(fo)); thrB[b] = grid_t[k]; heldB[b] = allc[k, b]
def boot_f1(counts, reps=2000, seed=1):
    c = counts[present]; n = len(c)
    rng = np.random.default_rng(seed)
    s = c[rng.integers(0, n, size=(reps, n))].sum(1)
    v = np.array([f1(*r) for r in s])
    rec = s[:, 0] / (s[:, 0] + s[:, 2])
    return {"f1_ci95": [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))],
            "recall_ci95": [float(np.percentile(rec, 2.5)), float(np.percentile(rec, 97.5))],
            "replicates": reps, "seed": seed, "units": int(n)}
def pooled(counts):
    tp, fp, fn = counts[present].sum(0)
    return {"tp": int(tp), "fp": int(fp), "fn": int(fn), "precision": tp/(tp+fp), "recall": tp/(tp+fn), "f1": f1(tp, fp, fn)}
rows = []
for b in np.where(present)[0]:
    tp, fp, fn = heldA[b]; tpb, fpb, fnb = heldB[b]
    rows.append({"block": int(b), "row": int(b // ncol), "col": int(b % ncol), "domain_px": int(dom_px[b]),
                 "ref_pos_px": int(tp+fn), "thr_A": thrA[b], "tp_A": int(tp), "fp_A": int(fp), "fn_A": int(fn),
                 "recall_A": (tp/(tp+fn) if tp+fn else None), "f1_A": (f1(tp, fp, fn) if tp+fp+fn else None),
                 "thr_B": thrB[b], "f1_B": (f1(tpb, fpb, fnb) if tpb+fpb+fnb else None),
                 "recall_B": (tpb/(tpb+fnb) if tpb+fnb else None)})
f1s = np.array([r["f1_A"] for r in rows if r["f1_A"] is not None and r["ref_pos_px"] >= 500])
T05 = {"block_m": 1000, "block_px": BLOCK, "blocks_in_grid": nb, "blocks_with_domain_px": int(present.sum()),
       "variant_A_published_rule": {"description": "threshold = control_p99 rule re-derived from control-pair pixels outside the held-out block; held-out block scored against COS",
            "thresholds_used": sorted({float(x) for x in thrA[present]}), "pooled": pooled(heldA), "bootstrap": boot_f1(heldA)},
       "variant_B_cos_tuned": {"description": "threshold chosen on a 0.05-0.50 grid (step 0.01) to maximise F1 against COS on the other blocks, applied to the held-out block",
            "in_sample_best_threshold": t_insample, "in_sample_best_f1": float(np.nanmax(f1_all)),
            "thresholds_used": {str(k): int(v) for k, v in zip(*np.unique(thrB[present], return_counts=True))},
            "pooled": pooled(heldB), "bootstrap": boot_f1(heldB)},
       "per_block_f1_A_summary_blocks_ge_500_refpos_px": {"n": int(f1s.size), "median": float(np.median(f1s)), "p10": float(np.percentile(f1s, 10)), "p90": float(np.percentile(f1s, 90)), "min": float(f1s.min()), "max": float(f1s.max())},
       "published_pixel_f1": 0.5699967852347724, "runtime_s": round(time.time() - t05_t, 1)}
import csv
with open(f"{OUT}/T05_blocks.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

# ---------------- T06 ----------------
t06_t = time.time()
inc, dec = C.flags(delta, B["t"], B["water"], B["min_px"])
grid_px = np.bincount(blk.ravel(), minlength=nb)
inc_b = np.bincount(blk[inc], minlength=nb); dec_b = np.bincount(blk[dec], minlength=nb)
REPS, SEED = 2000, 1
rng = np.random.default_rng(SEED)
idx = rng.integers(0, nb, size=(REPS, nb))
inc_s = inc_b[idx].sum(1) / 100.0; dec_s = dec_b[idx].sum(1) / 100.0
px_s = grid_px[idx].sum(1)
N = int(delta.size)
inc_r = inc_s * N / px_s; dec_r = dec_s * N / px_s  # ratio form: rescaled to the full grid area
rng2 = np.random.default_rng(SEED)
inc_p = rng2.binomial(N, inc.sum() / N, REPS) / 100.0
dec_p = rng2.binomial(N, dec.sum() / N, REPS) / 100.0
pct = lambda v: {"p2.5": float(np.percentile(v, 2.5)), "p50": float(np.percentile(v, 50)), "p97.5": float(np.percentile(v, 97.5)), "width_95": float(np.percentile(v, 97.5) - np.percentile(v, 2.5))}
T06 = {"schema": "T06_bootstrap.v1", "data_status": "observation_derived_result", "case_id": "alqueva_olive",
       "threshold": B["t"], "min_patch_ha": cfg.min_patch_ha,
       "point_estimate": {"increase_ha": round(inc.sum() / 100, 2), "decrease_ha": round(dec.sum() / 100, 2)},
       "method": "Spatial block bootstrap: flags computed once on the full grid (threshold, water exclusion, >= 1 ha patch filter as in run_case_study.py); the 1012 x 1014 px grid is cut into 1 km (100 x 100 px) blocks, all blocks (edge blocks are partial) are drawn with replacement as many times as there are, and their flagged pixels summed.",
       "block_m": 1000, "blocks": nb, "replicates": REPS, "seed": SEED, "rng": "numpy.random.default_rng",
       "block_bootstrap": {"increase_ha": pct(inc_s), "decrease_ha": pct(dec_s)},
       "block_bootstrap_ratio_form": {"note": "same draws, resampled area rescaled to the full grid area (removes variation from edge-block size)", "increase_ha": pct(inc_r), "decrease_ha": pct(dec_r)},
       "pixel_bootstrap_for_comparison": {"note": "independent pixels: N grid pixels drawn with replacement, i.e. Binomial(N, share); same seed and replicate count", "increase_ha": pct(inc_p), "decrease_ha": pct(dec_p)},
       "runtime_s": round(time.time() - t06_t, 1)}

# ---------------- T07 ----------------
t07_t = time.time()
cinc, cdec = C.flags(control, B["t"], B["cwater"], B["min_px"])
cj = int(B["cjoint"].sum()); mj = int(B["joint"].sum())
cr_inc, cr_dec = C.cs.flag_changes(control, B["t"])
obs_share = (inc.sum() + dec.sum()) / mj
def permute_within_blocks(d, water, rng):
    out = d.copy(); flat = out.ravel()
    ok = (np.isfinite(d) & ~water).ravel(); bflat = blk.ravel()
    sel = np.where(ok)[0]
    order = sel[np.argsort(bflat[sel], kind="stable")]
    bounds = np.r_[0, np.cumsum(np.bincount(bflat[order], minlength=nb))]
    for i in range(nb):
        seg = order[bounds[i]:bounds[i+1]]
        if seg.size > 1: flat[seg] = flat[rng.permutation(seg)]
    return out
def perm_null(d, water, joint_n, reps=200, seed=1):
    rng = np.random.default_rng(seed); vals = []
    for _ in range(reps):
        dp = permute_within_blocks(d, water, rng)
        i, k = C.flags(dp, B["t"], water, B["min_px"])
        vals.append([(i.sum() + k.sum()) / joint_n, i.sum() / joint_n, k.sum() / joint_n])
    v = np.array(vals)
    s = lambda x: {"mean": float(x.mean()), "p95": float(np.percentile(x, 95)), "max": float(x.max())}
    return v, {"replicates": reps, "seed": seed, "flagged_share": s(v[:, 0]), "increase_share": s(v[:, 1]), "decrease_share": s(v[:, 2])}
vm, perm_main = perm_null(delta, B["water"], mj)
vc, perm_ctrl = perm_null(control, B["cwater"], cj)
raw_main_share = float(((np.nan_to_num(delta) > B["t"]) & ~B["water"]).sum() + ((np.nan_to_num(delta) < -B["t"]) & ~B["water"]).sum()) / mj
T07 = {"schema": "T07_null.v1", "data_status": "observation_derived_result", "case_id": "alqueva_olive", "threshold": B["t"], "min_patch_ha": cfg.min_patch_ha,
       "observed_main_pair": {"pair": [cfg.before_item, cfg.after_item], "joint_valid_px": mj,
            "flagged_share": float(obs_share), "increase_share": float(inc.sum() / mj), "decrease_share": float(dec.sum() / mj),
            "flagged_share_before_patch_filter": raw_main_share},
       "null_1_control_pair": {"pair": [cfg.control_before_item, cfg.control_after_item], "joint_valid_px": cj,
            "flagged_share": float((cinc.sum() + cdec.sum()) / cj), "increase_share": float(cinc.sum() / cj), "decrease_share": float(cdec.sum() / cj),
            "flagged_share_before_patch_filter_incl_water": float((cr_inc.sum() + cr_dec.sum()) / cj),
            "caveat": "The threshold itself is the smallest grid value >= p99 of |control delta|, so the control pair is ~1 % flagged before the patch filter by construction. This null is not independent of the threshold rule."},
       "null_2_within_block_permutation_main_pair": {**perm_main, "description": "main-pair NDVI differences shuffled among valid non-water pixels inside each 1 km block, then the same flag (threshold, water exclusion, >= 1 ha 8-connected patches). Keeps each block's value distribution, destroys within-block spatial arrangement.",
            "permutation_p_value": float((1 + (vm[:, 0] >= obs_share).sum()) / (1 + len(vm)))},
       "null_3_within_block_permutation_control_pair": {**perm_ctrl, "description": "same permutation applied to the control-pair differences"},
       "runtime_s": round(time.time() - t07_t, 1)}

json.dump({"T05": T05, "T06": T06, "T07": T07, "python": platform.python_version(), "total_runtime_s": round(time.time() - T0, 1)},
          open(f"{OUT}/all.json", "w"), indent=1, default=float)
print(json.dumps({"T05": {k: T05[k] for k in ("variant_A_published_rule", "variant_B_cos_tuned", "per_block_f1_A_summary_blocks_ge_500_refpos_px")}, "T06": T06["block_bootstrap"], "T06px": T06["pixel_bootstrap_for_comparison"], "T06r": T06["block_bootstrap_ratio_form"], "T07": T07}, indent=1, default=float))
