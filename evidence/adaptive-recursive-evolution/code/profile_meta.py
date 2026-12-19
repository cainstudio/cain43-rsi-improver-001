#!/usr/bin/env python3
"""ARX proxy/overhead audit (dev worlds only): where does META's compute go? Usage: profile_meta.py LIB1_DIR ARX_DIR SEED
Wraps batch_score to attribute ops to phases (scoring dev, gate judging, retirement LOO, meta-probe) per strategy,
and measures how much of META's work is duplicated across strategies (identical (tasks, lib, f) evaluations)."""
import json, sys
sys.path[:0] = [sys.argv[1], sys.argv[2]]
import lib1 as L, arx as A
seed = int(sys.argv[3]); cfg = dict(A.DEFAULT_CFG); B = cfg["B"]
w = A.build(seed, cfg)
calls = []; phase = ["?"]
orig = A.batch_score
def wrapped(tasks, lib, budget, f, progs=None):
    s, o = orig(tasks, lib, budget, f, progs)
    calls.append({"phase": phase[0], "key": (tuple(id(t) for t in tasks), tuple(map(tuple, lib)), budget, f), "ops": o})
    return s, o
A.batch_score = wrapped
state = []; out = []
for g in range(len(w["dev"])):
    dev, dev2, mp = w["dev"][g], w["dev2"][g], w["meta_probe"][g]
    per = {}
    for s in A.STRATEGIES:
        n0 = len(calls); phase[0] = s
        caps, o, log = A.improve(state, s, dev, dev2, w["probe"], cfg, seed, g)
        act = [c["chain"] for c in caps if c["status"] == "ACTIVE"]
        phase[0] = s + ":meta_probe"; sc, o2 = A.batch_score(mp, act, B, A.STRATEGIES[s][2])
        per[s] = {"improve_ops": o, "meta_probe_ops": o2, "meta_probe_solved": sc, "n_batch_calls": len(calls) - n0, "caps": caps}
    seen = {}; dup = 0; tot = 0
    for c in calls:
        tot += c["ops"]
        if c["key"] in seen: dup += c["ops"]
        seen[c["key"]] = 1
    best = max(per, key=lambda s: per[s]["meta_probe_solved"])
    state = per[best]["caps"]
    out.append({"gen": g, "chosen": best, "per_strategy": {s: {k: v for k, v in d.items() if k != "caps"} for s, d in per.items()},
                "total_ops_cum": tot, "duplicate_ops_cum": dup})
    calls_gen = None
json.dump({"seed": seed, "generations": out}, sys.stdout, indent=1)
