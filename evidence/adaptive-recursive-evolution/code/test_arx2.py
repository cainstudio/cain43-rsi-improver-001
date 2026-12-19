#!/usr/bin/env python3
"""Unit tests for arx2.py. Run: python3 -I -B test_arx2.py ARX_CODE_DIR LIB1_CODE_DIR"""
import random, sys
sys.path.insert(0, sys.argv[2]); sys.path.insert(0, sys.argv[1])
import lib1 as L, arx as A, arx2 as X
fails = 0
def check(n, c):
    global fails
    print(("PASS " if c else "FAIL ") + n); fails += (not c)
rng = random.Random(1)
ths = []; th = dict(X.THETA0)
for _ in range(500):
    th = X.mutate(th, rng, rng.choice((0.25, 1.0, 4.0))); ths.append(th)
check("500 chained mutations stay inside the declared design space",
      all(X.BOUNDS[k][0] <= x[k] <= X.BOUNDS[k][1] for x in ths for k in X.BOUNDS) and all(x["f"] in X.F_GRID for x in ths))
ev = X.Evaluator(300); t = L.make_task(random.Random(4), ["inc", "dbl", "srt"], "sum")
a = ev.task(t, [], 0.0); o = ev.ops; b = ev.task(t, [], 0.0)
check("cache: repeat evaluation free and identical", a == b and ev.ops == o and ev.hits == 1)
check("evaluator charges real ops", o == A.solve_act(t, [], 300, 0.0)[1])
cfg = dict(X.DEFAULT_CFG, N_DEV=4, N_DEV2=3, N_TEST=4, N_TEST_UNSEEN=3, N_TEST_STRUCT=3, N_PROBE=3, N_META=4, B=300,
           DEV_DEPTHS=[[2, 3], [3, 4], [3, 4]], M_MUTANTS=2)
r1, r2 = X.run_world(3, cfg), X.run_world(3, cfg)
check("run_world deterministic", L.sha(r1) == L.sha(r2))
g = r1["generations"]
check("improvement ops cumulative non-decreasing", all(g[i]["improvement_ops_cum"][k] <= g[i + 1]["improvement_ops_cum"][k] for i in range(len(g) - 1) for k in g[i]["improvement_ops_cum"]))
n_test = sum(len(v) for v in g[-1]["arms"]["BASE"]["tests"].values())
check("MATCHED budget = B + GEN improvement ops / n_test", g[-1]["arms"]["MATCHED"]["budget"] == 300 + g[-1]["improvement_ops_cum"]["GEN"] // n_test)
check("sigma of GEN_FIXED_SIGMA never changes", all(x["sigma"]["GEN_FIXED_SIGMA"] == 1.0 for x in g))
caps = [c for x in g for arm in x["capabilities"].values() for c in arm]
check("capabilities carry genome provenance and origin label", all("genome" in c["born"] and c["born"]["origin"] for c in caps))
check("theta0 decisions labelled HUMAN_DESIGNED", all(c["born"]["origin"] == "HUMAN_DESIGNED_THETA0" for x in g for c in x["capabilities"]["LIB1"]))
check("GEN test lib == ACTIVE capabilities", all(x["arms"]["GEN"]["lib"] == [c["chain"] for c in x["capabilities"]["GEN"] if c["status"] == "ACTIVE"] for x in g))
print("ALL PASS" if not fails else f"{fails} FAIL"); sys.exit(1 if fails else 0)
