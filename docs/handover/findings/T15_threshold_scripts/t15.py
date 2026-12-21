"""T15: sturdier control-pair threshold rules for alqueva_olive.

Rules (fixed before looking at their F1 or areas):
  R0 published   : smallest grid value >= p99(|control delta|), published pair 2025-08-01 -> 2025-08-21
  R1 LOBO        : same rule with one 1 km block left out, for every block; report the fold spread,
                   and the snapped median and worst-case (lowest) of the fold p99s
  R2 trim        : pool p99 after dropping outlier blocks (block control-flag share > Q3 + 3*IQR over blocks)
  R3 block-median: median over blocks of each block's own p99(|control delta|) (blocks with >= 5000 valid px)
  R4 second pair : published rule on a 2018 mirror pair: ends on the main 'before' date 2018-08-18,
                   start = orbit-037 scene, cloud < 1 %, baseline 05.xx, closest to 20 days earlier
                   -> S2A_29SNC_20180729_1_L2A -> S2A_29SNC_20180818_1_L2A
  R5 both pairs  : pooled p99 over the published and the second pair; R6 = max of the two snapped values
Supplementary sweep: all orbit-037, cloud < 1 %, 05.xx pairs ending on either main date, gap <= 25 days.
Every rule snaps to the config grid (0.05..0.40) as in cs.resolve_threshold; unsnapped p99s are reported too.
"""
import json, sys, time, csv, platform
import numpy as np
sys.path[:0] = ["/tmp/w/scripts", "/tmp/w/repo"]
import common as C
import s3_catalog as S
from pipeline.src import robustness as rb
cs = C.cs
OUT = sys.argv[1]
T0 = time.time()
cfg, res, grid, meta, arrs = C.load_all()
B = C.build(cfg, grid, arrs)
cos = C.load_cos(grid)
delta, control = B["delta"], B["control"]
valid = np.isfinite(delta)
dom = valid & cos["covered"] & ~cos["perm18"]
ref = ~cos["perm18"] & cos["perm25"]
blk = rb.block_index(delta.shape, 100)
nb = int(blk.max()) + 1
ncol = -(-delta.shape[1] // 100)
GRID = sorted(cfg.thresholds)

def snap(p):
    for t in GRID:
        if t >= p: return float(t)
    return float("nan")
def p99(d):
    c = np.abs(d[np.isfinite(d)]); return float(np.percentile(c, 99))

# ---- extra observations (second pair + sweep) ----
cache_f = C.CACHE / "extra.npz"
extra = dict(np.load(cache_f)) if cache_f.exists() else {}
def obs(iid):
    if iid == cfg.control_before_item or iid in (cfg.before_item, cfg.after_item):
        if f"{iid}|idx" in arrs: return arrs[f"{iid}|idx"], arrs[f"{iid}|valid"], arrs[f"{iid}|scl"]
    if f"{iid}|idx" not in extra:
        m = cs.item_metadata(S.get_item(iid))
        o = cs.load_observation(m, grid, cfg.index, cfg.valid_scl)
        extra[f"{iid}|idx"], extra[f"{iid}|valid"], extra[f"{iid}|scl"] = o.index, o.valid, o.scl
        np.savez(cache_f, **extra)
    return extra[f"{iid}|idx"], extra[f"{iid}|valid"], extra[f"{iid}|scl"]
def pair_delta(b, a):
    ib, vb, sb = obs(b); ia, va, sa = obs(a)
    d, j = cs.difference(ib, ia, vb, va)
    return d, j, (sb == 6) | (sa == 6)

# ---- scoring ----
def score(t):
    inc, dec = C.flags(delta, t, B["water"], B["min_px"])
    ba = C.rc.binary_agreement(inc[dom], ref[dom])
    pa = C.rc.polygon_agreement(cos["units25"], inc & dom, ref & dom, dom, min_pixels=50)
    return dict(increase_ha=round(inc.sum()/100, 2), decrease_ha=round(dec.sum()/100, 2),
                cos_precision=ba["precision"], cos_recall=ba["recall"], cos_f1=ba["f1"], cos_polygon_f1=pa["f1"])
_sc = {}
def scores_at(t):
    t = round(float(t), 4)
    if t not in _sc: _sc[t] = score(t)
    return _sc[t]

def block_profile(d, t):
    """share of a pair's raw |delta|>t flags held by each block"""
    f = np.isfinite(d) & (np.abs(np.nan_to_num(d)) > t)
    n = np.bincount(blk[f], minlength=nb)
    return n, (n / n.sum() if n.sum() else n)

rows = []
def add(rule, desc, p, pair, t=None, extra_cols=None):
    note = ""
    if t is None:
        t = snap(p)
        if not np.isfinite(t):
            t = round(p, 2); note = "p99 above every grid value (rule would raise); scored at unsnapped p99"
    r = {"rule": rule, "description": desc, "control_pair": pair, "p99_abs_delta": round(p, 4), "threshold": t, "note": note}
    r.update(scores_at(t)); r.update(extra_cols or {}); rows.append(r)

pub_pair = f"{cfg.control_before_item}->{cfg.control_after_item}"
p_pub = p99(control)
n_pub, sh_pub = block_profile(control, 0.30)
top = int(np.argmax(sh_pub))
add("R0_published", "published control_p99", p_pub, pub_pair,
    extra_cols={"top_block": top, "top_block_share": round(float(sh_pub[top]), 3)})

# R1 LOBO
cvalid = np.isfinite(control)
lobo = np.full(nb, np.nan)
for b in range(nb):
    sel = cvalid & (blk != b)
    lobo[b] = float(np.percentile(np.abs(control[sel]), 99))
lobo_t = np.array([snap(x) for x in lobo])
vals, cnt = np.unique(lobo_t, return_counts=True)
lobo_counts = {str(v): int(c) for v, c in zip(vals, cnt)}
moved = [int(b) for b in np.where(lobo_t != snap(p_pub))[0]]
add("R1a_LOBO_median", "median of the 121 leave-one-block-out p99s", float(np.median(lobo)), pub_pair,
    extra_cols={"folds_by_threshold": json.dumps(lobo_counts)})
bmin = int(np.argmin(lobo))
add("R1b_LOBO_min", "lowest leave-one-block-out p99 (most influential block removed)", float(lobo.min()), pub_pair,
    extra_cols={"top_block": bmin})

# R2 trimmed. Planned fence on block control-flag share turned out degenerate (Q3 = 0, most blocks have no
# flags, so the fence is 0 and 25 blocks drop); it is kept as R2a for the record. R2b uses an outlier
# fence on each block's own p99; R2c drops the top 5 % of blocks (6) by flagged-pixel count.
cnt_px = np.bincount(blk[cvalid], minlength=nb)
share = np.where(cnt_px > 0, n_pub / np.maximum(cnt_px, 1), 0.0)
q1, q3 = np.percentile(share, [25, 75]); fence = q3 + 3 * (q3 - q1)
out_blocks = [int(b) for b in np.where(share > fence)[0]]
def pooled_wo(blocks):
    keep = cvalid & ~np.isin(blk, blocks); return float(np.percentile(np.abs(control[keep]), 99))
add("R2a_trim_flagshare_fence", f"drop blocks with control-flag share > Q3+3*IQR (fence {fence:.4f}; degenerate)", pooled_wo(out_blocks), pub_pair,
    extra_cols={"blocks_dropped": " ".join(map(str, out_blocks))})
bp_all = np.array([float(np.percentile(np.abs(control[cvalid & (blk == b)]), 99)) if (cvalid & (blk == b)).sum() >= 5000 else np.nan for b in range(nb)])
bq1, bq3 = np.nanpercentile(bp_all, [25, 75]); bfence = bq3 + 3 * (bq3 - bq1)
out_b = [int(b) for b in np.where(bp_all > bfence)[0]]
add("R2b_trim_blockp99_fence", f"drop blocks whose own p99 > Q3+3*IQR of block p99s (fence {bfence:.4f})", pooled_wo(out_b), pub_pair,
    extra_cols={"blocks_dropped": " ".join(map(str, out_b))})
top6 = [int(b) for b in np.argsort(n_pub)[::-1][:int(np.ceil(0.05 * nb))]]
add("R2c_trim_top5pct_blocks", "drop the 5 % of blocks (7) with most control flags", pooled_wo(top6), pub_pair,
    extra_cols={"blocks_dropped": " ".join(map(str, top6))})
drop_curve = {k: pooled_wo([int(b) for b in np.argsort(n_pub)[::-1][:k]]) for k in range(0, 11)}
# R3 block-median
bp = []
for b in range(nb):
    sel = cvalid & (blk == b)
    if sel.sum() >= 5000: bp.append(float(np.percentile(np.abs(control[sel]), 99)))
bp = np.array(bp)
add("R3_block_median", f"median over {bp.size} blocks of each block's p99", float(np.median(bp)), pub_pair,
    extra_cols={"block_p99_p10_p90": f"{np.percentile(bp,10):.4f} {np.percentile(bp,90):.4f}"})

# R4 second pair
SB, SA = "S2A_29SNC_20180729_1_L2A", "S2A_29SNC_20180818_1_L2A"
c2, j2, w2 = pair_delta(SB, SA)
p2 = p99(c2)
n2, sh2 = block_profile(c2, snap(p2) if np.isfinite(snap(p2)) else round(p2, 2))
top2 = int(np.argmax(sh2))
add("R4_second_pair", "published rule on the 2018 mirror pair", p2, f"{SB}->{SA}",
    extra_cols={"top_block": top2, "top_block_share": round(float(sh2[top2]), 3), "joint_valid_px": int(j2.sum())})
# R5 / R6
both = np.concatenate([np.abs(control[cvalid]), np.abs(c2[np.isfinite(c2)])])
add("R5_both_pairs_pooled", "p99 over both control pairs pooled", float(np.percentile(both, 99)), "both")
add("R6_max_of_pairs", "larger of the two snapped thresholds", max(p_pub, p2), "both")
# LOBO on second pair (is its threshold also fragile?)
c2v = np.isfinite(c2)
lobo2 = np.array([float(np.percentile(np.abs(c2[c2v & (blk != b)]), 99)) for b in range(nb)])
lobo2_counts = {str(v): int(c) for v, c in zip(*np.unique([snap(x) for x in lobo2], return_counts=True))}

# R7: water-excluded control p99 (same SCL-6 exclusion the change flags already use)
add("R7_published_pair_no_water", "published pair, p99 over non-water pixels", float(np.percentile(np.abs(control[cvalid & ~B["cwater"]]), 99)), pub_pair)
add("R8_second_pair_no_water", "2018 mirror pair, p99 over non-water pixels", float(np.percentile(np.abs(c2[np.isfinite(c2) & ~w2]), 99)), f"{SB}->{SA}")
both_nw = np.concatenate([np.abs(control[cvalid & ~B["cwater"]]), np.abs(c2[np.isfinite(c2) & ~w2])])
add("R9_both_pairs_no_water", "both pairs pooled, non-water pixels", float(np.percentile(both_nw, 99)), "both")
wat = {"block55_water_share_2018pair": float(w2[blk == 55].mean()), "block55_water_share_pubpair": float(B["cwater"][blk == 55].mean()),
       "block23_water_share_pubpair": float(B["cwater"][blk == 23].mean())}
# block bootstrap of the p99 itself (121 blocks with replacement, 2000 reps, seed 1, 0.0005-wide histogram bins)
edges = np.arange(0, 2.0005, 0.0005)
def boot_p99(d, reps=2000, seed=1):
    ok = np.isfinite(d)
    H = np.stack([np.histogram(np.abs(d[ok & (blk == b)]), bins=edges)[0] for b in range(nb)])
    rng = np.random.default_rng(seed); idx = rng.integers(0, nb, size=(reps, nb))
    out = []
    for r in idx:
        c = np.cumsum(H[r].sum(0)); k = np.searchsorted(c, 0.99 * c[-1]); out.append(edges[k + 1])
    out = np.array(out)
    th = [snap(x) for x in out]
    return {"p2.5": float(np.percentile(out, 2.5)), "p50": float(np.median(out)), "p97.5": float(np.percentile(out, 97.5)),
            "replicates_by_threshold": {str(v): int(c) for v, c in zip(*np.unique(th, return_counts=True))}}
bb_pub = boot_p99(control); bb_2 = boot_p99(c2)
add("R10_block_bootstrap_median", f"median of block-bootstrap p99 (95 % {bb_pub['p2.5']:.3f}-{bb_pub['p97.5']:.3f})", bb_pub["p50"], pub_pair,
    extra_cols={"folds_by_threshold": json.dumps(bb_pub["replicates_by_threshold"])})
# reference rows: fixed thresholds
for t in GRID:
    if t in (0.2, 0.25, 0.3, 0.4):
        add(f"ref_fixed_{t}", "fixed threshold (reference row)", float("nan"), "-", t=t)

# COS classes under the raw control flags of the top blocks
r25, c25 = None, None
f25 = json.loads((C.PUB / "reference_cos2025v1.geojson").read_text())["features"]
f18 = json.loads((C.PUB / "reference_cos2018v4.geojson").read_text())["features"]
r25, c25 = C.rc.rasterize_classes(f25, C.rc.COLLECTIONS["2025"][1], grid)
r18, c18 = C.rc.rasterize_classes(f18, C.rc.COLLECTIONS["2018"][1], grid)
inv25 = {i + 1: c for i, c in enumerate(c25)}; inv25[0] = "none"
inv18 = {i + 1: c for i, c in enumerate(c18)}; inv18[0] = "none"
def cls(d, t, b, r, inv):
    f = np.isfinite(d) & (np.abs(np.nan_to_num(d)) > t) & (blk == b)
    v, n = np.unique(r[f], return_counts=True); o = np.argsort(n)[::-1][:3]
    return {str(inv.get(int(v[i]), int(v[i]))): round(float(n[i] / n.sum()), 3) for i in o}
cos_cls = {"published_pair_block23_cos2025": cls(control, 0.30, 23, r25, inv25),
           "pair2018_block55_cos2018": cls(c2, 0.40, 55, r18, inv18)}

# ---- supplementary sweep ----
sweep_pairs = [("S2B_29SNC_20180803_1_L2A", SA), ("S2A_29SNC_20180808_1_L2A", SA), (SB, SA),
               (cfg.control_before_item, cfg.control_after_item),
               ("S2A_29SNC_20250803_0_L2A", cfg.after_item), ("S2C_29SNC_20250811_0_L2A", cfg.after_item),
               ("S2A_29SNC_20250813_0_L2A", cfg.after_item)]
sweep = []
for b, a in sweep_pairs:
    d, j, w = pair_delta(b, a)
    p = p99(d); t = snap(p)
    n, sh = block_profile(d, t if np.isfinite(t) else round(p, 2))
    lb = np.array([float(np.percentile(np.abs(d[np.isfinite(d) & (blk != k)]), 99)) for k in range(nb)])
    gap = (np.datetime64(f"{a.split('_')[2][:4]}-{a.split('_')[2][4:6]}-{a.split('_')[2][6:]}") -
           np.datetime64(f"{b.split('_')[2][:4]}-{b.split('_')[2][4:6]}-{b.split('_')[2][6:]}")).astype(int)
    pw = float(np.percentile(np.abs(d[np.isfinite(d) & ~w]), 99))
    sweep.append({"pair": f"{b}->{a}", "p99_water_excluded": round(pw, 4), "threshold_water_excluded": snap(pw), "gap_days": int(gap), "joint_valid_px": int(j.sum()), "p99": round(p, 4),
                  "threshold": t, "top_block": int(np.argmax(sh)), "top_block_share": round(float(sh.max()), 3),
                  "block23_share": round(float(sh[23]), 3), "lobo_p99_min": round(float(lb.min()), 4),
                  "lobo_p99_max": round(float(lb.max()), 4),
                  "lobo_thresholds": json.dumps({str(v): int(c) for v, c in zip(*np.unique([snap(x) for x in lb], return_counts=True))})})

cols = sorted({k for r in rows for k in r}, key=lambda k: [*rows[0].keys(), *rows[-1].keys(), *[k for r in rows for k in r]].index(k))
with open(f"{OUT}/T15_threshold_rules.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); w.writerows(rows)
with open(f"{OUT}/T15_control_pair_sweep.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(sweep[0])); w.writeheader(); w.writerows(sweep)
log = {"rules": rows, "sweep": sweep, "lobo_published": {"p99_min": float(lobo.min()), "p99_max": float(lobo.max()),
       "argmin_block": bmin, "argmin_row_col": [bmin // ncol, bmin % ncol], "folds_by_threshold": lobo_counts, "blocks_that_move_threshold": moved},
       "lobo_second_pair": {"p99_min": float(lobo2.min()), "p99_max": float(lobo2.max()), "folds_by_threshold": lobo2_counts},
       "trim": {"flagshare_fence": float(fence), "flagshare_blocks_dropped": out_blocks, "block23_flagged_share_of_its_px": float(share[23]), "blockp99_fence": float(bfence), "blockp99_dropped": out_b, "top5pct_dropped": top6, "p99_after_dropping_top_k_blocks": drop_curve},
       "cos_classes_under_control_flags": cos_cls, "water": wat, "block_bootstrap_p99": {"published_pair": bb_pub, "second_pair_2018": bb_2},
       "grid": GRID, "python": platform.python_version(), "numpy": np.__version__, "runtime_s": round(time.time() - T0, 1)}
json.dump(log, open(f"{OUT}/T15_threshold_run.json", "w"), indent=1, default=float)
print(json.dumps(log, indent=1, default=float))
