#!/usr/bin/env python3
"""ARX (Adaptive Recursive eXperiment): adaptive capability management on the LIB-1 public substrate.

Public-substrate DEVELOPMENT code (CAIN-42 LA node, session 90ab58, 2026-12-18). This is NOT the private RSI-X engine.
Imports the frozen LIB-1 module (DSL, tasks, enumerator, compression candidates) by path, unchanged.

New mechanisms (all HUMAN_DESIGNED; what the system selects among them is recorded as automated selection):
  capability records    id, chain, provenance (world, generation, strategy), evidence, status, retirement
  gate "lib1"           LIB-1 batch gate: keep top-3 together if dev2 solves do not drop (the G0 baseline)
  gate "cost"           cost-aware: a candidate is kept only if it raises solves on dev2 PLUS an unfamiliar-task
                        probe at the same per-task budget, i.e. its benefit must exceed the search overhead it adds
  retire                leave-one-out: an ACTIVE capability whose removal does not lower probe+dev2 solves is RETIRED
  activation f          solve with plain search for f*B ops first, then library search for (1-f)*B (fallback-first)
  meta-improver         per generation, run every strategy in the menu on dev data from the current state,
                        score the resulting (library, activation) on a separate dev "meta-probe", adopt the best,
                        and charge all of it to the arm
Compute unit = LIB-1 op. Every solve in invention, gating, retirement, meta-selection and testing is charged.
"""
from __future__ import annotations

import hashlib, json, random, sys

LIB1_DIR = None
for i, a in enumerate(sys.argv):
    if a == "--lib1":
        LIB1_DIR = sys.argv[i + 1]
if LIB1_DIR:
    sys.path.insert(0, LIB1_DIR)
import lib1 as L  # noqa: E402

STRATEGIES = {   # name: (gate, retire, f)
    "S0_LIB1":            ("lib1", False, 0.0),
    "S1_COST":            ("cost", False, 0.0),
    "S2_COST_RETIRE":     ("cost", True, 0.0),
    "S3_LIB1_FALLBACK":   ("lib1", False, 0.5),
    "S4_COST_RETIRE_FB":  ("cost", True, 0.5),
}


def cap_id(chain):
    return hashlib.sha256(("+".join(chain)).encode()).hexdigest()[:12]


def task_id(t):
    """Fingerprint of a task's identity (chain, reducer, visible and hidden inputs); lets a verifier detect swapped rows."""
    return hashlib.sha256(json.dumps([t["chain"], t["red"], t["x"], t["cx"]], separators=(",", ":")).encode()).hexdigest()[:12]


def solve_act(task, lib, budget, f):
    """Fallback-first activation: plain search for floor(f*budget) ops, then library search with the rest.
    Returns (solved, ops, used_library_phase, chain)."""
    b1 = int(f * budget) if lib else budget
    if b1 > 0:
        p, o1, ok = L.solve(task, [], b1)
        if ok or not lib:
            return ok, o1, False, (p[0] if ok else None)
    else:
        o1 = 0
    p, o2, ok = L.solve(task, lib, budget - o1)
    return ok, o1 + o2, True, (p[0] if ok else None)


def batch_score(tasks, lib, budget, f, progs=None):
    s = o = 0
    for t in tasks:
        ok, ops, _, ch = solve_act(t, lib, budget, f); s += ok; o += ops
        if ok and progs is not None:
            progs.append(list(ch))
    return s, o


