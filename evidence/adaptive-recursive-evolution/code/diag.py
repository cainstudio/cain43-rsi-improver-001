#!/usr/bin/env python3
"""ARX Part 2: failure-mechanism diagnostics on DEV worlds (never the LIB-1 confirm seeds).
Imports the frozen LIB-1 code by path, unchanged. Usage: diag.py LIB1_CODE_DIR SEED > out.json

Tests, on unfamiliar tasks (test_unseen + test_struct of the dev world):
 D1 branching overhead: depth fully explored at budget B, plain vs with library of size L
 D2 size vs content: harm with inherited lib vs random lib of equal size vs inherited lib truncated to 1,2,4
 D3 lost-task anatomy: tasks BASE solves but LIB misses -> is the found BASE program shallower than LIB's covered depth?
 D4 redundancy: library entries observationally equal (on 30 random inputs) to a single primitive or to another entry
 D5 discovery starvation: per generation, solved dev programs -> candidates -> promoted"""
import json, random, sys
sys.path.insert(0, sys.argv[1])
import lib1 as L

seed = int(sys.argv[2]); cfg = dict(L.DEFAULT_CFG)
res = L.run_world(seed, cfg)                       # the exact LIB-1 lineage on a dev world
w = L.build_world(seed, cfg)
libE = res["generations"][-1]["lib_E"]
B = cfg["B"]; P = len(L.PRIMS)


out = {"seed": seed, "lib_E": libE, "lib_size": len(libE)}
unf = w["test_unseen"] + w["test_struct"]
rng = random.Random(seed + 99)
libs = {"none": [], "inherited": libE, "random_same_size": L.random_lib(rng, libE)}
for k in (1, 2, 4):
    if len(libE) > k:
        libs[f"inherited_first_{k}"] = libE[:k]
D2 = {}
solved_by = {}
for name, lib in libs.items():
    r = [L.solve(t, lib, B) for t in unf]
    D2[name] = {"solved": sum(x[2] for x in r), "n": len(unf), "lib_size": len(lib)}
    solved_by[name] = r
out["D2_unfamiliar_solves"] = D2
# D1 analytic + empirical breadth
out["D1_breadth"] = {name: {"branching": P + len(lib),
                            "ops_to_exhaust_depth2": (P + len(lib)) + (P + len(lib)) ** 2}
                     for name, lib in libs.items()}
# D3 anatomy of lost tasks
lost = [i for i, (a, b) in enumerate(zip(solved_by["none"], solved_by["inherited"])) if a[2] and not b[2]]
won = [i for i, (a, b) in enumerate(zip(solved_by["none"], solved_by["inherited"])) if b[2] and not a[2]]
out["D3"] = {"lost_by_library": len(lost), "gained_by_library": len(won),
             "lost_base_program_depths": [len(solved_by["none"][i][0][0]) for i in lost],
             "lost_base_ops": [solved_by["none"][i][1] for i in lost],
             "budget": B}
# D4 redundancy
probe = [L.rand_list(random.Random(seed * 31 + i)) for i in range(30)]
sig = lambda ch: tuple(L.run_chain(tuple(ch), x) for x in probe)
prim_sigs = {sig([p]): p for p in L.PRIMS}
ent = []
for i, m in enumerate(libE):
    s = sig(m)
    ent.append({"entry": m, "equals_primitive": prim_sigs.get(s),
                "duplicate_of_earlier": next((j for j in range(i) if sig(libE[j]) == s), None),
                "is_true_motif": m in w["motifs"]})
out["D4_redundancy"] = ent
# D5 starvation
out["D5"] = [{"gen": g["gen"], "dev_solved": g["dev_solved_E"], "dev_n": g["dev_n"],
              "candidates": len(g["promotion_log"]), "promoted": sum(p["promoted"] for p in g["promotion_log"])}
             for g in res["generations"]]
json.dump(out, sys.stdout)
