"""improver3: a diagnosis- and hypothesis-driven meta-improver on top of the FROZEN improver2 (b731b1, LA, 18 Dec 2026).

improver2.improve_meta2 (the ORIGINAL meta-improver) draws random edits to the improver and keeps one if the improver it
yields produces a better strategy. improver3.improve_meta3 (the MODIFIED meta-improver) instead:
  1. EXPERIENCE: runs the incumbent improver once and reads its own experiment log (proposals, gains, acceptance-split
     rejections, cap use, per-edit-type gains, repeated edit combinations, solver failure modes);
  2. BOTTLENECK DIAGNOSIS: turns that log into named bottleneck signals;
  3. HYPOTHESES: each applicable hypothesis names a bottleneck, a candidate edit to the improver and a recorded
     prediction ("the edited improver's product scores higher than the incumbent's on the judging split");
  4. EXPERIMENT: candidates are judged exactly as in improve_meta2 with crn=True (same instances, ties rejected);
  5. LEARNING (only when learn=True): the meta-improver updates its own hypothesis weights I["H"] from the outcomes.
     I["H"] is part of the improver genome, so it is inherited by the next generation and hashed in its lineage.
     This is a change by the system to the mechanism that changes the improver (the second-order step under test).

PROVENANCE, stated plainly: the bottleneck signals, the hypothesis library and the update rule are HUMAN_AUTHORED (b731b1).
The system chooses which hypotheses to test, measures them, keeps or rejects candidates, and (learn=True) reweights its own
hypothesis policy from evidence. Weights and improvers it reaches are AI_DISCOVERED_RECOMBINATION, never invention.
improver2.py is NOT modified."""
from __future__ import annotations
import copy, io, json, math, random
import improver2 as I2

ETA = 0.5          # learning rate of the hypothesis weights (learn=True only)
W_MIN, W_MAX = 0.05, 20.0


def hypotheses(MT):
    """name -> (condition on experience stats, edit generator(I, stats, rng) -> ('struct'|'meta', edit))."""
    ET = MT.EDIT_TYPES
    return {
        "H1_margin_blocks_gains": (lambda s: s["acc_reject"] >= 0.3 and s["margin"] > 0,
                                   lambda I, s, r: ("meta", ("margin", 0.0))),
        "H2_more_evidence_near_margin": (lambda s: s["acc_reject"] >= 0.3,
                                         lambda I, s, r: ("struct_multi", [("set_band", 0.05), ("set_extra", 20)])),
        "H3_edit_types_differ": (lambda s: s["type_spread"] > 0.02 and s["proposer"] != "history",
                                 lambda I, s, r: ("meta", ("proposer", "history"))),
        "H4_budget_unused": (lambda s: not s["cap_hit"] and s["n_tried"] >= s["n_props"] * 0.9,
                             lambda I, s, r: ("meta", ("n_props", 80))),
        "H5_repeat_failures": (lambda s: s["pos_rate"] < 0.2 and not I_F_on(s),
                               lambda I, s, r: ("struct", ("toggle_F",))),
        "H6_solver_out_of_budget": (lambda s: s["frac_budget"] > 0.5,
                                    lambda I, s, r: ("struct", ("add_rule", ["frac_budget", ">", 0.5, r.choice([t for t in ("mode", "dedup", "w_down") if t in ET] or list(ET)), 3.0]))),
        "H7_solver_space_exhausted": (lambda s: s["frac_exhausted"] > 0.25,
                                      lambda I, s, r: ("struct", ("add_rule", ["frac_exhausted", ">", 0.25, "depth" if "depth" in ET else ET[0], 3.0]))),
        "H8_reused_combinations": (lambda s: s["repeat_combos"] >= 2,
                                   lambda I, s, r: ("meta_multi", [("invent_ops", 2), ("macro_rate", 0.2)])),
        "H9_single_edits_only": (lambda s: s["k_max"] == 1 or (s["pos_rate"] < 0.1 and s["k_max"] < 3),
                                 lambda I, s, r: ("meta", ("k_max", min(3, I["M"]["k_max"] + 1)))),
        "H10_greedy_chain_off": (lambda s: not s["greedy_chain"],
                                 lambda I, s, r: ("meta", ("greedy_chain", True))),
    }


