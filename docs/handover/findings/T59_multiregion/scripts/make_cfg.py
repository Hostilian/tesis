import json, ast, sys, pathlib
P = pathlib.Path("/mnt/project-files/sentinel-handover")
out = pathlib.Path("/tmp/t59/cfg"); out.mkdir(exist_ok=True)
def norm(d):
    d = dict(d)
    for k in ("bbox", "valid_scl"):
        if isinstance(d.get(k), str): d[k] = ast.literal_eval(d[k])
    if isinstance(d.get("exclude_water_from_change"), str):
        d["exclude_water_from_change"] = d["exclude_water_from_change"] == "True"
    return d
# box 2 picks from its own T45 fetch log
b2 = json.load(open(P/"T45_data/alentejo_box2_fetch.json"))
picked = {y: {"id": b2["layers"][f"ann{y}"]["item"]} for y in range(2018, 2026)}
json.dump({"picked": {str(k): v for k, v in picked.items()}}, open(out/"box2_run.json", "w"))
print("box2 config keys:", list(json.load(open(P/"T10_data/alentejo_box2.json")).keys())[:20])
for cid in ["i18j12", "i15j19", "i16j10", "i04j27"]:
    c = norm(json.load(open(P/f"T52b_neural/california/{cid}.json")))
    json.dump(c, open(out/f"ca_{cid}.json", "w"))
    json.dump(json.load(open(P/f"T52b_neural/california/{cid}_run.json")), open(out/f"ca_{cid}_run.json", "w"))
json.dump(json.load(open(P/"T10_data/alentejo_box2.json")), open(out/"box2.json", "w"))
print("ok")
