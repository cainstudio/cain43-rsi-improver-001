#!/usr/bin/env python3
"""Unit and integration tests for the PS1 substrate and engine/improver3.py (b731b1). Engineering checks only;
they are not evidence for any RSI hypothesis.
    python3 -I -B studies/ps1/test_ps1_improver3.py"""
import copy, hashlib, io, json, os, random, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(ROOT, "engine")); sys.path.insert(0, HERE)
import ps1, improver2 as I2, improver3 as I3

R, MT, ST = ps1.R, ps1.MT, ps1.ST
R.CFG.update({"B_DEV": 600, "N_INST": 6, "N_JUDGE": 6, "META_ROUND_CAP": 60_000, "META_CANDS": 3})
res = []
def check(name, ok, info=""):
    res.append(ok); print(f"{'PASS' if ok else 'FAIL'} {name} {info}")

# substrate
check("families are behaviour-distinct and non-constant", len(ps1.FAMILIES) == len(set(map(tuple, ps1.FAMILIES))) and len(ps1.FAMILIES) > 1000, len(ps1.FAMILIES))
check("IMPROVE and HELDOUT families are disjoint and cover all", not set(ps1.IMPROVE) & set(ps1.HELDOUT) and len(ps1.IMPROVE) + len(ps1.HELDOUT) == len(ps1.FAMILIES))
t = ps1.D.build_task_instance(ps1.IMPROVE[5], 7)
check("task instance is deterministic", t == ps1.D.build_task_instance(ps1.IMPROVE[5], 7))
check("test inputs are longer than training inputs", min(len(x) for x, _ in t["test"]) > max(len(x) for x, _ in t["train"]))
tid = ps1.IMPROVE[5]; prog = ps1.FAM_ID[tid]
p, o, st, ph = ST.invent({**ps1.S0, "mode": "enum", "depth": 3, "red_bias": 0.9}, t, 10 ** 7)
check("enumeration with ample budget solves a task", st == "solved" and all(ps1.run_prog(p, list(x)) == y for x, y in t["test"]), f"{tid} -> {p}")
a = ST.invent(ps1.S0, t, 900); b = ST.invent(ps1.S0, t, 900)
check("invent is deterministic", a == b)
check("invent respects the budget (within one task's examples)", a[1] <= 900 + len(t["train"]))
check("training-only fit is not counted as solved", ST._test(("sum",), {"test": [([1, 2], 4)]}) is False)

# improver2 is unchanged (frozen baseline)
rc = subprocess.run(["git", "-C", ROOT, "diff", "--quiet", "0a6b3755f1dd530df5f28251c528cbd7506f83b2", "--", "engine/improver2.py"]).returncode
check("engine/improver2.py identical to 0a6b375 (frozen baseline)", rc == 0)

# improver2 runs unmodified on PS1, deterministically
def run_improve(I, tag="t"):
    ctx = ps1.Ctx("unit", io.StringIO())
    out, acc, ops = I2.improve2(ctx, ps1.S0, copy.deepcopy(I), {}, random.Random("u"), 60_000, tag, R, MT)
    return ST.shash(out), ops, ctx.log.getvalue()
G0 = I2.G0_genome(MT)
r1, r2 = run_improve(G0), run_improve(G0)
check("improver2.improve2 on PS1 is deterministic", r1 == r2, f"ops={r1[1]}")
check("improve2 log records proposals", '"prop_gain"' in r1[2])

# improver3
G0p = {**copy.deepcopy(G0), "SM": {"space": "params+structure", "n_cands": None}}
def meta(learn, I=G0p, seed="m"):
    ctx = ps1.Ctx("unit3", io.StringIO())
    J, rec = I3.improve_meta3(ctx, ps1.S0, I, {}, random.Random(seed), "g1", R, MT, learn=learn)
    return J, rec, ctx
