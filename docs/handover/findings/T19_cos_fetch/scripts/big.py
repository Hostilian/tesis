import json, sys, time
sys.path.insert(0, "/tmp/tesis")
from pipeline.src import reference_cos as new
big = [-7.928, 38.177, -7.814, 38.267]
coll = sys.argv[1]
t=time.time()
b = new.fetch_features(coll, big, timeout=60)
fids=[f["properties"]["ogc_fid"] for f in b]
r={"collection":coll,"bbox":big,"new_n":len(b),"unique_ogc_fid":len(set(fids)),"sorted":fids==sorted(fids),"seconds":round(time.time()-t,1)}
print(json.dumps(r), flush=True)
json.dump(b, open(f"/tmp/t19/big_{coll}.json","w"))
