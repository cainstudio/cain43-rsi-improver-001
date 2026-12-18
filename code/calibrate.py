#!/usr/bin/env python3
"""DEV-ONLY calibration: M1/M2 manipulation checks on dev tasks of pilot worlds. Usage: calibrate.py CODE_DIR SEED B"""
import json, sys
sys.path.insert(0, sys.argv[1])
import lib1 as L
seed, B = int(sys.argv[2]), int(sys.argv[3])
w = L.build_world(seed, L.DEFAULT_CFG)
deep = [t for b in w["dev"] for t in b if len(t["chain"]) >= 4][:24]
m1 = sum(L.solve(t, [], B)[2] for t in deep)
m2 = sum(L.solve(t, [], 50 * B)[2] for t in deep)
by_d = {}
for t in deep:
    d = len(t["chain"]); by_d.setdefault(d, [0, 0]); by_d[d][1] += 1
    by_d[d][0] += L.solve(t, [], 50 * B)[2]
print(json.dumps({"seed": seed, "B": B, "n_deep": len(deep), "M1_base_at_B": m1 / len(deep),
                  "M2_base_at_50B": m2 / len(deep), "M2_by_depth": by_d}))
