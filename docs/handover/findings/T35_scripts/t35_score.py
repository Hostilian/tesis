"""Score the filled T35 blind sheet against the answer key.

python -I t35_score.py T35_labelling_sheet.csv T35_answer_key.csv [--out T35_scores.json]

Prints a confusion table (map stratum x interpreter label) and per-stratum
agreement. This is a purposive check sample (equal-ish counts per stratum),
NOT a probability sample of the map: do not turn these shares into area
estimates. Use T16 (Olofsson design) for areas.
"""
import argparse, csv, json, sys
CLASSES = ["increase", "decrease", "no_change", "unclear"]
ap = argparse.ArgumentParser(); ap.add_argument("sheet"); ap.add_argument("key"); ap.add_argument("--out")
a = ap.parse_args()
key = {r["unit_id"]: r for r in csv.DictReader(open(a.key))}
rows = list(csv.DictReader(open(a.sheet)))
blank = [r["unit_id"] for r in rows if r["ref_class"].strip() == ""]
if blank:
    sys.exit(f"{len(blank)} units have no ref_class (e.g. {blank[:5]}). Label every unit; use 'unclear' if you cannot tell.")
badv = [(r["unit_id"], r["ref_class"]) for r in rows if r["ref_class"].strip() not in CLASSES]
if badv:
    sys.exit(f"invalid ref_class values: {badv[:5]}; allowed {CLASSES}")
tab = {s: {c: 0 for c in CLASSES} for s in ("increase", "decrease", "no_change")}
low = {s: {c: 0 for c in CLASSES} for s in tab}
for r in rows:
    s = key[r["unit_id"]]["stratum"]; c = r["ref_class"].strip()
    tab[s][c] += 1
    if r["confidence"].strip() in ("1", "2"):
        low[s][c] += 1
out = {"confusion_all": tab, "confusion_confidence_1_2": low, "agreement": {}}
print("map stratum  | " + " | ".join(CLASSES) + " | n | agree")
for s in tab:
    n = sum(tab[s].values()); ag = tab[s][s] / n if n else float("nan")
    out["agreement"][s] = {"n": n, "agree": tab[s][s], "share": round(ag, 3)}
    print(f"{s:12s} | " + " | ".join(str(tab[s][c]) for c in CLASSES) + f" | {n} | {ag:.2f}")
if a.out:
    json.dump(out, open(a.out, "w"), indent=1)
