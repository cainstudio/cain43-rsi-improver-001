"""PS1: a public solver substrate that implements the interface engine/improver2.py expects (b731b1, LA, 18 Dec 2026).

WHY: improver2 (public) talks to its solver only through ctx.D, ctx.ST, MT and R. ITI-1's implementation of those
(run_iti1, cain.meta_v3, cain.ksr81r) is private and not on the LA node. PS1 is a NEW, self-contained substitute so
that the UNMODIFIED improver2 can run. Results on PS1 are about PS1. They are NOT ITI-1 or RSI-X confirmatory results.

PROVENANCE: every primitive, edit type, meta edit and the task generator here is HUMAN_AUTHORED (Claude session b731b1,
directed by the project owner). Anything improver2's self-modification finds on PS1 is AI_DISCOVERED_RECOMBINATION of
these primitives, never autonomous invention.

Tasks: a target program = 1..3 list transforms, optionally followed by one reducer. A task instance = 4 short training
examples + 3 longer test examples. A program counts as SOLVED only if it fits the training examples AND the test
examples (a training-only fit is status "wrong"). Families = behaviourally distinct target programs; they are split by
hash into IMPROVE families (all improvement, judging and in-family evaluation) and HELDOUT families (transfer only).

Ops: one op = running one candidate program on one example. This is the budget unit (B_DEV, caps), analogous to
ITI-1's meta ops."""
from __future__ import annotations
import copy, hashlib, itertools, json, math, random

# ------------------------------------------------------------------ primitives (HUMAN_AUTHORED)
T = {
    "rev": lambda x: x[::-1], "sort": lambda x: sorted(x), "inc": lambda x: [v + 1 for v in x],
    "dbl": lambda x: [2 * v for v in x], "neg": lambda x: [-v for v in x], "evens": lambda x: [v for v in x if v % 2 == 0],
    "pos": lambda x: [v for v in x if v > 0], "drop1": lambda x: x[1:], "cumsum": lambda x: list(itertools.accumulate(x)),
    "diffs": lambda x: [b - a for a, b in zip(x, x[1:])], "sq": lambda x: [v * v for v in x],
}
RED = {"sum": sum, "len": len, "max": lambda x: max(x) if x else 0, "min": lambda x: min(x) if x else 0,
       "first": lambda x: x[0] if x else 0, "last": lambda x: x[-1] if x else 0}
PRIMS = tuple(T) + tuple(RED)


def run_prog(prog, x):
    for p in prog:
        if p in T: x = T[p](x)
        else: return RED[p](x)
    return x


def _h(s):
    return hashlib.sha256(s.encode()).hexdigest()


# ------------------------------------------------------------------ task families (D)
def _families():
    rng = random.Random("ps1-probe")
    probe = [[rng.randint(-9, 9) for _ in range(rng.randint(3, 9))] for _ in range(12)]
    seen, fams = {}, []
    for k in (1, 2, 3):
        for ts in itertools.product(tuple(T), repeat=k):
            for r in (None,) + tuple(RED):
                prog = ts + ((r,) if r else ())
                sig = json.dumps([run_prog(prog, list(p)) for p in probe])
                outs = json.loads(sig)
                if all(o == outs[0] for o in outs): continue          # constant behaviour: no task
                if sig in seen: continue                              # behaviour duplicate: keep the shortest
                seen[sig] = prog; fams.append(prog)
    return fams


FAMILIES = _families()
FAM_ID = {"-".join(p): p for p in FAMILIES}
IMPROVE = sorted(k for k in FAM_ID if int(_h("ps1-split|" + k)[:8], 16) % 10 < 6)
HELDOUT = sorted(k for k in FAM_ID if int(_h("ps1-split|" + k)[:8], 16) % 10 >= 6)


class D:
    @staticmethod
    def build_task_instance(tid, seed, split=None):
        prog = FAM_ID[tid]
        rng = random.Random(f"ps1-inst|{tid}|{seed}")
        for _ in range(50):
            tr = [[rng.randint(-9, 9) for _ in range(rng.randint(3, 6))] for _ in range(4)]
            te = [[rng.randint(-9, 9) for _ in range(rng.randint(8, 12))] for _ in range(3)]
            ytr = [run_prog(prog, list(x)) for x in tr]
            if len({json.dumps(y) for y in ytr}) > 1: break           # training outputs must not be constant
        return {"id": tid, "train": [(x, run_prog(prog, list(x))) for x in tr], "test": [(x, run_prog(prog, list(x))) for x in te]}


