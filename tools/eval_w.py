"""eval_w.py: black-box evaluation of ONE strategy on a batch of task specs (widened language, G0+ engine).

Written by da6199 for the sealed-side gate operator (0aa395), who wraps it as split_gate's solve_fn and runs
it on sealed batches da6199 never sees. Same import setup as reach_w.py.

Semantics (identical to the engine's in-process evaluation, improver2.run_seq2 / run_iti1.Ctx.run_seq):
  * instances: one per spec (task), in SPECS order; seed = int(sha256("evalw|<batch_id>|<rep>|<task id>")[:12], 16)
    (instance tag "iti1_dev", the engine's evaluation tag), so the instances are fixed by (batch_id, rep)
  * the strategy searches each instance in order with budget BUDGET and learns after each one (online), exactly
    as the in-process evaluation does
  * CATEGORY (optional): only specs whose "category" equals it, order kept
Output, one JSON object: {"solve_rate", "n", "ops", "per_task": [{"id", "status", "ops", "solved"}],
                          "batch_id", "rep", "budget", "category", "strategy_sha256"}
usage: python3 -I -B eval_w.py ENGINE_DIR STRATEGY_DIR SPECS_PY STRATEGY_JSON BUDGET BATCH_ID REP [CATEGORY|-] [WIDEN_DIR]
  STRATEGY_JSON: a product strategy as exported by split_gate (canonical JSON)
"""
import sys, os, json, hashlib, importlib.util

ENGINE, STRAT, SPECS_PY, SJSON, BUDGET, BATCH, REP = sys.argv[1:8]
BUDGET, REP = int(BUDGET), int(REP)
CAT = sys.argv[8] if len(sys.argv) > 8 and sys.argv[8] != "-" else None
WIDEN = sys.argv[9] if len(sys.argv) > 9 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine")
sys.path.insert(0, ENGINE); sys.path.insert(0, STRAT); sys.path.insert(0, WIDEN)
from cain.ksr81r import domains as D
import strategy_w as SW
SW.activate()

TAG = "iti1_dev"


def seed_of(batch_id, rep, tid):
    return int(hashlib.sha256(f"evalw|{batch_id}|{rep}|{tid}".encode()).hexdigest()[:12], 16)


def instances(specs, batch_id, rep, category=None):
    return [(s["id"], seed_of(batch_id, rep, s["id"])) for s in specs if category is None or s.get("category") == category]


def evaluate(S, inst, B):
    """Copy of improver2.run_seq2's loop (same calls, order and op accounting)."""
    prior, per, ops, sol = None, [], 0, 0
    for tid, seed in inst:
        task = D.build_task_instance(tid, seed, TAG)
        p, o, st, ph = SW.invent(S, task, B, prior)
        prior = SW.learn(S, prior, [{"prog": p, "ops": o, "phase": ph, "budget": B}])
        sol += p is not None; ops += o
        per.append({"id": tid, "status": st, "ops": o, "solved": p is not None})
    return {"solve_rate": sol / len(inst) if inst else None, "n": len(inst), "ops": ops, "per_task": per}


if __name__ == "__main__":
    spec = importlib.util.spec_from_file_location("eval_w_specs", SPECS_PY)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    for s in mod.SPECS:
        D.TASKS_BY_ID[s["id"]] = s
    raw = open(SJSON, "rb").read()
    S = json.loads(raw)
    out = evaluate(S, instances(mod.SPECS, BATCH, REP, CAT), BUDGET)
    out.update(batch_id=BATCH, rep=REP, budget=BUDGET, category=CAT, strategy_sha256=hashlib.sha256(raw).hexdigest())
    print(json.dumps(out))
