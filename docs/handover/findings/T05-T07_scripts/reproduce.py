import json, time, numpy as np, sys
sys.path.insert(0, "/tmp/w/scripts")
import common as C
t0 = time.time()
cfg, res, grid, meta, arrs = C.load_all()
B = C.build(cfg, grid, arrs)
inc, dec = C.flags(B["delta"], B["t"], B["water"], B["min_px"])
cos = C.load_cos(grid)
valid = np.isfinite(B["delta"])
dom = valid & cos["covered"] & ~cos["perm18"]
ref = ~cos["perm18"] & cos["perm25"]
ba = C.rc.binary_agreement(inc[dom], ref[dom])
pa = C.rc.polygon_agreement(cos["units25"], inc & dom, ref & dom, dom, min_pixels=50)
out = {"threshold": B["t"], "rule": B["rule"], "increase_area_ha": round(inc.sum()/100, 2),
       "decrease_area_ha": round(dec.sum()/100, 2), "joint_valid_main": int(B["joint"].sum()),
       "joint_valid_control": int(B["cjoint"].sum()),
       "evaluated_pixels": int((valid & cos["covered"]).sum()), "polygons": [cos["n18"], cos["n25"]],
       "pixel_level": ba, "polygon_level": pa, "runtime_s": round(time.time()-t0, 1)}
print(json.dumps(out, indent=1))
