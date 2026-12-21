"""T40 verdicts: join blind orthophoto labels with NDVI criteria (rules in T40_rule.md).

Usage: python -I t40_verdict.py <T40_fields_ndvi.csv> <T40_ortho_labels.csv> <T40_chip_key.json> <outdir>
"""
import csv, json, sys
from pathlib import Path
nd = {r["osm_record"]: r for r in csv.DictReader(open(sys.argv[1]))}
lab = {r["code"]: r for r in csv.DictReader(open(sys.argv[2]))}
key = json.loads(Path(sys.argv[3]).read_text()); OUT = Path(sys.argv[4])
rows = []
for code, k in sorted(key.items()):
    n, l = nd[k["osm_record"]], lab[code]
    S = n["S_summer_green_2018"] == "True"; L = n["L_less_aug_2025"] == "True"
    if l["usable_2018"] != "yes" or l["usable_2025"] != "yes" or "unclear" in (l["trees_2018"], l["trees_2025"]):
        v = "unclear"
    elif S and L and l["trees_2018"] == "no" and l["trees_2025"] == "yes":
        v = "explained"
    elif l["trees_2025"] == "no":
        v = "no orchard seen in 2025"
    elif l["trees_2018"] == "yes":
        v = "trees already in 2018"
    elif not S:
        v = "not a green summer crop in 2018"
    elif not L:
        v = "cover not lower"
    else:
        v = "unclear"
    full = v == "explained" and l["young_2025"] == "yes"
    rows.append({"code": code, "group": k["group"], **{kk: n[kk] for kk in n if kk != "group"},
                 **{f"ortho_{kk}": l[kk] for kk in l if kk != "code"}, "verdict": v, "fully_explained_young": full})
rows.sort(key=lambda r: (r["group"], -float(r["area_ha_in_box"])))
with open(OUT / "T40_field_verdicts.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
summ = {}
for r in rows:
    g = summ.setdefault(r["group"], {})
    s = g.setdefault(r["verdict"], {"fields": 0, "ha": 0.0, "young_yes": 0, "young_yes_ha": 0.0})
    s["fields"] += 1; s["ha"] = round(s["ha"] + float(r["area_ha_in_box"]), 2)
    if r["ortho_young_2025"] == "yes":
        s["young_yes"] += 1; s["young_yes_ha"] = round(s["young_yes_ha"] + float(r["area_ha_in_box"]), 2)
(OUT / "T40_summary.json").write_text(json.dumps(summ, indent=1))
print(json.dumps(summ, indent=1))
