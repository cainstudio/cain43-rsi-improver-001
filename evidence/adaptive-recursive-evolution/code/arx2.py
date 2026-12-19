#!/usr/bin/env python3
"""ARX-2: a meta-improver that GENERATES improvement strategies (parameter vectors in a human-defined design space)
instead of picking from a fixed menu, judged by a high-resolution, cost-aware signal aligned with the confirmatory
estimand. Built from the ARX-1 audit (dev/audit/PROXY_AND_OVERHEAD_AUDIT.md): META's choice was a tie-break in 8/8
generations and 65% of its compute went to exhaustive leave-one-out retirement.

Public-substrate development code (CAIN-42 LA node, session 90ab58). NOT the private RSI-X engine.

Provenance (recorded per decision in the raw output):
  HUMAN_DESIGNED   the design space (fields of a strategy genome), the mutation operator, the judge, successive
                   halving, the step-size adaptation rule, and the initial genome theta0 (= LIB-1 behaviour)
  MACHINE_GENERATED every genome the improver evaluates beyond theta0 (random mutations of its parent), and which one
                   it adopts; also the per-lineage mutation scale sigma after adaptation (second-order parameter)
Nothing here is autonomous invention of a new mechanism type; that is not claimed.

Genome theta:
  margin   int in [-1, 2]   a candidate is kept if judge(lib + cand) >= judge(lib) + margin * unit   (unit = 1 solve)
  w_unf    float in [0, 1]  share of the gate's judge set drawn from the unfamiliar-like probe (rest: dev2)
  lam      float in [0, 1]  weight of speed in the judge: score = solves + lam * sum((B - ops)/B over solved tasks)
  f        float in {0, .25, .5, .75}  fallback-first share of the budget spent on plain search
  cap      int in [0, 12]   maximum active capabilities; when exceeded, the lowest-evidence capability is retired
  k        int in [1, 6]    candidates considered per generation
Meta step per generation: propose M mutants of theta (sigma-scaled), evaluate parent + mutants by successive halving
on the meta-probe with the same judge, charging every op; adopt the best (ties -> cheaper improvement). Second order:
sigma *= 1.5 if a mutant beat the parent, else *= 0.7 (bounded) - a human-designed adaptation rule whose effect is tested
by the ablation GEN_FIXED_SIGMA.
"""
from __future__ import annotations

import hashlib, json, math, random, sys

for i, a in enumerate(sys.argv):
    if a == "--lib1":
        sys.path.insert(0, sys.argv[i + 1])
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import lib1 as L  # noqa: E402
import arx as A   # noqa: E402  (ARX-1: solve_act, task_id, cap_id, build)

THETA0 = {"margin": 0, "w_unf": 0.0, "lam": 0.0, "f": 0.0, "cap": 12, "k": 3}   # = LIB-1 batch-gate behaviour
BOUNDS = {"margin": (-1, 2), "w_unf": (0.0, 1.0), "lam": (0.0, 1.0), "f": (0.0, 0.75), "cap": (0, 12), "k": (1, 6)}
F_GRID = (0.0, 0.25, 0.5, 0.75)


class Evaluator:
    """Charged, cached evaluation. A cache hit costs nothing (the result is already known); every miss is charged."""
    def __init__(self, B):
        self.B = B; self.cache = {}; self.ops = 0; self.hits = 0

    def task(self, t, lib, f):
        key = (A.task_id(t), tuple(map(tuple, lib)), f)
        if key not in self.cache:
            ok, ops, used, ch = A.solve_act(t, lib, self.B, f)
            self.cache[key] = (ok, ops, ch); self.ops += ops
        else:
            self.hits += 1
        return self.cache[key]

    def judge(self, tasks, lib, f, lam):
        s = 0.0
        for t in tasks:
            ok, ops, _ = self.task(t, lib, f)
            if ok:
                s += 1 + lam * (self.B - ops) / self.B
        return s