def improve(state, strategy, dev, dev2, probe, cfg, world, gen):
    """One improvement step from `state` (list of capability records) under `strategy`.
    Returns new state, ops spent, decision log. Never mutates `state`."""
    gate, retire, f = STRATEGIES[strategy]
    B, K = cfg["B"], cfg["K_CANDS"]
    caps = [dict(c, evidence=list(c["evidence"])) for c in state]
    active = lambda: [c["chain"] for c in caps if c["status"] == "ACTIVE"]
    ops = 0; log = []
    progs = []
    s, o = batch_score(dev, active(), B, f, progs); ops += o
    cands = [m for m in L.candidates(progs, K) if m not in active()]
    judge = dev2 + (probe if gate == "cost" else [])
    if gate == "lib1":
        new = cands[:3]
        if new:
            b0, o1 = batch_score(dev2, active(), B, 0.0); b1, o2 = batch_score(dev2, active() + new, B, 0.0)
            ops += o1 + o2; ok = b1 >= b0
            for m in new:
                log.append({"op": "promote" if ok else "reject", "cand": m, "before": b0, "after": b1})
                if ok:
                    caps.append({"id": cap_id(m), "chain": m, "born": {"world": world, "gen": gen, "strategy": strategy},
                                 "status": "ACTIVE", "evidence": [{"gen": gen, "gate": "lib1", "before": b0, "after": b1}]})
    else:
        base, o0 = batch_score(judge, active(), B, f); ops += o0
        for m in cands:
            if len(active()) >= cfg["LIB_CAP"]:
                break
            sc, o1 = batch_score(judge, active() + [m], B, f); ops += o1
            ok = sc > base
            log.append({"op": "promote" if ok else "reject", "cand": m, "before": base, "after": sc})
            if ok:
                caps.append({"id": cap_id(m), "chain": m, "born": {"world": world, "gen": gen, "strategy": strategy},
                             "status": "ACTIVE", "evidence": [{"gen": gen, "gate": "cost", "before": base, "after": sc}]})
                base = sc
    if retire and active():
        full, o0 = batch_score(dev2 + probe, active(), B, f); ops += o0
        for c in [c for c in caps if c["status"] == "ACTIVE"]:
            rest = [x for x in active() if x != c["chain"]]
            sc, o1 = batch_score(dev2 + probe, rest, B, f); ops += o1
            c["evidence"].append({"gen": gen, "loo_with": full, "loo_without": sc})
            if sc >= full:
                c["status"] = "RETIRED"; c["retired_gen"] = gen
                log.append({"op": "retire", "cand": c["chain"], "with": full, "without": sc}); full = sc
    return caps, ops, log


def meta_select(state, dev, dev2, probe, meta_probe, cfg, world, gen, menu):
    """Meta-improver: try every strategy in `menu`, score each outcome on meta_probe, adopt the best (ties -> earlier)."""
    trials = []; ops = 0
    for s in menu:
        caps, o, log = improve(state, s, dev, dev2, probe, cfg, world, gen); ops += o
        act = [c["chain"] for c in caps if c["status"] == "ACTIVE"]
        sc, o2 = batch_score(meta_probe, act, cfg["B"], STRATEGIES[s][2]); ops += o2
        trials.append({"strategy": s, "meta_probe_solved": sc, "n": len(meta_probe), "caps": caps, "log": log})
    best = max(trials, key=lambda t: t["meta_probe_solved"])
    return best["strategy"], best["caps"], best["log"], ops, [{k: v for k, v in t.items() if k != "caps"} for t in trials]


ARMS = ("BASE", "MATCHED", "LIB1", "ADAPT_FIXED", "META", "RANDOM_STRATEGY", "FRESH_META", "LIB_RANDOM",
        "META_LITE", "MATCHED_LITE")


