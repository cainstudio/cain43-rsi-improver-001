"""G0 equivalence: improver2 with the G0 genome must reproduce ITI-1's improve() and improve_meta() exactly
(same strategy out, same accepted edits, same op count, same per-proposal log rows) on development tasks.
usage: python3 -I -B test_g0_equivalence.py ENGINE_DIR ITI1_CODE_DIR"""
import sys, os, io, json, copy, random
eng, iti = sys.argv[1], sys.argv[2]
sys.path.insert(0, eng); sys.path.insert(0, iti); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
os.chdir(iti)
import run_iti1 as R
R.CFG.update({"B_DEV": 3000, "N_INST": 4, "ROUND_CAP": 150_000, "META_ROUND_CAP": 60_000, "N_JUDGE": 4, "META_CANDS": 2})
from cain.ksr81r import domains as D
from cain.meta_v3 import runner as RN
import strategy as ST, meta as MT
import improver2 as I2
tasks = R.dev_tasks(D, RN)
fails = 0


def check(name, a, b):
    global fails
    ok = a == b
    fails += not ok
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f": {str(a)[:200]} != {str(b)[:200]}"))


for L in (11, 12, 13):
    la, lb = io.StringIO(), io.StringIO()
    ca, cb = R.Ctx(D, ST, tasks, 990000 + L, la), R.Ctx(D, ST, tasks, 990000 + L, lb)
    M = copy.deepcopy(MT.M0); M["n_props"] = 6
    Ig = I2.G0_genome(MT); Ig["M"] = copy.deepcopy(M)
    ha, hb = {}, {}
    Sa, acc_a, ops_a = R.improve(ca, copy.deepcopy(ST.G0), M, ha, random.Random(f"t{L}"), R.CFG["ROUND_CAP"], "G1")
    Sb, acc_b, ops_b = I2.improve2(cb, copy.deepcopy(ST.G0), Ig, hb, random.Random(f"t{L}"), R.CFG["ROUND_CAP"], "G1", R, MT)
    check(f"L{L} improve strategy", ST.shash(Sa), ST.shash(Sb))
    check(f"L{L} improve accepted", json.dumps(acc_a), json.dumps(acc_b))
    check(f"L{L} improve ops", (ops_a, ca.ops), (ops_b, cb.ops))
    check(f"L{L} improve log", la.getvalue(), lb.getvalue())
    Ma = R.improve_meta(ca, Sa, M, ha, random.Random(f"m{L}"), "G1meta")
    Ib = I2.improve_meta2(cb, Sb, Ig, hb, random.Random(f"m{L}"), "G1meta", R, MT)
    check(f"L{L} meta M out", json.dumps(Ma, sort_keys=True), json.dumps(Ib["M"], sort_keys=True))
    check(f"L{L} meta ops", ca.ops, cb.ops)
print("ALL PASS" if not fails else f"{fails} FAIL")
sys.exit(1 if fails else 0)
