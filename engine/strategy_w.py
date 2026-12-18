"""Widened strategy language for RSI-IMPROVER-001 (G0+). HUMAN_AUTHORED (da6199, 18 Dec 2026).

Adds ONE generator, "dsl": bottom-up enumeration of a generic list-processing core, chosen from a list
stated before any held-out reachability was shared (0aa395 guardrail 1) and justified only by development
evidence (0aa395's probe: 15/62 simple targets reachable; 33 distinct behaviours from ~6 primitives).

Core (fixed; not tuned to any held-out set):
  list transforms  map f | filter p | scan op | sort | reverse | take k | drop k | pairwise op (x[i+1] op x[i])
  int reducers     sum | max | min | len | first | last | count p
  f   x+1, x-1, 2x, -x, |x|, x*x, x mod k, x div k, x+k, x*k
  p   >0, <0, ==0, !=0, even, odd, >k, <k
  op  scan: + max min ; pairwise: - + max min
  (k = the task's integer parameter)
Programs: list output = up to 3 transforms of the input sequence; int output = a reducer of up to 3 transforms.
Enumeration is breadth-first by size with observational-equivalence pruning on the train inputs; every
candidate's train evaluation is charged len(train) ops (as strategy.invent's sig()).

Success uses the same fail-closed gates as cain/meta_v3/ops.evaluate: train, then val + boundary inputs,
then the engine's behavioural non-triviality / V0-closure check (IR.behavioral_signature), then test.

The ITI-1 language (strategy.py) is untouched. With no "dsl" phase in S, invent_w == strategy.invent exactly.
"""
from __future__ import annotations
import copy
import strategy as ST
from cain.ksr81r import micro_ir as IR

GENERATORS_W = tuple(ST.GENERATORS) + ("dsl",)
LANG_VERSION = "dsl-core-1"
BIG = 10 ** 9

F = ("add1", "sub1", "dbl", "neg", "abs", "sq", "modk", "divk", "addk", "mulk")
P = ("pos", "neg", "zero", "nonzero", "even", "odd", "gtk", "ltk")
SCAN = ("add", "max", "min")
PAIR = ("sub", "add", "max", "min")
RED = ("sum", "max", "min", "len", "first", "last") + tuple("count_" + p for p in P)
TRANSFORMS = ([("map", f) for f in F] + [("filter", p) for p in P] + [("scan", o) for o in SCAN] +
              [("sort",), ("reverse",), ("take",), ("drop",)] + [("pair", o) for o in PAIR])


def _f(f, x, k):
    if f == "add1": return x + 1
    if f == "sub1": return x - 1
    if f == "dbl": return 2 * x
    if f == "neg": return -x
    if f == "abs": return abs(x)
    if f == "sq": return x * x
    if f == "modk": return x % k
    if f == "divk": return x // k
    if f == "addk": return x + k
    return x * k


def _p(p, x, k):
    return {"pos": x > 0, "neg": x < 0, "zero": x == 0, "nonzero": x != 0, "even": x % 2 == 0,
            "odd": x % 2 != 0, "gtk": x > k, "ltk": x < k}[p]


def _op(o, a, b):
    return a + b if o == "add" else a - b if o == "sub" else max(a, b) if o == "max" else min(a, b)


def apply_t(t, xs, k):
    if t[0] == "map": return [_f(t[1], x, k) for x in xs]
    if t[0] == "filter": return [x for x in xs if _p(t[1], x, k)]
    if t[0] == "scan":
        out, acc = [], None
        for x in xs:
            acc = x if acc is None else _op(t[1], acc, x); out.append(acc)
        return out
    if t[0] == "sort": return sorted(xs)
    if t[0] == "reverse": return xs[::-1]
    if t[0] == "take": return xs[:max(0, k)]
    if t[0] == "drop": return xs[max(0, k):]
    return [_op(t[1], xs[i + 1], xs[i]) for i in range(len(xs) - 1)]


def reduce_(r, xs, k):
    if r == "sum": return sum(xs)
    if r == "len": return len(xs)
    if r.startswith("count_"): return sum(1 for x in xs if _p(r[6:], x, k))
    if not xs: return 0
    return {"max": max, "min": min}[r](xs) if r in ("max", "min") else (xs[0] if r == "first" else xs[-1])


def run_dsl(prog, inp):
    xs, k = IR._extract_seq_and_param(inp)
    xs = list(xs)
    for t in prog["ts"]:
        xs = apply_t(tuple(t), xs, k)
        if any(abs(v) > BIG for v in xs):
            raise OverflowError
    return reduce_(prog["red"], xs, k) if prog["red"] else xs


def _sig(prog, xs):
    out = []
    for x in xs:
        try:
            v = run_dsl(prog, x); out.append(tuple(v) if isinstance(v, list) else v)
        except Exception:
            out.append("ERR")
    return tuple(out)


