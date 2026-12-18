"""RSI-IMPROVER-001 engine (draft, not frozen): an improver whose improvement machinery is itself editable.

An improver is a genome I = {"M", "D", "X", "F", "SM"}:
  M   ITI-1's meta-strategy (proposal count, edit combination, margin, proposer, history temperature,
      greedy chaining, macros): unchanged meaning.
  D   diagnoser: a list of rules. Each rule reads failure statistics of the current strategy on the proposal
      split (share solved / out of budget / search exhausted, budget use) and boosts edit types:
      [feature, op, threshold, edit_type, weight]. Empty in G0.
  X   experiment selector: if the acceptance gain lies within `band` of the margin, run `extra` more paired
      instances and decide on the pooled evidence. band 0 in G0 (fixed two splits, like ITI-1).
  F   failure memory: counts of (edit type, diagnosis signature) tried and rejected; when on, proposal
      weights are multiplied by exp(-penalty * rejected/tried). Capped; off in G0.
  SM  self-modification: which edit space improve_meta2 searches. "params" = ITI-1's meta edits only (G0).
      "params+structure" adds edits to D's rules, X and F. SM can edit its own space and its own candidate
      count: the machinery that changes the machinery is itself editable.

G0 = {"M": meta.M0, D empty, X off, F off, SM params}. With G0, improve2/improve_meta2 reproduce
run_iti1.improve/improve_meta exactly (same random draws, same instances, same decisions, same ops):
tests/test_g0_equivalence.py checks this.

Provenance: every component, rule primitive and edit type here is HUMAN_AUTHORED (da6199). A rule set or
configuration that self-modification finds is AI_DISCOVERED_RECOMBINATION of these primitives, never
autonomous invention.
"""
from __future__ import annotations
import copy, json, math, random

FEATURES = ("frac_solved", "frac_budget", "frac_exhausted", "budget_use")
CAP_F = 2000


def G0_genome(MT):
    return {"M": copy.deepcopy(MT.M0), "D": {"rules": []}, "X": {"band": 0.0, "extra": 0},
            "F": {"on": False, "penalty": 1.0}, "SM": {"space": "params", "n_cands": None}}


def ghash(I, ST):
    return ST.shash(I)[:16]


# ------------------------------------------------------------------ running a strategy, with failure statistics
def run_seq2(ctx, S, inst, B, prior=None):
    """Same calls, order and op accounting as run_iti1.Ctx.run_seq, plus per-instance status."""
    sol, ops, sts = 0, 0, []
    for tid, seed in inst:
        task = ctx.D.build_task_instance(tid, seed, "iti1_dev")
        p, o, st, ph = ctx.ST.invent(S, task, B, prior)
        prior = ctx.ST.learn(S, prior, [{"prog": p, "ops": o, "phase": ph, "budget": B}])
        sol += p is not None; ops += o; sts.append((st, o))
    ctx.ops += ops
    n = len(inst)
    return {"solve": sol / n, "ops": ops, "score": sol + 0.25 * (1 - ops / (n * B)), "prior": prior, "sts": sts}


def features(r, B):
    n = len(r["sts"])
    fails = [o for st, o in r["sts"] if st != "solved"]
    return {"frac_solved": sum(st == "solved" for st, _ in r["sts"]) / n,
            "frac_budget": sum(st == "budget" for st, _ in r["sts"]) / n,
            "frac_exhausted": sum(st == "exhausted" for st, _ in r["sts"]) / n,
            "budget_use": (sum(fails) / (len(fails) * B)) if fails else 0.0}


def diagnose(D, feats):
    """-> {edit_type: boost}, plus the list of rules that fired (logged as the diagnosis)."""
    boost, fired = {}, []
    for f, op, thr, et, w in D["rules"]:
        v = feats[f]
        if (op == ">" and v > thr) or (op == "<" and v < thr):
            boost[et] = boost.get(et, 0.0) + w; fired.append([f, op, thr, et, w])
    return boost, fired


def signature(fired):
    return "|".join(sorted(r[3] for r in fired)) or "-"


