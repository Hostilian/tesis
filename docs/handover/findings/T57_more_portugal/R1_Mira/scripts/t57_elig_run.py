import json, sys
sys.path.insert(0, "/tmp/t57")
import t57_cos as T
boxes = json.load(open("/tmp/t57/boxes.json"))
rows = []
for b in boxes:
    tr, H, W = T.utm_grid(b["bbox"])
    m = T.masks(b["cell"], tr, H, W)
    e = T.eligibility(m); e.update({"cell": b["cell"], "bbox": b["bbox"], "grid_HW": [H, W]})
    rows.append(e)
    print(b["cell"], b["bbox"], e, flush=True)
el = [r for r in rows if r["eligible_1_to_4"]]
el.sort(key=lambda r: (abs(r["perm_share_2018"] - 0.20), -r["bbox"][1], r["bbox"][0]))
json.dump({"all": rows, "ordered": el}, open("/tmp/t57/eligibility_pre.json", "w"), indent=1)
print("eligible", [r["cell"] for r in el])
