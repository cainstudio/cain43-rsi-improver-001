#!/usr/bin/env python3
"""Unit tests for lib1.py. Run: python3 -I -B test_lib1.py CODE_DIR"""
import random, sys, time
sys.path.insert(0, sys.argv[1])
import lib1 as L

fails = 0
def check(name, cond):
    global fails
    print(("PASS " if cond else "FAIL ") + name); fails += (not cond)

rng = random.Random(1)
# 1 soundness: any solution found reproduces all visible and hidden outputs
ok = True
for _ in range(40):
    t = L.make_task(rng, L.compose(rng, L.sample_motifs(rng, 4), rng.choice((2, 3))), rng.choice(L.RED))
    p, o, s = L.solve(t, [], 3000)
    if s:
        ok &= all(L.run_prog((tuple(p[0]), p[1]), tuple(x)) == y for x, y in zip(t["x"] + t["cx"], t["y"] + t["cy"]))
check("solutions are sound on visible+hidden examples", ok)
# 2 depth-1 tasks always solved at small budget (enumerator completeness at depth 1)
t = L.make_task(random.Random(5), ["srt"], "head")
check("depth-1 task solved", L.solve(t, [], 100)[2])
# 3 a macro equal to the target chain makes a deep task cheap
ch = ["inc", "dbl", "srt", "rev", "tl", "cs"]; t = L.make_task(random.Random(9), ch, "sum")
_, o_lib, s_lib = L.solve(t, [ch[:3], ch[3:]], 4000)
check("library shortcut solves depth-6 task within budget", s_lib)
# 4 budget respected
_, o, _ = L.solve(t, [], 500); check("ops never exceed budget", o <= 500)
# 5 determinism of a whole (tiny) world
cfg = dict(L.DEFAULT_CFG, N_DEV=4, N_DEV2=3, N_TEST=4, N_TEST_UNSEEN=2, N_TEST_STRUCT=2, B=300,
           DEV_DEPTHS=[[2, 3], [3, 4]])
a, b = L.run_world(3, cfg), L.run_world(3, cfg)
check("run_world deterministic", L.sha(a) == L.sha(b))
# 6 random / fragment libraries have the same size as the inherited one
g = a["generations"][-1]["arms"]
check("matched library sizes", len(g["LIB_RANDOM"]["lib"]) == len(g["LIB_INHERIT"]["lib"]) >= len(g["FRAGMENT_CACHE"]["lib"]))
check("MATCHED budget >= BASE budget", g["MATCHED"]["budget"] >= g["BASE"]["budget"])
# 7 world splits are disjoint in task identity
w = L.build_world(11, L.DEFAULT_CFG)
key = lambda t: (tuple(t["chain"]), t["red"], tuple(map(tuple, t["x"])))
dev = {key(t) for b in w["dev"] for t in b}; tst = {key(t) for t in w["test_motif"]}
check("dev and test tasks disjoint", not (dev & tst))
check("unseen motifs disjoint from motifs", not ({tuple(m) for m in w["motifs"]} & {tuple(m) for m in w["unseen_motifs"]}))
t0 = time.time(); _, o, _ = L.solve(t, [], 20000); dt = time.time() - t0
print(f"speed: {o} ops in {dt:.2f}s = {o/dt:,.0f} ops/s")
print("ALL PASS" if not fails else f"{fails} FAIL"); sys.exit(1 if fails else 0)