# ------------------------------------------------------------------ proposal with diagnosis and failure memory
def propose2(S, I, hist, rng, MT, boost, fmem, sig):
    """With no diagnosis boost and failure memory off this is exactly meta.propose (same rng draws)."""
    M = I["M"]
    if not boost and not I["F"]["on"]:
        return MT.propose(S, M, hist, rng)
    if M.get("macros") and rng.random() < M.get("macro_rate", 0.0):
        mac = rng.choice(M["macros"]); c = MT.apply_macro(S, mac)
        if c is not None:
            mac["uses"] += 1
            return c, [("macro", mac["name"])]
    types = MT.EDIT_TYPES
    if M["proposer"] == "history" and hist:
        means = {t: hist[t][0] / hist[t][1] for t in types if t in hist and hist[t][1] > 0}
        base = sum(means.values()) / len(means) if means else 0.0
        w = [math.exp(means.get(t, base) / max(1e-6, M["hist_temp"]) * 20.0) for t in types]
    else:
        w = [1.0] * len(types)
    w = [wi * (1.0 + boost.get(t, 0.0)) for wi, t in zip(w, types)]
    if I["F"]["on"]:
        for i, t in enumerate(types):
            tried, rej = fmem.get(f"{t}@{sig}", (0, 0))
            if tried:
                w[i] *= math.exp(-I["F"]["penalty"] * rej / tried)

    def pick():
        x = rng.random() * sum(w)
        for t, wi in zip(types, w):
            x -= wi
            if x <= 0:
                return t
        return types[-1]
    k = rng.randint(1, M["k_max"]); s, edits = S, []
    for _ in range(k * 4):
        if len(edits) == k:
            break
        e = MT.random_edit(s, rng, pick()); c = MT.apply_edit(s, e)
        if c is not None and ctx_shash(MT, c) != ctx_shash(MT, s):
            s, edits = c, edits + [e]
    return (s, edits) if edits else None


def ctx_shash(MT, s):
    return MT.ST.shash(s)


def fmem_update(fmem, edits, sig, rejected):
    for e in edits:
        key = f"{e[0]}@{sig}"
        t, r = fmem.get(key, (0, 0)); fmem[key] = (t + 1, r + int(rejected))
    while len(fmem) > CAP_F:               # memory cap: drop the oldest key (insertion order)
        fmem.pop(next(iter(fmem)))


