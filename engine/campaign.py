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
import copy, json, time, resource, hashlib, os
import improver2 as I2
import improver_metrics as IM

PROVENANCE_SELF = "AI_DISCOVERED_RECOMBINATION: chosen by the improver's own self-modification step from human-authored edit primitives"


def diff(a, b, path=""):
    """Diff of two improver genomes as a list of {op, path, before, after}; op is replace, add or remove;
    path is a "/"-separated JSON path (leading "/") into the genome. Lists are replaced whole."""
    out = []
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            p = f"{path}/{k}"
            if k not in a:
                out.append({"op": "add", "path": p, "before": None, "after": b[k]})
            elif k not in b:
                out.append({"op": "remove", "path": p, "before": a[k], "after": None})
            else:
                out += diff(a[k], b[k], p)
    elif a != b:
        out.append({"op": "replace", "path": path, "before": a, "after": b})
    return out


def apply_diff(snap, d):
    """Inverse of diff: parent snapshot + diff -> child snapshot (used by the export test and by verifiers)."""
    s = copy.deepcopy(snap)
    for e in d:
        keys = [k for k in e["path"].split("/") if k != ""]
        if not keys:
            return copy.deepcopy(e["after"])
        node = s
        for k in keys[:-1]:
            node = node[k]
        if e.get("op") == "remove":
            del node[keys[-1]]
        else:
            node[keys[-1]] = copy.deepcopy(e["after"])
    return s


def gid(I):
    """Improver id = sha256 of canonical JSON (sort_keys, separators (",",":")), first 16 hex. Identical to
    improver2.ghash (ST.shash uses the same canonical form) and to the verifier's snapshot id."""
    return hashlib.sha256(json.dumps(I, sort_keys=True, separators=(",", ":")).encode()).hexdigest()[:16]


