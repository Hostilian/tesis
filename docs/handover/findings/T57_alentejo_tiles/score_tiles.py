"""Per-tile scoring of frozen M1 vs COS 2025 permanent crop (same definitions as alentejo_run.py aggregate)."""
import json, sys
from pathlib import Path
import numpy as np
OUT = Path(sys.argv[1]); TILES = sys.argv[2].split(","); DEST = Path(sys.argv[3]); SEED = 47

def mets(tp, fp, fn, tn):
    P = tp / (tp + fp) if tp + fp else float("nan")
    R = tp / (tp + fn) if tp + fn else float("nan")
    n = tp + fp + fn + tn; po = (tp + tn) / n
    pe = ((tp + fp) * (tp + fn) + (fn + tn) * (fp + tn)) / n / n
    return {"P": round(P, 4), "R": round(R, 4), "F1": round(2 * P * R / (P + R), 4), "OA": round(po, 4),
            "OA_majority": round(max(tp + fn, fp + tn) / n, 4), "kappa": round((po - pe) / (1 - pe), 4),
            "flagged_ha": round((tp + fp) / 100, 1), "target_ha": round((tp + fn) / 100, 1)}

res = {}
for t in TILES:
    b = json.loads((OUT / "tiles" / t / "blocks.json").read_text())
    summ = json.loads((OUT / "tiles" / t / "done.json").read_text())
    res[t] = {"runtime_s": summ["runtime_s"], "model_sha256": summ["model_sha256"], "px": summ["px"], "scores": {}}
    rng = np.random.default_rng(SEED)
    for scope in ("all", "est2023"):
        agg = {}
        for k, d in b.items():
            if k.startswith(scope + "|"):
                agg[k] = d
        allb = sorted(set().union(*[agg.get(f"{scope}|M1|{k}", {}).keys() for k in ("tp", "fp", "fn", "tn")]))
        if not allb:
            res[t]["scores"][scope] = "no scored pixels"; continue
        arr = {r: np.array([[agg.get(f"{scope}|{r}|{k}", {}).get(bl, 0) for k in ("tp", "fp", "fn", "tn")] for bl in allb])
               for r in ("M1", "P2")}
        draws = [rng.integers(0, len(allb), len(allb)) for _ in range(1000)]
        f1 = lambda c: 2 * c[0] / (2 * c[0] + c[1] + c[2])
        boot = {r: [f1(arr[r][s].sum(0)) for s in draws] for r in arr}
        diff = [a - c for a, c in zip(boot["M1"], boot["P2"])]
        q = lambda v: [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)]
        sc = {r: dict(mets(*map(int, arr[r].sum(0))), F1_95ci=q(boot[r])) for r in arr}
        sc["dF1_M1_minus_P2_95ci"] = q(diff); sc["n_blocks_2km"] = len(allb)
        res[t]["scores"][scope] = sc
DEST.mkdir(parents=True, exist_ok=True)
(DEST / "T57_alentejo_tiles_scores.json").write_text(json.dumps(res, indent=1))
print(json.dumps(res, indent=1)[:4000])
