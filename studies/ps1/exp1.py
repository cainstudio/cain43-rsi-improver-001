#!/usr/bin/env python3
"""PS1-EXP1 runner (b731b1). One lineage per call; resumable; deterministic given the lineage id.
    python3 -I -B exp1.py run OUTDIR LINEAGE_ID       -> OUTDIR/<LINEAGE_ID>.json (skipped if present)
    python3 -I -B exp1.py cell < cell_input.json      -> {"program", "outcome", "ops"}  (re-executes one final cell)
See PREREGISTRATION.md for arms, endpoints and decision rules. Nothing here reads HELDOUT families except the
cold-start transfer cells (pool = HELDOUT) and the final out-of-family evaluation."""
import copy, hashlib, io, json, os, random, resource, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(ROOT, "engine")); sys.path.insert(0, HERE)
import ps1, improver2 as I2, improver3 as I3

R, MT, ST = ps1.R, ps1.MT, ps1.ST
CFG = dict(R.CFG)                    # B_DEV 1500, N_INST 12, N_JUDGE 12, ROUND_CAP 400k, META_ROUND_CAP 250k, META_CANDS 4
GENS, GATE_REPS, DELTA_G, N_EVAL, FINAL_REPS = 3, 2, 0.03, 48, 2
ARMS = ("RAND", "HYP_FROZEN", "HYP_LEARN")


def ghash(I): return I2.ghash(I, ST)


def bhash(I):
    """Behaviour hash: the improver genome without the meta-improver's own state H (H never affects improve2)."""
    return ghash({k: v for k, v in I.items() if k != "H"})
def canon(x): return json.dumps(x, sort_keys=True, separators=(",", ":"), default=str)


def G0P():
    I = I2.G0_genome(MT); I["SM"] = {"space": "params+structure", "n_cands": None}   # G0+ (HUMAN_AUTHORED opening, as engine/demo)
    return I


def Y(L, I, tag, pool, extra_rounds=0):
    """Yield of improver I: improve2 from S0 on `pool` instances, then solve rate of the product on N_EVAL fixed
    evaluation instances of the same pool. extra_rounds > 0 chains further improve2 rounds (EXTRA_SEARCH)."""
    ctx = ps1.Ctx(L, io.StringIO()); ctx.ctr = 0
    pl = ps1.IMPROVE if pool == "IN" else ps1.HELDOUT
    ctx.instances = (lambda f: (lambda tg, n, pool=None: f(tg, n, pool or pl)))(ctx.instances)
    S, ops = ps1.S0, 0
    for r in range(1 + extra_rounds):
        S, _, o = I2.improve2(ctx, S, copy.deepcopy(I), {}, random.Random(f"{L}|Y|{tag}|{r}"), CFG["ROUND_CAP"], f"Y:{tag}:{r}", R, MT, itag=f"Y:{tag}:{r}")
        ops += o
    ev = ps1.Ctx(L, io.StringIO()); ev.ctr = 0
    inst = ev.instances(f"EVAL:{pool}:{tag.split('|')[0]}", N_EVAL, pl)
    res = I2.run_seq2(ev, S, inst, CFG["B_DEV"])
    return {"solve": res["solve"], "improve_ops": ops, "eval_ops": res["ops"], "product": ST.shash(S)[:16]}


def meta(arm, L, I, k):
    ctx = ps1.Ctx(L, io.StringIO()); ctx.ctr = 10_000 * k
    rng = random.Random(f"{L}|meta|{arm}|{k}")
    if arm == "RAND":
        J = I2.improve_meta2(ctx, ps1.S0, copy.deepcopy(I), {}, rng, f"meta{k}", R, MT, crn=True); rec = {"log": ctx.log.getvalue()[-4000:]}
    else:
        J, rec = I3.improve_meta3(ctx, ps1.S0, I, {}, rng, f"meta{k}", R, MT, learn=(arm == "HYP_LEARN"))
    return J, rec, ctx.ops