def I_F_on(s):
    return s["F_on"]


def H0(MT):
    return {h: {"w": 1.0, "tried": 0, "won": 0} for h in hypotheses(MT)}


def experience(records, I, cap, feats):
    """Bottleneck signals from improve2's own log records of one round."""
    props = [r for r in records if "prop_gain" in r]
    pos = [r for r in props if r["prop_gain"] > 0]
    accs = [r for r in pos if "accepted" in r]
    by_type = {}
    for r in props:
        for e in r["edits"]:
            by_type.setdefault(e[0] if isinstance(e, (list, tuple)) else str(e), []).append(r["prop_gain"])
    means = [sum(v) / len(v) for v in by_type.values() if v]
    combos = {}
    for r in pos:
        if len(r["edits"]) >= 2:
            k = json.dumps(r["edits"]); combos[k] = combos.get(k, 0) + 1
    last_ops = max([r.get("ops_total_round", 0) for r in records] or [0])
    M = I["M"]
    return {"n_tried": len(props), "n_props": M["n_props"], "pos_rate": len(pos) / len(props) if props else 0.0,
            "acc_reject": (sum(not r["accepted"] for r in accs) / len(accs)) if accs else 0.0,
            "type_spread": (max(means) - min(means)) if len(means) >= 2 else 0.0,
            "cap_hit": last_ops > cap, "repeat_combos": sum(c >= 2 for c in combos.values()),
            "margin": M["margin"], "proposer": M["proposer"], "k_max": M["k_max"], "greedy_chain": M["greedy_chain"],
            "F_on": I["F"]["on"], **feats}


def _apply(I, kind, e, MT):
    if kind == "meta":
        Mc = MT.apply_meta_edit(I["M"], e); return None if Mc is None else {**copy.deepcopy(I), "M": Mc}
    if kind == "meta_multi":
        J = copy.deepcopy(I)
        for x in e:
            Mc = MT.apply_meta_edit(J["M"], x)
            if Mc is not None: J["M"] = Mc
        return None if json.dumps(J, sort_keys=True, default=str) == json.dumps(I, sort_keys=True, default=str) else J
    if kind == "struct":
        return I2.apply_struct_edit(I, e, MT)
    if kind == "struct_multi":
        J = I
        for x in e:
            K = I2.apply_struct_edit(J, x, MT)
            if K is not None: J = K
        return None if J is I else J
    return None