def mutate(theta, rng, sigma):
    th = dict(theta)
    for key in rng.sample(list(BOUNDS), 2):
        lo, hi = BOUNDS[key]
        if key == "f":
            i = F_GRID.index(min(F_GRID, key=lambda x: abs(x - th["f"])))
            th["f"] = F_GRID[max(0, min(3, i + rng.choice((-1, 1)) * max(1, round(sigma))))]
        elif isinstance(lo, int):
            th[key] = max(lo, min(hi, th[key] + rng.choice((-1, 1)) * max(1, round(sigma * (hi - lo) / 4))))
        else:
            th[key] = round(max(lo, min(hi, th[key] + rng.gauss(0, sigma * 0.25))), 3)
    return th


def gid(theta):
    return hashlib.sha256(json.dumps(theta, sort_keys=True).encode()).hexdigest()[:10]


def improve(state, theta, dev, dev2, probe, ev, rng, world, gen, origin):
    """One improvement step under genome theta. Returns new capability state and a decision log."""
    caps = [dict(c, evidence=list(c["evidence"])) for c in state]
    act = lambda: [c["chain"] for c in caps if c["status"] == "ACTIVE"]
    f, lam = theta["f"], theta["lam"]
    progs = [list(ch) for t in dev for ok, _, ch in [ev.task(t, act(), f)] if ok]
    cands = [m for m in L.candidates(progs, theta["k"]) if m not in act()]
    n_unf = round(theta["w_unf"] * len(probe)); judge_set = dev2[: len(dev2) - n_unf // 2] + probe[:n_unf]
    base = ev.judge(judge_set, act(), f, lam); log = []
    for m in cands:
        sc = ev.judge(judge_set, act() + [m], f, lam)
        ok = sc >= base + theta["margin"]
        log.append({"op": "promote" if ok else "reject", "cand": m, "before": round(base, 4), "after": round(sc, 4)})
        if ok:
            caps.append({"id": A.cap_id(m), "chain": m, "status": "ACTIVE",
                         "born": {"world": world, "gen": gen, "genome": gid(theta), "origin": origin},
                         "evidence": [{"gen": gen, "judge_before": round(base, 4), "judge_after": round(sc, 4)}]})
            base = sc
    while len(act()) > theta["cap"]:   # retire the capability with the smallest recorded gain (history kept)
        worst = min((c for c in caps if c["status"] == "ACTIVE"),
                    key=lambda c: c["evidence"][0]["judge_after"] - c["evidence"][0]["judge_before"])
        worst["status"] = "RETIRED"; worst["retired_gen"] = gen
        log.append({"op": "retire", "cand": worst["chain"], "reason": "cap"})
    return caps, log


def meta_step(state, theta, sigma, M, dev, dev2, probe, mp, ev, rng, world, gen, kappa=0.0, n_test=1):
    """Propose M mutants, successive-halving evaluation on the meta-probe, adopt best (ties -> parent, then cheaper)."""
    pool = [("PARENT", theta)] + [("MUTANT", mutate(theta, rng, sigma)) for _ in range(M)]
    trials = []
    for origin, th in pool:
        o0 = ev.ops
        caps, log = improve(state, th, dev, dev2, probe, ev, rng, world, gen,
                            "HUMAN_DESIGNED_THETA0" if th == THETA0 else "MACHINE_GENERATED")
        trials.append({"origin": origin, "theta": th, "gid": gid(th), "caps": caps, "log": log, "improve_ops": ev.ops - o0})
    half = mp[: len(mp) // 2]
    for t in trials:
        act = [c["chain"] for c in t["caps"] if c["status"] == "ACTIVE"]
        t["score_half"] = ev.judge(half, act, t["theta"]["f"], 1.0)
    keep = sorted(trials, key=lambda t: (-t["score_half"], t["origin"] != "PARENT", t["improve_ops"]))[: max(2, len(trials) // 2)]
    for t in keep:
        act = [c["chain"] for c in t["caps"] if c["status"] == "ACTIVE"]
        # estimand alignment: subtract the matched-compute opportunity cost of this strategy's improvement ops
        # (ops spread over n_test test tasks, expressed in units of one per-task budget B, scaled to the probe size)
        t["cost_penalty"] = kappa * t["improve_ops"] / (n_test * ev.B) * len(mp)
        t["score_full"] = ev.judge(mp, act, t["theta"]["f"], 1.0) - t["cost_penalty"]
    best = sorted(keep, key=lambda t: (-t["score_full"], t["origin"] != "PARENT", t["improve_ops"]))[0]
    parent = next(t for t in trials if t["origin"] == "PARENT")
    improved = best["origin"] == "MUTANT" and best["score_full"] > parent.get("score_full", -1)
    return best, improved, [{k: v for k, v in t.items() if k != "caps"} for t in trials]


ARMS = ("BASE", "MATCHED", "LIB1", "GEN", "GEN_FIXED_SIGMA", "GEN_RANDOM", "THETA_FINAL_FRESH")


def run_world(seed, cfg):
    w = A.build(seed, cfg); B = cfg["B"]; M = cfg["M_MUTANTS"]
    rng = random.Random(seed * 7907 + 11)
    tests = {"motif": w["test_motif"], "unseen": w["test_unseen"], "struct": w["test_struct"]}
    n_test = sum(len(v) for v in tests.values())
    ev = {k: Evaluator(B) for k in ("LIB1", "GEN", "GEN_FIXED_SIGMA", "GEN_RANDOM")}
    st = {k: [] for k in ev}; th = {k: dict(THETA0) for k in ev}; sig = {"GEN": 1.0, "GEN_FIXED_SIGMA": 1.0}
    rows = []
    for g, (dev, dev2, mp) in enumerate(zip(w["dev"], w["dev2"], w["meta_probe"])):
        logs, trials = {}, {}
        st["LIB1"], logs["LIB1"] = improve(st["LIB1"], THETA0, dev, dev2, w["probe"], ev["LIB1"], rng, seed, g, "HUMAN_DESIGNED_THETA0")
        for arm in ("GEN", "GEN_FIXED_SIGMA"):
            best, improved, trials[arm] = meta_step(st[arm], th[arm], sig[arm], M, dev, dev2, w["probe"], mp, ev[arm], rng, seed, g,
                                                    cfg["KAPPA"], n_test)
            st[arm], th[arm], logs[arm] = best["caps"], best["theta"], best["log"]
            if arm == "GEN":
                sig[arm] = min(4.0, max(0.25, sig[arm] * (1.5 if improved else 0.7)))
        # GEN_RANDOM: same number of strategy evaluations, adopts a uniformly random one (no judging)
        best, _, trials["GEN_RANDOM"] = meta_step(st["GEN_RANDOM"], th["GEN_RANDOM"], 1.0, M, dev, dev2, w["probe"], mp,
                                                  ev["GEN_RANDOM"], rng, seed, g)
        pick = rng.randrange(len(trials["GEN_RANDOM"]))
        st["GEN_RANDOM"], logs["GEN_RANDOM"] = improve(st["GEN_RANDOM"], trials["GEN_RANDOM"][pick]["theta"], dev, dev2, w["probe"],
                                                       ev["GEN_RANDOM"], rng, seed, g, "MACHINE_GENERATED_RANDOM_PICK")
        th["GEN_RANDOM"] = trials["GEN_RANDOM"][pick]["theta"]
        # THETA_FINAL_FRESH: GEN's current genome applied from an empty library this generation (isolates the
        # contribution of inherited capabilities from that of the learned strategy)
        evf = Evaluator(B)
        fcaps, _ = improve([], th["GEN"], dev, dev2, w["probe"], evf, rng, seed, g, "MACHINE_GENERATED")
        act = lambda caps: [c["chain"] for c in caps if c["status"] == "ACTIVE"]
        configs = {"BASE": ([], B, 0.0), "MATCHED": ([], B + ev["GEN"].ops // n_test, 0.0),
                   "LIB1": (act(st["LIB1"]), B, 0.0), "GEN": (act(st["GEN"]), B, th["GEN"]["f"]),
                   "GEN_FIXED_SIGMA": (act(st["GEN_FIXED_SIGMA"]), B, th["GEN_FIXED_SIGMA"]["f"]),
                   "GEN_RANDOM": (act(st["GEN_RANDOM"]), B, th["GEN_RANDOM"]["f"]),
                   "THETA_FINAL_FRESH": (act(fcaps), B, th["GEN"]["f"])}
        res = {}
        for arm, (lib, bud, f) in configs.items():
            res[arm] = {"lib": lib, "budget": bud, "f": f,
                        "tests": {s: [list(map(int, A.solve_act(t, lib, bud, f)[:3])) + [len(t["chain"]), A.task_id(t)] for t in ts]
                                  for s, ts in tests.items()}}
        rows.append({"gen": g, "theta": {k: dict(v) for k, v in th.items()}, "sigma": dict(sig),
                     "improvement_ops_cum": {k: e.ops for k, e in ev.items()}, "cache_hits_cum": {k: e.hits for k, e in ev.items()},
                     "fresh_ops": evf.ops, "meta_trials": trials, "decision_logs": logs,
                     "capabilities": {k: v for k, v in st.items()}, "arms": res})
    out = {"seed": seed, "motifs": w["motifs"], "unseen_motifs": w["unseen_motifs"], "generations": rows}
    out["transplant"] = transplant(seed, cfg, {"THETA0": dict(THETA0), "GEN_FINAL": th["GEN"],
                                               "GEN_FIXED_SIGMA_FINAL": th["GEN_FIXED_SIGMA"], "GEN_RANDOM_FINAL": th["GEN_RANDOM"]})
    return out


def transplant(seed, cfg, genomes):
    """Improver-quality test that separates the improver from what it inherited: each genome is run, with NO inherited
    capabilities, on a fresh world (new motifs, its own dev/test split; seed derived from the lineage seed, never used in
    the lineage) for T_GENS improvement steps. Its library is tested on that world's unfamiliar tasks, against plain search
    with the same per-task budget plus that genome's own improvement ops (matched compute, per genome)."""
    c2 = dict(cfg, DEV_DEPTHS=cfg["T_DEPTHS"]); s2 = seed * 1_000_003 + 424242
    w = A.build(s2, c2); B = cfg["B"]; rng = random.Random(s2)
    unf = w["test_unseen"] + w["test_struct"]; n_test = len(unf) + len(w["test_motif"])
    res = {"world_seed": s2}
    for name, th in genomes.items():
        ev = Evaluator(B); st = []
        for g, (dev, dev2) in enumerate(zip(w["dev"], w["dev2"])):
            st, _ = improve(st, th, dev, dev2, w["probe"], ev, rng, s2, g, "TRANSPLANT")
        lib = [c["chain"] for c in st if c["status"] == "ACTIVE"]
        own = [int(A.solve_act(t, lib, B, th["f"])[0]) for t in unf]
        mat = [int(A.solve_act(t, [], B + ev.ops // n_test, 0.0)[0]) for t in unf]
        res[name] = {"theta": th, "improve_ops": ev.ops, "lib": lib, "unf_solved": own, "matched_unf_solved": mat,
                     "unf_rate": sum(own) / len(own), "matched_unf_rate": sum(mat) / len(mat)}
    base = [int(A.solve_act(t, [], B, 0.0)[0]) for t in unf]
    res["BASE"] = {"unf_solved": base, "unf_rate": sum(base) / len(base)}
    return res


DEFAULT_CFG = dict(A.DEFAULT_CFG, M_MUTANTS=4, KAPPA=1.0,
                   DEV_DEPTHS=[[2, 3], [3, 4], [3, 4], [4, 5], [4, 5], [5, 6]],   # G0..G5, harder tasks in later generations
                   T_DEPTHS=[[2, 3], [3, 4], [4, 5]])

if __name__ == "__main__":
    args = [a for i, a in enumerate(sys.argv[1:], 1) if a != "--lib1" and sys.argv[i - 1] != "--lib1"]
    cfg = dict(DEFAULT_CFG)
    if len(args) > 1:
        cfg.update(json.load(open(args[1])))
    out = run_world(int(args[0]), cfg); out["cfg"] = cfg
    out["code_sha256"] = hashlib.sha256(open(__file__, "rb").read()).hexdigest()
    out["arx_sha256"] = hashlib.sha256(open(A.__file__, "rb").read()).hexdigest()
    out["lib1_sha256"] = hashlib.sha256(open(L.__file__, "rb").read()).hexdigest()
    json.dump(out, sys.stdout, separators=(",", ":"))