def gate(L, parent, cand, k):
    yc = [Y(L, cand, f"gate{k}|r{r}", "IN") for r in range(GATE_REPS)]
    yp = [Y(L, parent, f"gate{k}|r{r}", "IN") for r in range(GATE_REPS)]
    d = sum(a["solve"] for a in yc) / GATE_REPS - sum(b["solve"] for b in yp) / GATE_REPS
    ops = sum(a["improve_ops"] + a["eval_ops"] for a in yc + yp)
    return {"y_candidate": [a["solve"] for a in yc], "y_parent": [b["solve"] for b in yp], "delta_G": DELTA_G,
            "mean_diff": round(d, 6), "accept": d >= DELTA_G - 1e-12 and bhash(cand) != bhash(parent)}, ops


def diff(a, b, path=""):
    out = []
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)): out += diff(a.get(k), b.get(k), f"{path}/{k}")
    elif a != b:
        out.append({"op": "replace", "path": path, "before": a, "after": b})
    return out


def random_self_mod(L, m):
    I, rng, edits = G0P(), random.Random(f"{L}|rsm"), []
    while len(edits) < m:
        if rng.random() < 0.5:
            e = I2.random_struct_edit(I, rng, MT); J = I2.apply_struct_edit(I, e, MT)
        else:
            e = MT.random_meta_edit(rng); Mc = MT.apply_meta_edit(I["M"], e); J = None if Mc is None else {**copy.deepcopy(I), "M": Mc}
        if J is not None: I, edits = J, edits + [e]
    return I


def cell_input(L, name, I, pool, rep, extra_rounds=0):
    return {"lineage": L, "arm": name, "pool": pool, "rep": rep, "extra_rounds": extra_rounds, "improver": I}


def run_cell(inp):
    y = Y(inp["lineage"], inp["improver"], f"final|r{inp['rep']}", inp["pool"], inp["extra_rounds"])
    return {"program": y["product"], "outcome": y["solve"], "ops": y["improve_ops"] + y["eval_ops"]}