def improve_meta3(ctx, S, I, hist, rng, tag, R, MT, learn=False):
    """Same judging as improve_meta2(crn=True). Returns (best improver, record of the round)."""
    CFG = R.CFG
    I = copy.deepcopy(I)
    I.setdefault("H", H0(MT))
    judge = ctx.instances(f"judge:{tag}", CFG["N_JUDGE"])
    jmode = I["SM"].get("judge", "single")             # "single" = original; "recheck" = two-stage (b731b1, HUMAN-DESIGNED)
    base_ctr = ctx.ctr
    judge2 = None
    if jmode == "recheck":                              # distinct instances (different tag) drawn WITHOUT moving the counter,
        judge2 = ctx.instances(f"judge2:{tag}", CFG["N_JUDGE"]); ctx.ctr = base_ctr   # so stage 1 is identical to "single"

    def product(Ix, k, capture=False, second=False):
        ctx.ctr = base_ctr
        real = ctx.log
        if capture: ctx.log = io.StringIO()
        try:
            out, _, _ = I2.improve2(ctx, S, copy.deepcopy(Ix), copy.deepcopy(hist), random.Random(f"{tag}|crn" + ("2" if second else "")),
                                    CFG["META_ROUND_CAP"], f"{tag}:m{k}", R, MT, itag=f"{tag}:crn" + ("2" if second else ""))
        finally:
            if capture:
                buf = ctx.log.getvalue(); ctx.log = real; real.write(buf)
        sc = I2.run_seq2(ctx, out, judge2 if second else judge, CFG["B_DEV"])
        return sc["score"], (buf if capture else ""), sc

    best, logtxt, sc0 = product(I, 0, capture=True)
    recs = [json.loads(l) for l in logtxt.splitlines() if l.strip()]
    stats = experience(recs, I, CFG["META_ROUND_CAP"], I2.features(sc0, CFG["B_DEV"]))
    H = hypotheses(MT)
    applicable = [h for h, (cond, _) in H.items() if cond(stats)]
    n = I["SM"]["n_cands"] or CFG["META_CANDS"]
    if jmode == "recheck":                              # same product-run budget: 1 + n_screen + 2 rechecks == 1 + META_CANDS
        n = max(1, n - 2)
    order, pool = [], list(applicable)
    while pool and len(order) < n:                      # weighted sampling without replacement, by the inherited weights
        ws = [I["H"][h]["w"] for h in pool]
        x = rng.random() * sum(ws)
        for h, wv in zip(pool, ws):
            x -= wv
            if x <= 0: break
        order.append(h); pool.remove(h)
    best_I, log = I, []
    for c, h in enumerate(order):
        kind, e = H[h][1](best_I, stats, rng)
        Ic = _apply(best_I, kind, e, MT)
        if Ic is None:
            log.append({"hypothesis": h, "edit": [kind, e], "result": "no change"}); continue
        sc, _, _ = product(Ic, c + 1)
        ok = sc > best
        log.append({"hypothesis": h, "edit": [kind, e], "prediction": "product score > incumbent", "score": sc, "vs": best, "accepted": ok})
        if ok: best_I, best = Ic, sc
    for c in range(len(order), n):                     # fill remaining candidate slots exactly as improve_meta2 would
        if best_I["SM"]["space"] == "params+structure" and rng.random() < 0.5:
            e = I2.random_struct_edit(best_I, rng, MT); Ic = I2.apply_struct_edit(best_I, e, MT); kind = "struct"
        else:
            e = MT.random_meta_edit(rng); Mc = MT.apply_meta_edit(best_I["M"], e); kind = "meta"
            Ic = None if Mc is None else {**copy.deepcopy(best_I), "M": Mc}
        if Ic is None: continue
        sc, _, _ = product(Ic, c + 1)
        ok = sc > best
        log.append({"hypothesis": "RANDOM_FILL", "edit": [kind, e], "score": sc, "vs": best, "accepted": ok})
        if ok: best_I, best = Ic, sc
    if jmode == "recheck" and best_I is not I:          # stage 2: the screened winner must beat the incumbent again on a fresh seed and fresh instances
        sc_c, _, _ = product(best_I, 98, second=True); sc_i, _, _ = product(I, 99, second=True)
        ok2 = sc_c > sc_i
        log.append({"hypothesis": "RECHECK", "edit": None, "score": sc_c, "vs": sc_i, "accepted": ok2})
        if not ok2:
            for r in log:                               # the stage-1 win did not replicate: credit it as a loss
                if r.get("accepted") and r["hypothesis"] not in ("RECHECK",): r["accepted"] = False; r["recheck_failed"] = True
            best_I = I
    best_I = copy.deepcopy(best_I); best_I["H"] = copy.deepcopy(I["H"])
    for r in log:                                       # bookkeeping always; reweighting only when learn=True
        h = r["hypothesis"]
        if h not in best_I["H"] or "accepted" not in r: continue
        best_I["H"][h]["tried"] += 1; best_I["H"][h]["won"] += int(r["accepted"])
        if learn:
            w = best_I["H"][h]["w"] * math.exp(ETA if r["accepted"] else -ETA / 2)
            best_I["H"][h]["w"] = round(min(W_MAX, max(W_MIN, w)), 6)
    ctx.ctr = base_ctr + 1000
    rec = {"tag": tag, "lineage": ctx.L, "meta3_round": log, "stats": stats, "applicable": applicable, "learn": learn, "judge": jmode}
    ctx.log.write(json.dumps({**rec, "I_out_hash": I2.ghash(best_I, MT.ST)}, default=str) + "\n"); ctx.log.flush()
    return best_I, rec