def build(seed, cfg):
    w = L.build_world(seed, cfg)
    rng = random.Random(seed * 104729 + 7)
    unseen2 = L.sample_motifs(rng, cfg["N_MOTIFS"], exclude=w["motifs"] + w["unseen_motifs"])
    # development-side probes: never the test tasks; probe = unfamiliar-like tasks, meta_probe = mixed
    w["probe"] = L.batch(rng, w["motifs"], (3, 4), cfg["N_PROBE"], structural=True)
    w["meta_probe_motifs"] = unseen2
    w["meta_probe"] = [L.batch(rng, w["motifs"], d, cfg["N_META"] // 2) + L.batch(rng, unseen2, (3, 4), cfg["N_META"] // 2)
                       for d in cfg["DEV_DEPTHS"]]
    return w


def run_world(seed, cfg):
    w = build(seed, cfg); B = cfg["B"]
    rng = random.Random(seed * 7919 + 3)
    st = {"LIB1": [], "ADAPT_FIXED": [], "META": [], "RANDOM_STRATEGY": [], "META_LITE": []}
    strat = {"LIB1": "S0_LIB1", "ADAPT_FIXED": "S4_COST_RETIRE_FB", "META": "S0_LIB1", "RANDOM_STRATEGY": "S0_LIB1",
             "META_LITE": "S0_LIB1"}
    lite_prev = None; lite_events = []
    inv = {k: 0 for k in st}; inv["FRESH_META"] = 0
    tests = {"motif": w["test_motif"], "unseen": w["test_unseen"], "struct": w["test_struct"]}
    n_test = sum(len(v) for v in tests.values())
    rows = []
    for g, (dev, dev2, mp) in enumerate(zip(w["dev"], w["dev2"], w["meta_probe"])):
        logs = {}
        for arm in ("LIB1", "ADAPT_FIXED"):
            st[arm], o, logs[arm] = improve(st[arm], strat[arm], dev, dev2, w["probe"], cfg, seed, g); inv[arm] += o
        strat["META"], st["META"], logs["META"], o, meta_trials = meta_select(
            st["META"], dev, dev2, w["probe"], mp, cfg, seed, g, list(STRATEGIES)); inv["META"] += o
        # META_LITE: regression-triggered meta-improvement. Re-run the strategy search only at G0 or when the
        # inherited strategy's library scores lower on this generation's meta-probe than it did on the previous one;
        # otherwise reuse the inherited strategy (one improve step). Checks are charged.
        trig = g == 0
        if not trig:
            chk, o = batch_score(mp, [c["chain"] for c in st["META_LITE"] if c["status"] == "ACTIVE"], B,
                                 STRATEGIES[strat["META_LITE"]][2]); inv["META_LITE"] += o
            trig = chk / len(mp) < lite_prev
        if trig:
            strat["META_LITE"], st["META_LITE"], logs["META_LITE"], o, _ = meta_select(
                st["META_LITE"], dev, dev2, w["probe"], mp, cfg, seed, g, list(STRATEGIES))
        else:
            st["META_LITE"], o, logs["META_LITE"] = improve(st["META_LITE"], strat["META_LITE"], dev, dev2, w["probe"], cfg, seed, g)
        inv["META_LITE"] += o
        s2, o = batch_score(mp, [c["chain"] for c in st["META_LITE"] if c["status"] == "ACTIVE"], B,
                            STRATEGIES[strat["META_LITE"]][2]); inv["META_LITE"] += o
        lite_prev = s2 / len(mp); lite_events.append({"gen": g, "meta_search_triggered": bool(trig), "strategy": strat["META_LITE"]})
        strat["RANDOM_STRATEGY"] = rng.choice(list(STRATEGIES))
        st["RANDOM_STRATEGY"], o, logs["RANDOM_STRATEGY"] = improve(
            st["RANDOM_STRATEGY"], strat["RANDOM_STRATEGY"], dev, dev2, w["probe"], cfg, seed, g)
        inv["RANDOM_STRATEGY"] += o
        fs = strat["META"]  # no-inheritance control: same strategy META adopted, from an empty library
        fcaps, o, _ = improve([], fs, dev, dev2, w["probe"], cfg, seed, g)
        inv["FRESH_META"] += o
        act = lambda arm: [c["chain"] for c in st[arm] if c["status"] == "ACTIVE"]
        metaA = act("META")
        configs = {"BASE": ([], B, 0.0), "MATCHED": ([], B + inv["META"] // n_test, 0.0),
                   "LIB1": (act("LIB1"), B, 0.0), "ADAPT_FIXED": (act("ADAPT_FIXED"), B, STRATEGIES["S4_COST_RETIRE_FB"][2]),
                   "META": (metaA, B, STRATEGIES[strat["META"]][2]),
                   "RANDOM_STRATEGY": (act("RANDOM_STRATEGY"), B, STRATEGIES[strat["RANDOM_STRATEGY"]][2]),
                   "FRESH_META": ([c["chain"] for c in fcaps if c["status"] == "ACTIVE"], B, STRATEGIES[fs][2]),
                   "LIB_RANDOM": (L.random_lib(rng, metaA), B, STRATEGIES[strat["META"]][2]),
                   "META_LITE": (act("META_LITE"), B, STRATEGIES[strat["META_LITE"]][2]),
                   "MATCHED_LITE": ([], B + inv["META_LITE"] // n_test, 0.0)}
        res = {}
        for arm, (lib, bud, f) in configs.items():
            r = {}
            for split, ts in tests.items():
                r[split] = [list(map(int, solve_act(t, lib, bud, f)[:3])) + [len(t["chain"]), task_id(t)] for t in ts]
            res[arm] = {"lib": lib, "budget": bud, "f": f, "tests": r}
        rows.append({"gen": g, "strategy": dict(strat), "fresh_strategy": fs, "inv_ops_cum": dict(inv),
                     "meta_trials": meta_trials, "meta_lite_events": list(lite_events), "decision_logs": logs,
                     "capabilities": {k: v for k, v in st.items()}, "arms": res})
    return {"seed": seed, "motifs": w["motifs"], "unseen_motifs": w["unseen_motifs"], "generations": rows}


DEFAULT_CFG = dict(L.DEFAULT_CFG, N_PROBE=12, N_META=12)

if __name__ == "__main__":
    args = [a for i, a in enumerate(sys.argv[1:], 1) if a != "--lib1" and sys.argv[i - 1] != "--lib1"]
    seed = int(args[0]); cfg = dict(DEFAULT_CFG)
    if len(args) > 1:
        cfg.update(json.loads(open(args[1]).read()))
    out = run_world(seed, cfg)
    out["cfg"] = cfg
    out["code_sha256"] = hashlib.sha256(open(__file__, "rb").read()).hexdigest()
    out["lib1_sha256"] = hashlib.sha256(open(L.__file__, "rb").read()).hexdigest()
    json.dump(out, sys.stdout, separators=(",", ":"))
