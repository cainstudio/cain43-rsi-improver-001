#!/usr/bin/env python3
"""Unit tests for arx.py. Run: python3 -I -B test_arx.py ARX_CODE_DIR LIB1_CODE_DIR"""
import random, sys
sys.path.insert(0, sys.argv[2]); sys.path.insert(0, sys.argv[1])
import lib1 as L
import arx as A

fails = 0
def check(n, c):
    global fails
    print(("PASS " if c else "FAIL ") + n); fails += (not c)

t = L.make_task(random.Random(9), ["inc", "dbl", "srt", "rev", "tl", "cs"], "sum")
# 1 fallback activation respects budget and returns plain-search result when lib empty
for f in (0.0, 0.5):
    ok, ops, used, _ = A.solve_act(t, [["inc", "dbl", "srt"]], 700, f)
    check(f"solve_act ops <= budget (f={f})", ops <= 700)
ok1, o1, used1, _ = A.solve_act(t, [], 700, 0.5); p, o2, ok2 = L.solve(t, [], 700)
check("empty library == plain search", (ok1, o1, used1) == (ok2, o2, False))
# 2 fallback: a shallow task is solved in the plain phase without touching the library
sh = L.make_task(random.Random(3), ["srt"], "head")
check("shallow task solved before library phase", A.solve_act(sh, [["inc", "dbl"]], 1000, 0.5)[2] is False)
# 3 small world: determinism, records, retirement keeps history, matched budget
cfg = dict(A.DEFAULT_CFG, N_DEV=4, N_DEV2=3, N_TEST=4, N_TEST_UNSEEN=2, N_TEST_STRUCT=2, N_PROBE=3, N_META=4,
           B=300, DEV_DEPTHS=[[2, 3], [3, 4]])
a, b = A.run_world(5, cfg), A.run_world(5, cfg)
check("run_world deterministic", L.sha(a) == L.sha(b))
caps = [c for g in a["generations"] for arm in g["capabilities"].values() for c in arm]
check("every capability has id/provenance/status/evidence",
      all({"id", "chain", "born", "status", "evidence"} <= set(c) for c in caps))
check("capability id = hash of chain", all(c["id"] == A.cap_id(c["chain"]) for c in caps))
retired = [c for c in caps if c["status"] == "RETIRED"]
check("retired capabilities keep evidence and retired_gen", all("retired_gen" in c and c["evidence"] for c in retired))
g = a["generations"][-1]
check("MATCHED budget >= BASE budget", g["arms"]["MATCHED"]["budget"] >= g["arms"]["BASE"]["budget"])
check("META active lib == lib used in META test arm",
      [c["chain"] for c in g["capabilities"]["META"] if c["status"] == "ACTIVE"] == g["arms"]["META"]["lib"])
check("LIB_RANDOM same size as META lib", len(g["arms"]["LIB_RANDOM"]["lib"]) == len(g["arms"]["META"]["lib"]))
# 4 dev probes never overlap test tasks
w = A.build(11, A.DEFAULT_CFG)
key = lambda t: (tuple(t["chain"]), t["red"], tuple(map(tuple, t["x"])))
test = {key(t) for s in ("test_motif", "test_unseen", "test_struct") for t in w[s]}
devside = {key(t) for t in w["probe"]} | {key(t) for b in w["meta_probe"] for t in b}
check("probes disjoint from test tasks", not (test & devside))
check("meta-probe motifs disjoint from test unseen motifs and training motifs",
      not ({tuple(m) for m in w["meta_probe_motifs"]} & {tuple(m) for m in w["unseen_motifs"] + w["motifs"]}))
print("ALL PASS" if not fails else f"{fails} FAIL"); sys.exit(1 if fails else 0)
