"""Unit tests for improver2's self-modifiable components (no engine run needed beyond imports).
usage: python3 -I -B test_components.py ENGINE_DIR ITI1_CODE_DIR"""
import sys, os, json, random, copy
eng, iti = sys.argv[1], sys.argv[2]
sys.path.insert(0, eng); sys.path.insert(0, iti); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import strategy as ST, meta as MT
import improver2 as I2
fails = 0


def check(name, ok):
    global fails
    fails += not ok
    print(("PASS " if ok else "FAIL ") + name)


G = I2.G0_genome(MT)
check("G0 has no diagnosis rules, X off, F off, SM params", G["D"]["rules"] == [] and G["X"]["band"] == 0 and not G["F"]["on"] and G["SM"]["space"] == "params")
# every structural edit type applies, produces a different genome, and never mutates its input
rng = random.Random(1); I = copy.deepcopy(G); I["SM"]["space"] = "params+structure"
seen = set()
for _ in range(400):
    e = I2.random_struct_edit(I, rng, MT); before = json.dumps(I, sort_keys=True)
    J = I2.apply_struct_edit(I, e, MT)
    if json.dumps(I, sort_keys=True) != before:
        check("input genome not mutated", False); break
    if J is not None:
        seen.add(e[0]); I = J
check("all 9 structural edit types reachable", seen == set(I2.STRUCT_EDITS))
check("self-modification can edit its own space and candidate count", {"set_sm_space", "set_sm_cands"} <= seen)
# diagnosis rules fire on the right features
D = {"rules": [["frac_budget", ">", 0.5, "remove_phase", 3.0], ["frac_solved", "<", 0.1, "toggle_init", 1.0]]}
b, fired = I2.diagnose(D, {"frac_solved": 0.05, "frac_budget": 0.9, "frac_exhausted": 0.05, "budget_use": 1.0})
check("diagnosis boosts both rules", b == {"remove_phase": 3.0, "toggle_init": 1.0} and len(fired) == 2)
b, fired = I2.diagnose(D, {"frac_solved": 0.5, "frac_budget": 0.1, "frac_exhausted": 0.4, "budget_use": 0.3})
check("diagnosis silent when no rule fires", b == {} and fired == [])
# failure memory is capped
fm = {}
for i in range(I2.CAP_F + 500):
    I2.fmem_update(fm, [(f"t{i}",)], "-", True)
check("failure memory capped", len(fm) == I2.CAP_F)
# proposal with a diagnosis boost biases edit types
S = copy.deepcopy(ST.G0); Ib = copy.deepcopy(G)
cnt = {}
r = random.Random(3)
for _ in range(300):
    p = I2.propose2(S, Ib, {}, r, MT, {"toggle_emit": 50.0}, {}, "-")
    if p: cnt[p[1][0][0]] = cnt.get(p[1][0][0], 0) + 1
check("diagnosis boost shifts proposals (toggle_emit majority)", cnt.get("toggle_emit", 0) > 150)
# failure memory suppresses repeatedly rejected types
If = copy.deepcopy(G); If["F"]["on"] = True; If["F"]["penalty"] = 8.0
fm = {f"{t}@-": (10, 10) for t in MT.EDIT_TYPES if t != "toggle_emit"}
cnt = {}; r = random.Random(4)
for _ in range(300):
    p = I2.propose2(S, If, {}, r, MT, {}, fm, "-")
    if p: cnt[p[1][0][0]] = cnt.get(p[1][0][0], 0) + 1
check("failure memory steers away from rejected types", cnt.get("toggle_emit", 0) > 150)
print("ALL PASS" if not fails else f"{fails} FAIL"); sys.exit(1 if fails else 0)
