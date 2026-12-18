"""RSI-X campaign runner: generations with an automatic promotion gate, rollback and a generation register.

One lineage:
  accepted = (S0, I0)                                       # G0+ (HUMAN_AUTHORED start)
  for g in 1..GENS:
    S_g  = improve2(S_acc, I_acc)                           # the accepted improver improves the solver (outcome A)
    C_g  = improve_meta2(S_g, I_acc, crn=True)              # the accepted improver proposes a successor of itself
    if C_g == I_acc: decision NO_CHANGE                     # nothing to test; the parent stays
    else: GATE(C_g, I_acc, g)                               # independent of the improver's own judgement
        ACCEPTED  -> I_acc = C_g                            # the next generation inherits the actual genome
        REJECTED  -> I_acc unchanged (rollback); C_g kept in the register
The gate is a function supplied by the experiment (gate data = confirmation batch g, opened only by it).
It decides from Y (yield), never from the improver's self-reported judgement score.

Register rows (format read by tools/verify_rsi_evidence.py): gen, improver_before (= last ACCEPTED
improver_after), improver_after, decision, improver_diff, provenance, ops (> 0), plus gate evidence,
compute accounting and the solver hash.
"""
from __future__ import annotations
import copy, json, time, resource
import improver2 as I2

PROVENANCE_SELF = "AI_DISCOVERED_RECOMBINATION: chosen by the improver's own self-modification step from human-authored edit primitives"


def diff(a, b, path=""):
    out = []
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            out += diff(a.get(k), b.get(k), f"{path}/{k}")
    elif a != b:
        out.append({"path": path, "before": a, "after": b})
    return out


def run_lineage(ctx, S0, I0, gens, gate, R, MT, ST, rng, log_extra=None):
    """gate(C, I_parent, g, S_g) -> {"accept": bool, "evidence": {...}}. Returns (register, S_final, I_final)."""
    S_acc, I_acc = copy.deepcopy(S0), copy.deepcopy(I0)
    hist = {}
    reg = []
    for g in range(1, gens + 1):
        t0, o0 = time.time(), ctx.ops
        S_g, acc, _ = I2.improve2(ctx, S_acc, I_acc, hist, rng, R.CFG["ROUND_CAP"], f"G{g}", R, MT)
        o1 = ctx.ops
        C = I2.improve_meta2(ctx, S_g, I_acc, hist, rng, f"G{g}meta", R, MT, crn=True)
        o2 = ctx.ops
        d = diff(I_acc, C)
        row = {"gen": g, "improver_before": I2.ghash(I_acc, ST), "improver_after": I2.ghash(C, ST),
               "improver_diff": d, "solver_hash": ST.shash(S_g)[:16], "solver_edits_accepted": acc,
               "ops_improve": o1 - o0, "ops_selfmod": o2 - o1}
        if not d:
            row.update(decision="NO_CHANGE", provenance="NO_CHANGE: self-modification proposed no successor", gate=None)
            o3 = ctx.ops
        else:
            gv = gate(C, I_acc, g, S_g)
            o3 = ctx.ops
            row.update(decision="ACCEPTED" if gv["accept"] else "REJECTED", provenance=PROVENANCE_SELF, gate=gv["evidence"])
            if gv["accept"]:
                I_acc = C
        row["ops_gate"] = o3 - o2
        row["ops"] = o3 - o0
        row["wall_s"] = round(time.time() - t0, 1)
        row["peak_rss_kb"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        row["genome_after_decision"] = I_acc
        if log_extra:
            row.update(log_extra)
        reg.append(row)
        S_acc = S_g                       # the solver improved by the accepted improver is carried forward
    return reg, S_acc, I_acc


def make_yield_gate(yield_fn, delta, reps):
    """Gate from yield: accept C only if mean over reps of Y(C) - Y(parent) >= delta and every rep is >= 0.
    yield_fn(I, g, rep) -> float measured on gate data of generation g (common streams per rep)."""
    def gate(C, P, g, S_g):
        dc = [yield_fn(C, g, r) for r in range(reps)]
        dp = [yield_fn(P, g, r) for r in range(reps)]
        diffs = [a - b for a, b in zip(dc, dp)]
        m = sum(diffs) / len(diffs)
        ok = m >= delta and min(diffs) >= 0
        return {"accept": ok, "evidence": {"Y_candidate": dc, "Y_parent": dp, "mean_diff": m, "delta": delta, "reps": reps}}
    return gate


def write_register(path, lineage, reg, meta):
    json.dump({"lineage": lineage, "meta": meta, "generations": reg}, open(path, "w"), indent=1, default=str)