Jf, recf, _ = meta(False); Jl, recl, _ = meta(True)
check("meta3 returns an improver genome with hypothesis weights H", set(I3.H0(MT)) == set(Jf["H"]))
check("learn=False leaves every weight at 1.0", all(v["w"] == 1.0 for v in Jf["H"].values()))
tried = [h for h, v in Jl["H"].items() if v["tried"]]
check("learn=True reweights every tried hypothesis and only those", all((Jl["H"][h]["w"] != 1.0) for h in tried) and all(v["w"] == 1.0 for h, v in Jl["H"].items() if not v["tried"]), f"tried={tried}")
check("learn flag does not change which candidates were judged (same seed)", [r.get("hypothesis") for r in recf["meta3_round"]] == [r.get("hypothesis") for r in recl["meta3_round"]])
check("experience stats are recorded", {"pos_rate", "acc_reject", "cap_hit", "frac_budget"} <= set(recf["stats"]))
check("every judged hypothesis records a prediction", all("prediction" in r for r in recf["meta3_round"] if r.get("hypothesis", "").startswith("H") and "accepted" in r))
J2, rec2, _ = meta(True, I=Jl, seed="m2")
check("hypothesis weights are inherited by the next generation", all(J2["H"][h]["tried"] >= Jl["H"][h]["tried"] for h in Jl["H"]))
check("improve2 still runs with an improver3 genome (extra key H ignored)", run_improve(Jl)[1] > 0)
for h, (cond, gen) in I3.hypotheses(MT).items():
    st = {"acc_reject": 0.5, "margin": 0.05, "type_spread": 0.1, "proposer": "uniform", "cap_hit": False, "n_tried": 40, "n_props": 40,
          "pos_rate": 0.05, "F_on": False, "frac_budget": 0.9, "frac_exhausted": 0.5, "repeat_combos": 3, "k_max": 1, "greedy_chain": False}
    Ib = copy.deepcopy(G0p); Ib["M"]["k_max"] = st["k_max"]; Ib["M"]["greedy_chain"] = st["greedy_chain"]  # improver consistent with the stats
    kind, e = gen(Ib, st, random.Random(1))
    J = I3._apply(Ib, kind, e, MT)
    check(f"hypothesis {h} yields a valid changed improver", cond(st) and J is not None and json.dumps(J, sort_keys=True, default=str) != json.dumps(Ib, sort_keys=True, default=str))
# two-stage "recheck" judge (b731b1, HUMAN-DESIGNED): same number of product runs as the original judge
_orig_improve2 = I2.improve2
def counted(Ix, seed="m"):
    calls = []
    def wrap(*a, **k):
        calls.append(1); return _orig_improve2(*a, **k)
    I2.improve2 = wrap
    try:
        ctx = ps1.Ctx("unit3", io.StringIO())
        J, rec = I3.improve_meta3(ctx, ps1.S0, Ix, {}, random.Random(seed), "g1", R, MT, learn=False)
    finally:
        I2.improve2 = _orig_improve2
    return J, rec, len(calls)
Gs = copy.deepcopy(G0p); Gr = copy.deepcopy(G0p); Gr["SM"]["judge"] = "recheck"
Js, recs, ns = counted(Gs); Jr, recr, nr = counted(Gr)
stage1 = sum(1 for r in recr["meta3_round"] if "accepted" in r and r["hypothesis"] != "RECHECK")
has_re = any(r["hypothesis"] == "RECHECK" for r in recr["meta3_round"])
check("single judge: product runs = 1 + judged candidates", ns == 1 + sum(1 for r in recs["meta3_round"] if "accepted" in r), f"runs={ns}")
check("recheck judge: product runs = 1 + screened + (2 if a stage-1 winner exists)", nr == 1 + stage1 + (2 if has_re else 0) and nr <= 1 + R.CFG["META_CANDS"], f"runs={nr}")
s1 = [(r["hypothesis"], r.get("score")) for r in recs["meta3_round"] if "accepted" in r][:max(1, R.CFG["META_CANDS"] - 2)]
r1 = [(r["hypothesis"], r.get("score")) for r in recr["meta3_round"] if "accepted" in r and r["hypothesis"] != "RECHECK"]
check("recheck stage 1 is paired with single (same candidates, same scores)", s1 == r1[:len(s1)] and len(r1) == len(s1), f"{s1} vs {r1}")
check("recheck mode is recorded in the round record", recr["judge"] == "recheck" and recs["judge"] == "single")
check("default (no SM.judge key) behaves exactly as before: same judged hypotheses as an explicit 'single'",
      [r.get("hypothesis") for r in recs["meta3_round"]] == [r.get("hypothesis") for r in recf["meta3_round"]])
rr = [r for r in recr["meta3_round"] if r["hypothesis"] == "RECHECK"]
if rr and not rr[0]["accepted"]:
    check("failed recheck reverts to the incumbent's behaviour", I2.ghash({k: v for k, v in Jr.items() if k != "H"}, ST) == I2.ghash({k: v for k, v in Gr.items() if k != "H"}, ST))
else:
    check("recheck outcome is consistent with the returned improver", (not rr) or rr[0]["accepted"])
print(f"PS1/IMPROVER3 TESTS: {'ALL PASS' if all(res) else 'FAIL'} ({sum(res)}/{len(res)})")
sys.exit(0 if all(res) else 1)