# ------------------------------------------------------------------ strategy (ST): a budgeted program searcher
S0 = {"w": {p: 1.0 for p in PRIMS}, "depth": 2, "mode": "sample", "prior_w": 0.0, "red_bias": 0.3, "dedup": False}


class ST:
    @staticmethod
    def shash(s):
        return _h(json.dumps(s, sort_keys=True, separators=(",", ":"), default=str))

    @staticmethod
    def _check(prog, task, ops):
        out = []
        for x, y in task["train"]:
            ops += 1
            try: v = run_prog(prog, list(x))
            except Exception: return False, ops, None
            if v != y: return False, ops, None
            out.append(v)
        return True, ops, out

    @staticmethod
    def _test(prog, task):
        return all(run_prog(prog, list(x)) == y for x, y in task["test"])

    @staticmethod
    def invent(S, task, B, prior=None):
        """-> (program or None, ops, status in solved/wrong/budget/exhausted, phase)."""
        w = dict(S["w"])
        if prior and S["prior_w"] > 0:
            tot = sum(prior.values()) or 1
            for p, c in prior.items(): w[p] = w[p] * (1.0 + S["prior_w"] * len(PRIMS) * c / tot)
        ts = [p for p in T if w[p] > 0]; rs = [p for p in RED if w[p] > 0]
        ops, seen = 0, set()

        def found(prog):
            if ST._test(prog, task): return prog, "solved"
            return None, "wrong"
        if S["mode"] == "enum":
            ts.sort(key=lambda p: -w[p]); rs.sort(key=lambda p: -w[p])
            red_first = S["red_bias"] >= 0.5
            for k in range(1, S["depth"] + 1):
                tails = ([(r,) for r in rs] + [()]) if red_first else ([()] + [(r,) for r in rs])
                for body in itertools.product(ts, repeat=k):
                    for tail in tails:
                        prog = body + tail
                        if ops >= B: return None, ops, "budget", "enum"
                        ok, ops, out = ST._check(prog, task, ops)
                        if ok:
                            p, st = found(prog)
                            if st == "solved": return p, ops, st, "enum"
            return None, ops, "exhausted", "enum"
        rng = random.Random(f"ps1-sample|{task['id']}|{task['train'][0][0]}")
        wt, wr = [w[p] for p in ts], [w[p] for p in rs]
        space = sum(len(ts) ** k * (len(rs) + 1) for k in range(1, S["depth"] + 1))
        misses = 0
        while ops < B:
            k = rng.randint(1, S["depth"])
            body = tuple(rng.choices(ts, wt, k=k)) if ts else ()
            tail = (rng.choices(rs, wr)[0],) if rs and rng.random() < S["red_bias"] else ()
            prog = body + tail
            if not prog: continue
            if S["dedup"]:
                if prog in seen:
                    misses += 1
                    if misses > 50 or len(seen) >= space: return None, ops, "exhausted", "sample"
                    continue
                seen.add(prog); misses = 0
            ok, ops, out = ST._check(prog, task, ops)
            if ok:
                p, st = found(prog)
                if st == "solved": return p, ops, st, "sample"
        return None, ops, "budget", "sample"

    @staticmethod
    def learn(S, prior, recs):
        pr = dict(prior or {})
        for r in recs:
            for p in (r.get("prog") or ()): pr[p] = pr.get(p, 0) + 1
        return pr


# ------------------------------------------------------------------ meta-strategy (MT): edits to strategies, and to M
EDIT_TYPES = ("w_up", "w_down", "depth", "mode", "prior_w", "red_bias", "dedup")
M0 = {"n_props": 40, "k_max": 2, "proposer": "uniform", "hist_temp": 1.0, "margin": 0.05, "greedy_chain": True,
      "macros": [], "macro_rate": 0.0, "invent_ops": 0}
META_KEYS = {"n_props": (20, 40, 80), "k_max": (1, 2, 3), "proposer": ("uniform", "history"), "hist_temp": (0.25, 0.5, 1.0, 2.0),
             "margin": (0.0, 0.05, 0.1), "greedy_chain": (True, False), "macro_rate": (0.0, 0.2, 0.5), "invent_ops": (0, 1, 2, 4)}