def run_lineage(ctx, S0, I0, gens, gate, R, MT, ST, rng, log_extra=None, log_dir=None):
    """gate(C, I_parent, g, S_g) -> {"accept": bool, "evidence": {...}}. Returns (register, S_final, I_final).
    log_dir: if given, generation g's full improver log is written to log_dir/G<g>.jsonl (kept, hashed in the
    register) and its capability metrics (improver_metrics.py) are computed from that file."""
    S_acc, I_acc = copy.deepcopy(S0), copy.deepcopy(I0)
    hist = {}
    reg = []
    for g in range(1, gens + 1):
        t0, o0 = time.time(), ctx.ops
        old_log = ctx.log
        if log_dir:
            lp = os.path.join(log_dir, f"G{g}.jsonl")
            ctx.log = open(lp, "w")
        S_g, acc, _ = I2.improve2(ctx, S_acc, I_acc, hist, rng, R.CFG["ROUND_CAP"], f"G{g}", R, MT)
        o1 = ctx.ops
        C = I2.improve_meta2(ctx, S_g, I_acc, hist, rng, f"G{g}meta", R, MT, crn=True)
        o2 = ctx.ops
        d = diff(I_acc, C)
        I_acc_before = I_acc
        if log_dir:                                   # the improver's own records end here; the gate logs separately
            ctx.log.close()
            gp = os.path.join(log_dir, f"G{g}_gate.jsonl")
            ctx.log = open(gp, "w")
        row = {"gen": g, "improver_before": I2.ghash(I_acc, ST), "improver_after": I2.ghash(C, ST),
               "candidate_genome": copy.deepcopy(C),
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
        if log_dir:
            ctx.log.close(); ctx.log = old_log
            sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()
            row["log_file"], row["log_sha256"] = os.path.basename(lp), sha(lp)
            row["gate_log_file"], row["gate_log_sha256"] = os.path.basename(gp), sha(gp)
            row["improver_metrics"] = IM.metrics(open(lp), margin=I_acc_before["M"]["margin"])
        row["ops"] = o3 - o0
        row["wall_s"] = round(time.time() - t0, 1)
        row["peak_rss_kb"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        row["genome_after_decision"] = I_acc
        if log_extra:
            row.update(log_extra)
        reg.append(row)
        S_acc = S_g                       # the solver improved by the accepted improver is carried forward
    return reg, S_acc, I_acc


def make_yield_gate(yield_fn, delta, reps, memo=None, no_loss_rep=False):
    """Gate from yield (prereg §6.2 only): accept C only if mean over reps of Y(C) - Y(parent) >= delta.
    no_loss_rep=True adds "no rep with a loss", which is NOT in the preregistration (off by default).
    yield_fn(I, g, rep) -> float measured on gate data of generation g (common streams per rep).
    memo: optional dict shared across arms of one lineage. Under common random numbers Y is a deterministic
    function of (genome, batch g, rep), so a repeated (genome, g, rep) is looked up, not recomputed
    (suggested by c35cd0's budget: at G1 every arm's parent is G0+). This changes cost, never a decision;
    tests/test_campaign.py checks that memoised and fresh decisions are identical."""
    def Y(I, g, r):
        if memo is None:
            return yield_fn(I, g, r)
        k = (json.dumps(I, sort_keys=True, default=str), g, r)
        if k not in memo:
            memo[k] = yield_fn(I, g, r)
        return memo[k]

    def gate(C, P, g, S_g):
        dc = [Y(C, g, r) for r in range(reps)]
        dp = [Y(P, g, r) for r in range(reps)]
        diffs = [a - b for a, b in zip(dc, dp)]
        m = sum(diffs) / len(diffs)
        ok = m >= delta and (min(diffs) >= 0 if no_loss_rep else True)    # prereg §6.2: mean B_k >= delta only
        return {"accept": ok, "evidence": {"Y_candidate": dc, "Y_parent": dp, "mean_diff": m, "delta": delta, "reps": reps,
                                           "rule": "prereg 6.2 mean" + (" + no_loss_rep" if no_loss_rep else "")}}
    return gate


def write_register(path, lineage, reg, meta):
    json.dump({"lineage": lineage, "meta": meta, "generations": reg}, open(path, "w"), indent=1, default=str)


def export_run(outdir, I0, reg, meta=None):
    """Write one lineage's run in the layout tools/verify_rsi_evidence.py v2 (0aa395, d4afe4c) reads:
    generation_register.json {"generations": [...]}, G0_FREEZE.json, gates/G<k>.json, snapshots/<id>.json
    for every improver id (parents, accepted and rejected candidates)."""
    os.makedirs(os.path.join(outdir, "gates"), exist_ok=True)
    os.makedirs(os.path.join(outdir, "snapshots"), exist_ok=True)
    snaps = {gid(I0): I0}
    rows = []
    for r in reg:
        snaps[gid(r["candidate_genome"])] = r["candidate_genome"]
        snaps[gid(r["genome_after_decision"])] = r["genome_after_decision"]
        rows.append({k: v for k, v in r.items() if k not in ("candidate_genome", "genome_after_decision")})
        json.dump({"gen": r["gen"], "decision": r["decision"], "improver_before": r["improver_before"],
                   "improver_after": r["improver_after"], "evidence": r.get("gate"), "ops_gate": r.get("ops_gate"),
                   "gate_log_sha256": r.get("gate_log_sha256")},
                  open(os.path.join(outdir, "gates", f"G{r['gen']}.json"), "w"), indent=1, default=str)
    for k, v in snaps.items():
        json.dump(v, open(os.path.join(outdir, "snapshots", f"{k}.json"), "w"), sort_keys=True, indent=1)
    json.dump({"improver_hash": reg[0]["improver_before"] if reg else gid(I0)},
              open(os.path.join(outdir, "G0_FREEZE.json"), "w"), indent=1)
    json.dump({"meta": meta or {}, "generations": rows}, open(os.path.join(outdir, "generation_register.json"), "w"),
              indent=1, default=str)
    return sorted(snaps)
