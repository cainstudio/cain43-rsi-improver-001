#!/usr/bin/env python3
"""PS2 (b731b1): does a better meta-level EVALUATION METHOD make the meta-improver produce better VALIDATED improver
changes, at matched meta compute?  (Second-order question on the PS1 public substrate; not the private RSI-X engine.)

Per lineage L, starting from G0 (exp1.G0P), one meta round per arm, all arms sharing the same meta RNG stream:
  SINGLE       improver3 meta round, original judge (incumbent + 4 candidates, 1 seed, 12 instances, best strict >)
  RECHECK      improver3 meta round, two-stage judge (incumbent + 2 screened; the winner must beat the incumbent again on
               a fresh seed and fresh instances); <= the same number of product runs as SINGLE
  RANDOM_EDIT  one applicable hypothesis drawn by the default weights and applied without any judging (control)
  NONE         no meta round (keeps G0)
Then, for each arm's chosen improver J (skipped, effect exactly 0, if J behaves as G0):
  PROMOTION    the system's own promotion test: sequential paired gate SEQ_8_16_32 on gate seeds 0..31
               (accept iff mean - 2.289 se > 0 and mean >= 0.02; futility iff mean + 2.289 se < 0.03)
  AUDIT        independent measurement on 16 audit seeds 1000..1015 that the gate never saw
Primary per-lineage outcome ("validated yield"): AUDIT effect of the improver the arm ends with after PROMOTION
(G0 if not promoted, so 0). All Y measurements are exp1.Y (one improve2 round from S0, cap 400k, 48 fresh IN instances).
Every op is counted. HELDOUT is never read. All mechanisms here are HUMAN-DESIGNED (b731b1); see provenance in output.
    python3 -I -B ps2.py run OUTDIR LINEAGE_ID      -> OUTDIR/<LINEAGE_ID>.json (skipped if present)"""
import copy, io, json, os, random, resource, statistics, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(ROOT, "engine")); sys.path.insert(0, HERE)
import ps1, improver2 as I2, improver3 as I3, exp1

R, MT, ST = ps1.R, ps1.MT, ps1.ST
ARMS = ("SINGLE", "RECHECK", "RANDOM_EDIT", "NONE")
LOOKS, Z, DELTA, MIN_MEAN = (8, 16, 32), 2.289, 0.03, 0.02
AUDIT_SEEDS = tuple(range(1000, 1016))
bhash = exp1.bhash


def Y(L, I, s):
    y = exp1.Y(f"ps2-{L}", I, f"T{s}|x", "IN")
    return y["solve"], y["improve_ops"] + y["eval_ops"]


def meta_round(L, arm, G0):
    ctx = ps1.Ctx(f"ps2-{L}", io.StringIO()); ctx.ctr = 0; ctx.ops = 0
    rng = random.Random(f"{L}|ps2-meta")
    if arm == "NONE":
        return copy.deepcopy(G0), {"arm": arm}, 0
    if arm == "RANDOM_EDIT":
        I = copy.deepcopy(G0); I.setdefault("H", I3.H0(MT))
        H = I3.hypotheses(MT)
        stats_stub = {"acc_reject": 0.5, "margin": I["M"]["margin"], "type_spread": 1.0, "proposer": I["M"]["proposer"], "cap_hit": True,
                      "n_tried": 12, "n_props": I["M"]["n_props"], "pos_rate": 0.4, "F_on": I["F"]["on"], "frac_budget": 0.5,
                      "frac_exhausted": 0.5, "repeat_combos": 1, "k_max": I["M"]["k_max"], "greedy_chain": I["M"]["greedy_chain"]}
        names = sorted(H); rng.shuffle(names)
        for h in names:                                    # first hypothesis that yields a changed improver; no judging
            kind, e = H[h][1](I, stats_stub, rng); J = I3._apply(I, kind, e, MT)
            if J is not None:
                return J, {"arm": arm, "hypothesis": h, "edit": [kind, e]}, 0
        return I, {"arm": arm, "hypothesis": None}, 0
    I = copy.deepcopy(G0); I["SM"] = {**I["SM"], "judge": "single" if arm == "SINGLE" else "recheck"}
    J, rec = I3.improve_meta3(ctx, ps1.S0, I, {}, rng, "ps2", R, MT, learn=False)
    J = copy.deepcopy(J); J["SM"] = {k: v for k, v in J["SM"].items() if k != "judge"}   # judge mode is meta-level only
    return J, {"arm": arm, "meta3_round": rec["meta3_round"], "judge": rec["judge"]}, ctx.ops