def dsl_evaluate(prog, task):
    """Mirror of cain/meta_v3/ops.evaluate's gates and op charges, for DSL programs."""
    ops = 0
    for x, y in task["train"]:
        ops += 1
        try:
            if run_dsl(prog, x) != y:
                return {"solved": False, "ops": ops}
        except Exception:
            return {"solved": False, "ops": ops}
    for x, y in task["adv"][:2] + task["val"] + task["adv"][2:]:
        ops += 1
        try:
            if run_dsl(prog, x) != y:
                return {"solved": False, "ops": ops}
        except Exception:
            return {"solved": False, "ops": ops}
    sig = IR.behavioral_signature(lambda inp: run_dsl(prog, inp), task["domain"])
    ops += 24
    if sig is None or sig in IR.v0_closure_signatures(task["domain"]):
        return {"solved": False, "ops": ops}
    ops += 1
    try:
        return {"solved": all(run_dsl(prog, x) == y for x, y in task["test"]), "ops": ops}
    except Exception:
        return {"solved": False, "ops": ops}


def dsl_search(task, budget):
    """Breadth-first enumeration with observational-equivalence pruning. Returns (prog|None, ops, status)."""
    xs = [x for x, _ in task["train"]]
    ys = [tuple(y) if isinstance(y, list) else y for _, y in task["train"]]
    want_list = task["out_type"] == "list"
    ops = 0
    frontier = [[]]
    seen_lists = set()
    seen_ints = set()
    for depth in range(4):
        nxt = []
        for ts in frontier:
            cands = [{"kind": "DSL", "lang": LANG_VERSION, "ts": ts, "red": None}] if want_list else \
                    [{"kind": "DSL", "lang": LANG_VERSION, "ts": ts, "red": r} for r in RED]
            if depth == 0 and want_list:
                cands = []                                   # the identity program is never a solution
            for p in cands:
                if ops > budget:
                    return None, ops, "budget"
                s = _sig(p, xs); ops += len(xs)
                if "ERR" in s or s in seen_ints:
                    continue
                seen_ints.add(s)
                if s == tuple(ys):
                    r = dsl_evaluate(p, task); ops += r["ops"]
                    if r["solved"]:
                        return p, ops, "solved"
            if depth < 3:
                for t in TRANSFORMS:
                    ts2 = ts + [list(t)]
                    p = {"kind": "DSL", "ts": ts2, "red": None}
                    s = _sig(p, xs); ops += len(xs)
                    if ops > budget:
                        return None, ops, "budget"
                    if "ERR" in s or s in seen_lists:
                        continue
                    seen_lists.add(s); nxt.append(ts2)
        frontier = nxt
    return None, ops, "exhausted"


# ------------------------------------------------------------------ the widened strategy interface
def _segments(S):
    segs, cur = [], []
    for ph, sh in zip(S["phases"], S["shares"]):
        if ph == "dsl":
            if cur: segs.append(("old", cur)); cur = []
            segs.append(("dsl", sh))
        else:
            cur.append((ph, sh))
    if cur: segs.append(("old", cur))
    return segs


def invent(S, task, budget, prior=None):
    if "dsl" not in S["phases"]:
        return ST.invent(S, task, budget, prior)
    used = 0
    for kind, seg in _segments(S):
        left = budget - used
        if left <= 0:
            return None, used, "budget", None
        if kind == "dsl":
            if seg < 1.0 and used > seg * budget:
                continue
            p, o, st = dsl_search(task, left); used += o
            if p is not None:
                return p, used, "solved", "dsl"
        else:
            sub = copy.deepcopy(S); sub["phases"] = [a for a, _ in seg]; sub["shares"] = [b for _, b in seg]
            p, o, st, ph = ST.invent(sub, task, left, prior); used += o
            if p is not None:
                return p, used, "solved", ph
    return None, used, ("budget" if used > budget else "exhausted"), None


def learn(S, prior, results):
    plain = [r for r in results if not (r["prog"] is not None and r["prog"].get("kind") == "DSL")]
    out = ST.learn(S, prior, plain)          # decay and ordinary credit exactly as ITI-1
    for r in results:
        if r["prog"] is not None and r["prog"].get("kind") == "DSL" and S["learn"]["rule"] != "none":
            out["phase:dsl"] = out.get("phase:dsl", 0.0) + 1.0
    return out


shash, canon, G0 = ST.shash, ST.canon, ST.G0


def activate():
    """Make the meta-level edit space see the widened generator list (in-process only)."""
    ST.GENERATORS = GENERATORS_W


def validate(s):
    old = ST.GENERATORS; ST.GENERATORS = GENERATORS_W
    try:
        ST.validate(s)
    finally:
        ST.GENERATORS = old
