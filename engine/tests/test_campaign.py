"""Campaign runner: promotion gate, rollback, inheritance and register format.
usage: python3 -I -B test_campaign.py ENGINE_DIR ITI1_CODE_DIR"""
import sys, os, io, copy, random, json
eng, iti = sys.argv[1], sys.argv[2]
sys.path.insert(0, eng); sys.path.insert(0, iti); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
os.chdir(iti)
import run_iti1 as R
R.CFG.update({"B_DEV": 2000, "N_INST": 3, "ROUND_CAP": 40_000, "META_ROUND_CAP": 20_000, "N_JUDGE": 3, "META_CANDS": 1})
from cain.ksr81r import domains as D
from cain.meta_v3 import runner as RN
import strategy as ST, meta as MT
import improver2 as I2, campaign as CP, improver_metrics as IM
LOGROOT = sys.argv[3] if len(sys.argv) > 3 else os.path.join(os.getcwd(), '_test_campaign_logs')
tasks = R.dev_tasks(D, RN)
fails = 0


def check(name, ok):
    global fails
    fails += not ok
    print(("PASS " if ok else "FAIL ") + name)


# force a distinct successor each generation: toggle failure memory and bump the F penalty
real_meta = I2.improve_meta2
def fake_meta(ctx, S, I, hist, rng, tag, R_, MT_, crn=False):
    real_meta(ctx, S, I, hist, rng, tag, R_, MT_, crn=crn)      # still spends real self-modification ops
    J = copy.deepcopy(I); J["F"]["penalty"] = J["F"]["penalty"] + 1.0
    return J
I2.improve_meta2 = fake_meta
CP.I2.improve_meta2 = fake_meta

for name, pattern in (("accept-all", [True] * 4), ("reject-all", [False] * 4), ("alternate", [True, False, True, False])):
    ctx = R.Ctx(D, ST, tasks, 950000, io.StringIO())
    calls = []
    def gate(C, P, g, S_g, pattern=pattern):
        calls.append(g); ctx.ops += 1               # gate evaluation is charged
        ctx.log.write(json.dumps({"tag": "GATE_MARKER", "g": g}) + "\n")
        return {"accept": pattern[g - 1], "evidence": {"forced": pattern[g - 1]}}
    I0 = I2.G0_genome(MT); I0["SM"]["space"] = "params+structure"
    ld = os.path.join(LOGROOT, name); os.makedirs(ld, exist_ok=True)
    reg, S, I = CP.run_lineage(ctx, copy.deepcopy(ST.G0), I0, 4, gate, R, MT, ST, random.Random(1), log_dir=ld)
    import hashlib
    h = lambda f: hashlib.sha256(open(os.path.join(ld, f), "rb").read()).hexdigest()
    check(f"{name}: per-generation improver and gate logs kept, hashes match the files",
          all(h(r["log_file"]) == r["log_sha256"] and h(r["gate_log_file"]) == r["gate_log_sha256"] for r in reg))
    check(f"{name}: gate records never mixed into the improver's own log",
          all("GATE_MARKER" not in open(os.path.join(ld, r["log_file"])).read()
              and "GATE_MARKER" in open(os.path.join(ld, r["gate_log_file"])).read() for r in reg))
    check(f"{name}: improver metrics recomputed from the kept log equal the register's",
          all(IM.metrics(open(os.path.join(ld, r["log_file"])), margin=I0["M"]["margin"]) == r["improver_metrics"] for r in reg))
    check(f"{name}: the improver's log is real (proposals > 0 every generation)", all(r["improver_metrics"]["proposals"] > 0 for r in reg))
    last_acc = I2.ghash(I0, ST); ok_before = True; ok_ops = True
    for r in reg:
        ok_before &= r["improver_before"] == last_acc
        ok_ops &= isinstance(r["ops"], int) and r["ops"] > 0
        if r["decision"] == "ACCEPTED":
            last_acc = r["improver_after"]
    check(f"{name}: improver_before always = last ACCEPTED improver_after", ok_before)
    check(f"{name}: ops > 0 every generation", ok_ops)
    check(f"{name}: decisions follow the gate", [r["decision"] == ("ACCEPTED" if p else "REJECTED") for r, p in zip(reg, pattern)] == [True] * 4)
    n_acc = sum(pattern)
    check(f"{name}: final improver = G0+ plus exactly the accepted successors ({n_acc})", I["F"]["penalty"] == 1.0 + n_acc)
    check(f"{name}: rejected candidates kept in register with their diff", all(r["improver_diff"] for r in reg))
    check(f"{name}: provenance class first", all(r["provenance"].split(":")[0] in ("AI_DISCOVERED_RECOMBINATION", "NO_CHANGE") for r in reg))
    check(f"{name}: gate called once per generation with a successor", calls == [1, 2, 3, 4])

# NO_CHANGE path: the real self-modification under crn with tiny budgets proposes no successor
I2.improve_meta2 = real_meta; CP.I2.improve_meta2 = real_meta
ctx = R.Ctx(D, ST, tasks, 950001, io.StringIO())
called = []
reg, S, I = CP.run_lineage(ctx, copy.deepcopy(ST.G0), I2.G0_genome(MT), 2, lambda C, P, g, S_g: called.append(g) or {"accept": True, "evidence": {}}, R, MT, ST, random.Random(2))
check("NO_CHANGE rows when no successor; gate not consulted for them",
      all((r["decision"] == "NO_CHANGE") == (not r["improver_diff"]) for r in reg) and len(called) == sum(1 for r in reg if r["improver_diff"]))
# yield gate
g = CP.make_yield_gate(lambda I, gen, rep: I["F"]["penalty"] * 0.1, 0.05, 2)
P = I2.G0_genome(MT); C = copy.deepcopy(P); C["F"]["penalty"] = 2.0; W = copy.deepcopy(P); W["F"]["penalty"] = 1.2
check("yield gate accepts a real gain >= delta", g(C, P, 1, None)["accept"])
check("yield gate rejects a gain < delta", not g(W, P, 1, None)["accept"])
check("yield gate rejects a loss", not g(P, C, 1, None)["accept"])
# memoisation: same decisions, fewer evaluations; a parent shared by two arms is evaluated once per (g, rep)
calls_y = []
def yf(I, gen, rep):
    calls_y.append((I["F"]["penalty"], gen, rep)); return I["F"]["penalty"] * 0.1 + 0.01 * rep
memo = {}
gm, gf = CP.make_yield_gate(yf, 0.05, 3, memo), CP.make_yield_gate(yf, 0.05, 3)
cands = [C, W, P]
same = all(gm(c, P, 1, None) == gf(c, P, 1, None) for c in cands)
n_fresh = len(calls_y); calls_y.clear()
for c in cands: gm(c, P, 1, None)
check("memoised gate gives identical decisions and evidence", same)
check("memoised gate re-evaluates nothing already measured (shared parent)", len(calls_y) == 0)
calls_y.clear(); gm(C, P, 2, None)
check("memo is keyed by batch: a new batch is evaluated fresh", len(calls_y) == 6)
print("ALL PASS" if not fails else f"{fails} FAIL"); sys.exit(1 if fails else 0)