def seq_gate(diffs_by_seed):
    """diffs_by_seed: callable s -> C-P solve difference (paired). Returns decision and the looks taken."""
    xs, looks = [], []
    for n in LOOKS:
        xs += [diffs_by_seed(s) for s in range(len(xs), n)]
        m = statistics.fmean(xs); se = statistics.stdev(xs) / n ** 0.5
        looks.append({"n": n, "mean": round(m, 5), "se": round(se, 5)})
        if m - Z * se > 0 and m >= MIN_MEAN: return "PROMOTED", looks
        if m + Z * se < DELTA: return "REJECTED_FUTILITY", looks
    return "REJECTED_MAX_N", looks


def run(outdir, L):
    path = os.path.join(outdir, f"{L}.json")
    if os.path.exists(path): print("exists", path); return
    t0 = time.time(); G0 = exp1.G0P()
    cache, ops = {}, {"meta": {}, "gate": {}, "audit": {}}

    def y(I, s, bucket, arm):
        key = (bhash(I), s)
        if key not in cache: cache[key] = Y(L, I, s); ops[bucket][arm] = ops[bucket].get(arm, 0) + cache[key][1]
        return cache[key][0]
    arms = {}
    for arm in ARMS:
        J, mrec, mops = meta_round(L, arm, G0); ops["meta"][arm] = mops
        changed = bhash(J) != bhash(G0)
        row = {"meta": mrec, "changed": changed, "chosen_bhash": bhash(J), "chosen": J}
        if changed:
            dec, looks = seq_gate(lambda s: y(J, s, "gate", arm) - y(G0, s, "gate", "G0_shared"))
            aud = [y(J, s, "audit", arm) - y(G0, s, "audit", "G0_shared") for s in AUDIT_SEEDS]
            row.update({"promotion": dec, "gate_looks": looks, "audit_diff_chosen": aud,
                        "audit_mean_chosen": round(statistics.fmean(aud), 5)})
            row["validated_yield"] = row["audit_mean_chosen"] if dec == "PROMOTED" else 0.0
        else:
            row.update({"promotion": "NO_CHANGE", "gate_looks": [], "audit_diff_chosen": [0.0] * len(AUDIT_SEEDS),
                        "audit_mean_chosen": 0.0, "validated_yield": 0.0})
        arms[arm] = row
    ru = resource.getrusage(resource.RUSAGE_SELF)
    out = {"lineage": L, "study": "PS2", "arms": arms, "ops": ops, "cfg": {"looks": LOOKS, "z": Z, "delta": DELTA, "min_mean": MIN_MEAN,
           "audit_seeds": AUDIT_SEEDS, "CFG": exp1.CFG, "N_EVAL": exp1.N_EVAL}, "g0_bhash": bhash(G0),
           "provenance": {"SINGLE": "improver3 judge, HUMAN-DESIGNED (b731b1)", "RECHECK": "two-stage judge, HUMAN-DESIGNED (b731b1)",
                          "SEQ gate": "HUMAN-DESIGNED (b731b1), chosen on R3 simulation", "hypotheses H1-H10": "HUMAN_AUTHORED"},
           "wall_s": round(time.time() - t0, 1), "cpu_s": round(ru.ru_utime + ru.ru_stime, 1)}
    tmp = path + ".tmp"; json.dump(out, open(tmp, "w"), default=str); os.replace(tmp, path)
    print(L, {a: (r["promotion"], r["audit_mean_chosen"], r["validated_yield"]) for a, r in arms.items()}, out["wall_s"], "s")


if __name__ == "__main__":
    if sys.argv[1] == "run": os.nice(15); run(sys.argv[2], sys.argv[3])