def run_lineage(out, L):
    fp = os.path.join(out, f"{L}.json")
    if os.path.exists(fp): return
    t0, cpu0 = time.time(), time.process_time()
    snaps, gens, arm_final, arm_ops = {}, {}, {}, {}
    G0 = G0P(); snaps[ghash(G0)] = G0
    for arm in ARMS:
        I, rows, ops_total = G0, [], 0
        for k in range(1, GENS + 1):
            C, mrec, mops = meta(arm, L, I, k); snaps[ghash(C)] = C
            if bhash(C) == bhash(I):                     # behaviourally identical: no gate run, nothing to promote
                g, gops = {"y_candidate": [], "y_parent": [], "delta_G": DELTA_G, "mean_diff": None, "accept": False, "skipped": "behaviourally identical"}, 0
                dec = "NO_CHANGE"
            else:
                g, gops = gate(L, I, C, k)
                dec = "ACCEPTED" if g["accept"] else "REJECTED"
            # the improver edit is promoted only through the gate; the meta-improver's own state H always carries forward
            nxt = C if dec == "ACCEPTED" else ({**copy.deepcopy(I), "H": copy.deepcopy(C["H"])} if "H" in C else I)
            snaps[ghash(nxt)] = nxt
            rows.append({"gen": k, "improver_before": ghash(I), "candidate": ghash(C), "improver_after": ghash(nxt),
                         "decision": dec, "gate": g, "meta_ops": mops, "gate_ops": gops, "improver_diff": diff(I, C),
                         "provenance": "AI_DISCOVERED_RECOMBINATION: of HUMAN_AUTHORED primitives (PS1, improver2/3)", "meta_record": mrec})
            ops_total += mops + gops
            I = nxt
            arm_final.setdefault(arm, []).append(I)
        gens[arm], arm_ops[arm] = rows, ops_total
    hl = arm_final["HYP_LEARN"]
    m = max(1, sum(len(r["improver_diff"]) for r in gens["HYP_LEARN"] if r["decision"] == "ACCEPTED"))
    os_ctx = ps1.Ctx(L, io.StringIO()); os_ctx.ctr = 90_000
    G0os = copy.deepcopy(G0); G0os["SM"]["n_cands"] = GENS * CFG["META_CANDS"]
    ONE_SHOT, _ = I3.improve_meta3(os_ctx, ps1.S0, G0os, {}, random.Random(f"{L}|oneshot"), "oneshot", R, MT, learn=True)
    ONE_SHOT["SM"]["n_cands"] = None
    RSM = random_self_mod(L, m)
    for x in (ONE_SHOT, RSM): snaps[ghash(x)] = x
    improvers = {"G0": G0, "RAND_G3": arm_final["RAND"][-1], "HYP_FROZEN_G3": arm_final["HYP_FROZEN"][-1],
                 "HYP_LEARN_G1": hl[0], "HYP_LEARN_G2": hl[1], "HYP_LEARN_G3": hl[2], "ONE_SHOT_POOLED": ONE_SHOT, "RANDOM_SELF_MOD": RSM}
    cells = []
    for name, I in improvers.items():
        for pool in ("IN", "OUT"):
            for rep in range(FINAL_REPS):
                inp = cell_input(L, name, I, pool, rep); cells.append({**inp, **run_cell(inp)})
    # EXTRA_SEARCH: the G0 improver, chained improve2 rounds until it has spent at least the HYP_LEARN lineage's
    # self-modification + gate compute on top of one round (compute-matched; IN pool only)
    one_round = sum(c["ops"] for c in cells if c["arm"] == "G0" and c["pool"] == "IN") / FINAL_REPS
    extra = max(1, round(arm_ops["HYP_LEARN"] / max(1, one_round)))
    for rep in range(FINAL_REPS):
        inp = cell_input(L, "EXTRA_SEARCH", G0, "IN", rep, extra); cells.append({**inp, **run_cell(inp)})
    for pool in ("IN", "OUT"):
        pl = ps1.IMPROVE if pool == "IN" else ps1.HELDOUT
        ev = ps1.Ctx(L, io.StringIO()); ev.ctr = 0
        r = I2.run_seq2(ev, ps1.S0, ev.instances(f"EVAL:{pool}:final", N_EVAL, pl), CFG["B_DEV"])
        cells.append({"lineage": L, "arm": "FROZEN_S0", "pool": pool, "rep": 0, "extra_rounds": 0, "improver": None, "program": ST.shash(ps1.S0)[:16], "outcome": r["solve"], "ops": r["ops"]})
    for c in cells:
        c["cell_id"] = f"{L}:{c['arm']}:{c['pool']}:{c['rep']}"
        if c["improver"] is not None: c["improver_hash"] = ghash(c["improver"])
    out_rec = {"lineage": L, "cfg": CFG, "gens": GENS, "gate_reps": GATE_REPS, "delta_G": DELTA_G, "n_eval": N_EVAL, "final_reps": FINAL_REPS,
               "generations": gens, "lineage_selfmod_ops": arm_ops, "extra_rounds": extra, "random_self_mod_edits": m,
               "cells": [{k: v for k, v in c.items() if k != "improver"} for c in cells],
               "cell_inputs": {c["cell_id"]: {k: c[k] for k in ("lineage", "arm", "pool", "rep", "extra_rounds", "improver")} for c in cells if c["improver"] is not None},
               "snapshots": snaps, "wall_s": round(time.time() - t0, 1), "cpu_s": round(time.process_time() - cpu0, 1),
               "max_rss_kb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    tmp = fp + ".tmp"; json.dump(out_rec, open(tmp, "w"), default=str); os.replace(tmp, fp)   # atomic: a partial file never exists


if __name__ == "__main__":
    if sys.argv[1] == "run":
        os.makedirs(sys.argv[2], exist_ok=True); run_lineage(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == "cell":
        print(json.dumps(run_cell(json.loads(sys.stdin.read()))))