class MT:
    ST = ST
    EDIT_TYPES = EDIT_TYPES
    M0 = M0

    @staticmethod
    def random_edit(s, rng, t):
        if t in ("w_up", "w_down"): return (t, rng.choice(PRIMS))
        if t == "depth": return (t, rng.choice((-1, 1)))
        if t == "mode": return (t, rng.choice(("enum", "sample")))
        if t == "prior_w": return (t, rng.choice((0.0, 0.5, 1.0, 2.0, 4.0)))
        if t == "red_bias": return (t, rng.choice((0.1, 0.3, 0.5, 0.7, 0.9)))
        return (t,)

    @staticmethod
    def apply_edit(s, e):
        c = copy.deepcopy(s); t = e[0]
        if t == "w_up": c["w"][e[1]] = min(16.0, c["w"][e[1]] * 2.0)
        elif t == "w_down": c["w"][e[1]] = c["w"][e[1]] * 0.5 if c["w"][e[1]] > 0.126 else 0.0
        elif t == "depth":
            c["depth"] += e[1]
            if not 1 <= c["depth"] <= 4: return None
        elif t == "mode": c["mode"] = e[1]
        elif t == "prior_w": c["prior_w"] = e[1]
        elif t == "red_bias": c["red_bias"] = e[1]
        elif t == "dedup": c["dedup"] = not c["dedup"]
        else: return None
        if not any(c["w"][p] > 0 for p in T): return None
        return c

    @staticmethod
    def propose(S, M, hist, rng):
        """Proposal without diagnosis or failure memory (improver2.propose2 calls this in that case)."""
        if M.get("macros") and rng.random() < M.get("macro_rate", 0.0):
            mac = rng.choice(M["macros"]); c = MT.apply_macro(S, mac)
            if c is not None:
                mac["uses"] += 1
                return c, [("macro", mac["name"])]
        types = EDIT_TYPES
        if M["proposer"] == "history" and hist:
            means = {t: hist[t][0] / hist[t][1] for t in types if t in hist and hist[t][1] > 0}
            base = sum(means.values()) / len(means) if means else 0.0
            w = [math.exp(means.get(t, base) / max(1e-6, M["hist_temp"]) * 20.0) for t in types]
        else:
            w = [1.0] * len(types)
        k = rng.randint(1, M["k_max"]); s, edits = S, []
        for _ in range(k * 4):
            if len(edits) == k: break
            e = MT.random_edit(s, rng, rng.choices(types, w)[0]); c = MT.apply_edit(s, e)
            if c is not None and ST.shash(c) != ST.shash(s): s, edits = c, edits + [e]
        return (s, edits) if edits else None

    @staticmethod
    def apply_macro(S, mac):
        s = S
        for e in mac["edits"]:
            s = MT.apply_edit(s, tuple(e))
            if s is None: return None
        return None if ST.shash(s) == ST.shash(S) else s

    @staticmethod
    def macro_candidates(pool, rng, invent_ops):
        if not invent_ops: return []
        cnt = {}
        for edits in pool:
            if len(edits) >= 2:
                k = json.dumps(edits); cnt[k] = cnt.get(k, 0) + 1
        top = sorted(cnt, key=lambda k: (-cnt[k], k))[:invent_ops]
        return [{"name": "mac_" + _h(k)[:8], "edits": json.loads(k), "uses": 0, "gain": None} for k in top]

    @staticmethod
    def random_meta_edit(rng):
        k = rng.choice(sorted(META_KEYS)); return (k, rng.choice(META_KEYS[k]))

    @staticmethod
    def apply_meta_edit(M, e):
        if M.get(e[0]) == e[1]: return None
        c = copy.deepcopy(M); c[e[0]] = e[1]; return c


# ------------------------------------------------------------------ run config (R) and context
class R:
    CFG = {"B_DEV": 1500, "N_INST": 12, "N_JUDGE": 12, "ROUND_CAP": 400_000, "META_ROUND_CAP": 250_000, "META_CANDS": 4}

    @staticmethod
    def ST_hash(s):
        return ST.shash(s)[:16]


class Ctx:
    def __init__(self, lineage, log):
        self.L, self.ops, self.ctr, self.log, self.D, self.ST = lineage, 0, 0, log, D, ST

    def instances(self, tag, n, pool=None):
        rng = random.Random(f"ps1-ctx|{self.L}|{tag}|{self.ctr}"); self.ctr += 1
        pool = pool or IMPROVE
        return [(rng.choice(pool), rng.randrange(10 ** 9)) for _ in range(n)]
