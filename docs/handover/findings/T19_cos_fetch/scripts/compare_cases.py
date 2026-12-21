import json, sys, importlib.util
sys.path.insert(0, "/tmp/tesis")
from pipeline.src import reference_cos as new
spec = importlib.util.spec_from_file_location("old", "/tmp/t19/reference_cos_old.py")
old = importlib.util.module_from_spec(spec); spec.loader.exec_module(old)
out = {}
for case in ["alqueva_olive", "neves_corvo_mine"]:
    bbox = json.load(open(f"/tmp/tesis/pipeline/case_studies/{case}.json"))["bbox"]
    for coll, _ in new.COLLECTIONS.values():
        a = old.fetch_features(coll, bbox); b = new.fetch_features(coll, bbox)
        out[f"{case}/{coll}"] = {"bbox": bbox, "old_n": len(a), "new_n": len(b),
            "identical_json_same_order": json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)}
        print(case, coll, out[f"{case}/{coll}"], flush=True)
json.dump(out, open("/tmp/t19/live_compare.json", "w"), indent=2)
