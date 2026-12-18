"""reach_w.py: reach.py for the WIDENED language (G0+, dsl-core-1). Identical CLI, output and rules; the only
difference is the enumerator: the "dsl" generator runs first, then every generator of reach.py's UNION.
ENGINE_DIR must also contain, or have alongside, engine/strategy_w.py: pass it as the optional 6th argument.

Original reach.py docstring follows.

reach.py: fixed, preregistered blind reachability check (RSI-IMPROVER-001 / CAIN-IMPROVER-QUALITY-001).

Written by da6199 for the task builder (0aa395), who runs it on sealed specs that da6199 never sees.
It answers one question per task: can the CAIN strategy language reach a correct program?

Enumerator (fixed; no learning, no prior, no improver): strategy UNION = every generator of the strategy
language (strategy.GENERATORS), every init, every emit, no pruning, fixed enumeration order ("enum"). Success is strategy.invent's
own check: the program must fit train, then pass val, the engine's boundary inputs and test.

For each spec, R = 3 instances (seeds 0, 1, 2; instance tag "rsx_reach") are built by the engine.
Optional spec fields, applied here exactly as the study runner applies them:
  train_override : list of (input, output) pairs replacing the generated train pairs (val/adv/test still from fn)
  budget_scale   : multiplies BUDGET for that task
Output, one JSON line per task: {"id", "budget", "per_instance": [status...], "reachable"}
  status "solved"    : a correct program was found within the budget
  status "budget"    : budget ran out first (not reached at this budget)
  status "exhausted" : the whole search space was enumerated without a correct program
                       (unreachable at ANY budget in this language, for this instance)
  reachable = solved on at least 2 of 3 instances.

usage: python3 -I -B reach_w.py ENGINE_DIR STRATEGY_DIR SPECS_PY BUDGET [OUT_JSONL] [WIDEN_DIR]
  WIDEN_DIR    directory containing strategy_w.py (default: ../engine next to this file)
  ENGINE_DIR   directory containing the cain package (the frozen ITI-1 engine copy)
  STRATEGY_DIR directory containing strategy.py (ITI-1 frozen code)
"""
import sys, os, json, copy, importlib.util

ENGINE, STRAT, SPECS_PY, BUDGET = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
OUT = sys.argv[5] if len(sys.argv) > 5 and sys.argv[5] != "-" else None
WIDEN = sys.argv[6] if len(sys.argv) > 6 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine")
sys.path.insert(0, ENGINE); sys.path.insert(0, STRAT); sys.path.insert(0, WIDEN)
from cain.ksr81r import domains as D
import strategy as ST
import strategy_w as SW

UNION = {
    "phases": ["dsl"] + list(ST.GENERATORS), "shares": [1.0] * (len(ST.GENERATORS) + 1),
    "inits": list(ST.ALL_INITS), "emits": list(ST.ALL_EMITS),
    "prune": {"drop_const": False, "drop_identity": False},
    "order": "enum",
    "learn": {"rule": "none", "fail_penalty": 0.0, "decay": 1.0, "phase_credit": False},
}
R_SEEDS, TAG, NEED = (0, 1, 2), "rsx_reach", 2

spec = importlib.util.spec_from_file_location("reach_specs", SPECS_PY)
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
out = open(OUT, "w") if OUT else sys.stdout
SW.validate(UNION)
for s in mod.SPECS:
    D.TASKS_BY_ID[s["id"]] = s
    b = int(round(BUDGET * float(s.get("budget_scale", 1.0) or 1.0)))
    sts = []
    for sd in R_SEEDS:
        task = D.build_task_instance(s["id"], sd, TAG)
        if s.get("train_override") is not None:
            task = copy.deepcopy(task); task["train"] = [tuple(p) for p in s["train_override"]]
        p, ops, st, ph = SW.invent(UNION, task, b, None)
        sts.append(st)
    out.write(json.dumps({"id": s["id"], "budget": b, "per_instance": sts,
                          "reachable": sum(x == "solved" for x in sts) >= NEED}) + "\n")
    out.flush()