# ------------------------------------------------------------------ one improvement round
def improve2(ctx, S, I, hist, rng, cap, tag, R, MT, itag=None):
    """Mirror of run_iti1.improve with the D, X, F hooks. R = the run_iti1 module (for CFG, ST_hash)."""
    CFG = R.CFG
    M = I["M"]
    start = ctx.ops
    prop = ctx.instances(f"prop:{itag or tag}", CFG["N_INST"])
    acc = ctx.instances(f"acc:{itag or tag}", CFG["N_INST"])
    cur = S
    cur_p = run_seq2(ctx, cur, prop, CFG["B_DEV"])
    boost, fired = diagnose(I["D"], features(cur_p, CFG["B_DEV"]))
    sig = signature(fired)
    fmem = hist.setdefault("_fmem", {}) if I["F"]["on"] else {}
    cur_a = None
    accepted, pool = [], []
    n_none = 0
    if fired:
        ctx.log.write(json.dumps({"tag": tag, "lineage": ctx.L, "diagnosis": fired}) + "\n")
    for i in range(M["n_props"]):
        if ctx.ops - start > cap:
            break
        pr = propose2(cur, I, hist, rng, MT, boost, fmem, sig)
        if pr is None:
            n_none += 1
            if n_none >= 10000:
                break
            continue
        n_none = 0
        child, edits = pr
        cp = run_seq2(ctx, child, prop, CFG["B_DEV"])
        gain = cp["score"] - cur_p["score"]
        if gain > 0 and edits[0][0] != "macro":
            pool.append(edits); hist.setdefault("_pool", []).append(edits)
        for e in edits:
            h = hist.setdefault(e[0], [0.0, 0])
            h[0] += gain / len(edits); h[1] += 1
        rec = {"tag": tag, "lineage": ctx.L, "parent": R.ST_hash(cur), "edits": edits, "child": R.ST_hash(child),
               "predicted": "gain>0 on proposal split", "prop_gain": round(gain, 4), "ops_so_far": ctx.ops - start}
        ok = False
        if gain > 0:
            if cur_a is None:
                cur_a = run_seq2(ctx, cur, acc, CFG["B_DEV"])
            ca = run_seq2(ctx, child, acc, CFG["B_DEV"])
            d = ca["solve"] - cur_a["solve"]
            rec["acc_gain"] = round(d, 4)
            ok = d >= M["margin"] and ca["score"] > cur_a["score"]
            X = I["X"]
            if X["band"] > 0 and X["extra"] > 0 and abs(d - M["margin"]) <= X["band"] and ctx.ops - start <= cap:
                ext = ctx.instances(f"ext:{itag or tag}:{i}", X["extra"])       # sequential: more evidence
                pe, ce = run_seq2(ctx, cur, ext, CFG["B_DEV"]), run_seq2(ctx, child, ext, CFG["B_DEV"])
                n1, n2 = CFG["N_INST"], X["extra"]
                dp = (d * n1 + (ce["solve"] - pe["solve"]) * n2) / (n1 + n2)
                ok = dp >= M["margin"] and (ca["score"] + ce["score"]) > (cur_a["score"] + pe["score"])
                rec["extra"] = {"n": n2, "pooled_gain": round(dp, 4)}
            rec["accepted"] = ok
            if ok:
                accepted.append(edits)
                if M["greedy_chain"]:
                    cur, cur_p, cur_a = child, cp, ca
                else:
                    cur = child
        else:
            rec["accepted"] = False
        if I["F"]["on"]:
            fmem_update(fmem, edits, sig, not ok)
        rec["ops_total_round"] = ctx.ops - start
        ctx.log.write(json.dumps(rec) + "\n"); ctx.log.flush()
    cands = MT.macro_candidates(hist.get("_pool", []), rng, M.get("invent_ops", 0))
    for mac in cands:
        if ctx.ops - start > cap:
            break
        child = MT.apply_macro(cur, mac)
        rec = {"tag": tag, "lineage": ctx.L, "operator_invention": mac["name"], "edits": mac["edits"], "parent": R.ST_hash(cur)}
        if child is None:
            rec.update(result="not applicable", accepted=False)
        else:
            if cur_a is None:
                cur_a = run_seq2(ctx, cur, acc, CFG["B_DEV"])
            ca = run_seq2(ctx, child, acc, CFG["B_DEV"])
            mac["gain"] = round(ca["score"] - cur_a["score"], 4)
            ok = ca["solve"] - cur_a["solve"] >= M["margin"] and ca["score"] > cur_a["score"]
            rec.update(acc_gain=mac["gain"], accepted=ok)
            if ok:
                M.setdefault("macros", []).append(mac)
                accepted.append([("macro", mac["name"])])
                cur, cur_a = child, ca
        rec["ops_total_round"] = ctx.ops - start
        ctx.log.write(json.dumps(rec) + "\n"); ctx.log.flush()
    return cur, accepted, ctx.ops - start


# ------------------------------------------------------------------ self-modification (edits to the improver itself)
STRUCT_EDITS = ("add_rule", "remove_rule", "mutate_rule", "set_band", "set_extra", "toggle_F", "set_F_penalty",
                "set_sm_space", "set_sm_cands")


def random_struct_edit(I, rng, MT):
    t = rng.choice(STRUCT_EDITS)
    nr = len(I["D"]["rules"])
    if t == "add_rule":
        return ("add_rule", [rng.choice(FEATURES), rng.choice((">", "<")), rng.choice((0.1, 0.25, 0.5, 0.75, 0.9)),
                             rng.choice(MT.EDIT_TYPES), rng.choice((1.0, 3.0, 9.0))])
    if t == "remove_rule":
        return ("remove_rule", rng.randrange(nr)) if nr else ("remove_rule", None)
    if t == "mutate_rule":
        return ("mutate_rule", rng.randrange(nr), rng.randrange(5), rng.random()) if nr else ("mutate_rule", None)
    if t == "set_band":
        return ("set_band", rng.choice((0.0, 0.03, 0.05, 0.1)))
    if t == "set_extra":
        return ("set_extra", rng.choice((0, 10, 20, 40)))
    if t == "toggle_F":
        return ("toggle_F",)
    if t == "set_F_penalty":
        return ("set_F_penalty", rng.choice((0.5, 1.0, 2.0, 4.0)))
    if t == "set_sm_space":
        return ("set_sm_space", rng.choice(("params", "params+structure")))
    return ("set_sm_cands", rng.choice((1, 2, 3, 4)))


def apply_struct_edit(I, e, MT):
    J = copy.deepcopy(I); t = e[0]
    if t == "add_rule":
        J["D"]["rules"].append(list(e[1]))
    elif t == "remove_rule":
        if e[1] is None:
            return None
        J["D"]["rules"].pop(e[1])
    elif t == "mutate_rule":
        if e[1] is None:
            return None
        r = J["D"]["rules"][e[1]]; k = e[2]; u = e[3]
        opts = [FEATURES, (">", "<"), (0.1, 0.25, 0.5, 0.75, 0.9), MT.EDIT_TYPES, (1.0, 3.0, 9.0)]
        r[k] = opts[k][int(u * len(opts[k])) % len(opts[k])]
    elif t == "set_band":
        J["X"]["band"] = e[1]
    elif t == "set_extra":
        J["X"]["extra"] = e[1]
    elif t == "toggle_F":
        J["F"]["on"] = not J["F"]["on"]
    elif t == "set_F_penalty":
        J["F"]["penalty"] = e[1]
    elif t == "set_sm_space":
        J["SM"]["space"] = e[1]
    elif t == "set_sm_cands":
        J["SM"]["n_cands"] = e[1]
    return None if json.dumps(J, sort_keys=True) == json.dumps(I, sort_keys=True) else J


def improve_meta2(ctx, S, I, hist, rng, tag, R, MT, crn=False):
    """Mirror of run_iti1.improve_meta. Candidate improvers come from I's own SM space; with SM params and
    n_cands None this draws exactly ITI-1's meta edits.

    crn=False reproduces ITI-1 exactly, including its defect: each candidate's improvement run gets a
    different instance counter, hence different instances (Genesis iti1/KNOWN_DEFECT_META_CRN.md).
    crn=True is the fix: every candidate improves S on the same proposal/acceptance instances, so a
    behaviourally inert self-edit ties with the incumbent and is never accepted (ties are rejected)."""
    CFG = R.CFG
    judge = ctx.instances(f"judge:{tag}", CFG["N_JUDGE"])
    base_ctr = ctx.ctr

    def product_score(Ix, k):
        ctx.ctr = base_ctr if crn else base_ctr + 100 * k
        out, _, _ = improve2(ctx, S, copy.deepcopy(Ix), copy.deepcopy(hist), random.Random(f"{tag}|crn"),
                             CFG["META_ROUND_CAP"], f"{tag}:m{k}", R, MT, itag=f"{tag}:crn")
        return run_seq2(ctx, out, judge, CFG["B_DEV"])["score"]

    best_I, best = I, product_score(I, 0)
    log = []
    n = I["SM"]["n_cands"] or CFG["META_CANDS"]
    for c in range(n):
        if best_I["SM"]["space"] == "params+structure" and rng.random() < 0.5:
            e = random_struct_edit(best_I, rng, MT); Ic = apply_struct_edit(best_I, e, MT)
        else:
            e = MT.random_meta_edit(rng); Mc = MT.apply_meta_edit(best_I["M"], e)
            Ic = None if Mc is None else {**copy.deepcopy(best_I), "M": Mc}
        if Ic is None:
            continue
        sc = product_score(Ic, c + 1)
        ok = sc > best
        log.append({"edit": e, "score": sc, "vs": best, "accepted": ok})
        if ok:
            best_I, best = Ic, sc
    ctx.ctr = base_ctr + 1000
    ctx.log.write(json.dumps({"tag": tag, "lineage": ctx.L, "meta_round": log, "I_out": best_I}, default=str) + "\n"); ctx.log.flush()
    return best_I
