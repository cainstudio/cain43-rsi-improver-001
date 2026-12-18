#!/usr/bin/env python3
"""RSI-X G0+ -> G5 compute budget (c35cd0, 18 Dec 2026). Costs only; no ITI-1 outcome is read.
Measured inputs: ITI-1 build/*.log (meta_ops, cpu_s, t) for the 4 finished arm builds (E_FULL, D_SELF_S x 2 lineages).
Everything else is a stated ASSUMPTION; change it on the command line:  python3 budget.py key=value ...
"""
import json, sys, glob, statistics as st

ITI = "/root/cain-work/iti1-b5544a-20261218/build"
rows = [json.loads(l) for f in sorted(glob.glob(f"{ITI}/L*.log")) for l in open(f) if l.startswith("{")]
E = [r for r in rows if r["arm"] == "E_FULL"]; D = [r for r in rows if r["arm"] == "D_SELF_S"]
GENS_ITI = 4
rate = [r["meta_ops"] / r["cpu_s"] for r in rows]
imp = [r["meta_ops"] / GENS_ITI for r in D]                       # improve round only (S edits), ROUND_CAP 3M
meta = [(e["meta_ops"] - d["meta_ops"]) / GENS_ITI for e in E for d in D if d["lineage"] == e["lineage"]]
# wall: E_FULL ends at t (from build start); two lineages built in parallel
core_share = [e["cpu_s"] / e["t"] for e in E] + [(d["cpu_s"]) / (d["t"] - e["t"]) for e in E for d in D if d["lineage"] == e["lineage"]]

P = dict(
    RATE=st.mean(rate),                 # ops per CPU-second (measured)
    IMPROVE=st.mean(imp),               # ops per improve round (measured, ITI-1 ROUND_CAP 3,000,000)
    META_PER_CAND=st.mean(meta) / 2,    # ops per self-mod candidate judged (measured, ITI-1: 2 cands, cap 1.5M, 20 judge inst)
    CANDS=2,                            # ASSUMPTION: self-mod candidates per generation (ITI-1 value)
    REPS=4,                             # ASSUMPTION: gate reps (make_yield_gate reps)
    B_IMP=3_000_000,                    # ASSUMPTION: yield improvement budget = one improve round
    Y_TASKS=20, Y_SEEDS=4,              # ASSUMPTION: confirmation batch size (0aa395 batches of 20) x eval seeds
    B_EVAL=30_000,                      # ASSUMPTION: ITI-1 B_EVAL; RSX-2 reach criterion is 120,000 (run with B_EVAL=120000)
    EVAL_FILL=1.0,                      # ASSUMPTION: fraction of eval budget used per cell (1.0 = upper bound; ITI-1 eval not yet measured)
    GENS=5, ABLATE=3, FINAL_TASKS=40,   # ASSUMPTION: G1..G5; number of new mechanisms to ablate; RSX-2 final size
    M_REP=4,                            # ASSUMPTION: outcome C replicate SM draws per generation (prereg R1 "m", not yet set)
    SHARE=st.mean(core_share),          # measured: CPU-s per wall-s per process during ITI-1 (2 procs + other load)
    PROCS=2,                            # this box: 2 cores, one heavy job
    CLOUD_VCPU=32, PRICE_LO=0.02, PRICE_HI=0.05,   # ASSUMPTION: cloud vCPU count, USD per vCPU-hour (check the provider)
)
for a in sys.argv[1:]:
    k, v = a.split("="); P[k] = type(P[k])(float(v)) if isinstance(P[k], float) else int(float(v))

def Y():      # one yield measurement: improve from S0 with B_IMP, evaluate product (S0's own score cached per batch)
    return P["B_IMP"] + P["Y_TASKS"] * P["Y_SEEDS"] * P["B_EVAL"] * P["EVAL_FILL"]
def Y_EVAL():  # the sealed-evaluation part of one yield measurement
    return P["Y_TASKS"] * P["Y_SEEDS"] * P["B_EVAL"] * P["EVAL_FILL"]
def gen_full(cands=None):   # improve + self-mod + gate (candidate and parent, REPS each)
    c = P["CANDS"] if cands is None else cands
    return P["IMPROVE"] + c * P["META_PER_CAND"] + 2 * P["REPS"] * Y()
def final_eval():           # one improver's yield on RSX-2, REPS streams
    return P["REPS"] * (P["B_IMP"] + P["FINAL_TASKS"] * P["Y_SEEDS"] * P["B_EVAL"] * P["EVAL_FILL"])

G = P["GENS"]; selfmod_E = G * P["CANDS"] * P["META_PER_CAND"]
# per lineage, ops for each §5 arm (G1..G5 plus its final RSX-2 evaluation)
arms = (# ARMS-BEGIN
{
 "12 E_FULL":                         G * gen_full() + final_eval(),
 "4s RANDOM_SELF_MOD_SELECTED":       G * gen_full() + final_eval(),
 "11 COMPONENT_ONLY_<c> x5":          5 * (G * gen_full() + final_eval()),
 "8 ABLATE_<mech> x ABLATE":          P["ABLATE"] * (G * gen_full() + final_eval()),
 "9a SHUFFLED_HISTORY":               G * gen_full() + final_eval(),
 "9b MISLEADING_FEEDBACK":            G * gen_full() + final_eval(),
 "6 EXTRA_SEARCH (per gen, gate 3)":  G * P["REPS"] * (Y() + selfmod_E / G) + final_eval(),
 "13 MEMORY_CLEARED + SHUFFLED":      2 * G * P["REPS"] * Y() + 2 * final_eval(),
 "2 PREV_GEN_UNMODIFIED":             G * P["REPS"] * Y(),
 "3 ONE_SHOT_POOLED":                 selfmod_E + P["REPS"] * Y() + final_eval(),
 "10 BEST_STATIC":                    selfmod_E + final_eval(),
 "4 RANDOM_SELF_MOD (unjudged)":      G * (P["IMPROVE"] + P["REPS"] * Y()) + final_eval(),
 "5 RANDOM_STRUCTURAL":               G * (P["IMPROVE"] + P["REPS"] * Y()) + final_eval(),
 "1 FROZEN_G0":                       final_eval(),
 "7 HUMAN_DESIGNED":                  final_eval(),
 # added after the third prereg reading (T7): P3's outcome C and §8b's G0_CUMULATIVE_k
 "P3 outcome C (m SM draws on G0)":   G * P["M_REP"] * (P["CANDS"] * P["META_PER_CAND"] + P["REPS"] * Y()),
 "R retention (E + RSMS)":            2 * sum((k - 1) * P["REPS"] * Y_EVAL() for k in range(1, G + 1)),
 "R retention (other gated arms x10)": 10 * sum((k - 1) * P["REPS"] * Y_EVAL() for k in range(1, G + 1)),
 "8b G0_CUMULATIVE_k":                sum(P["REPS"] * (Y() + k * (P["IMPROVE"] + P["CANDS"] * P["META_PER_CAND"])) for k in range(1, G + 1)),
}
# ARMS-END
)
core = ["R retention (E + RSMS)", "P3 outcome C (m SM draws on G0)", "8b G0_CUMULATIVE_k", "12 E_FULL", "4s RANDOM_SELF_MOD_SELECTED", "6 EXTRA_SEARCH (per gen, gate 3)", "3 ONE_SHOT_POOLED", "1 FROZEN_G0", "7 HUMAN_DESIGNED", "2 PREV_GEN_UNMODIFIED"]
cpu_h = lambda ops: ops / P["RATE"] / 3600
_fill = P["EVAL_FILL"]; P["EVAL_FILL"] = 0.0
G_ = G
arms_dev = {k: v for k, v in eval(compile(open(__file__).read().split("# ARMS-BEGIN")[1].split("# ARMS-END")[0], "arms", "eval")).items()}
P["EVAL_FILL"] = _fill
box_wall_h = lambda ops: cpu_h(ops) / (P["PROCS"] * P["SHARE"])
out = {"params": P, "measured": {"rate_each": rate, "improve_each": imp, "meta_per_gen_each": meta, "core_share_each": core_share},
       "per_gen_ops": {"Y": Y(), "gen_full": gen_full(), "of_which_gate": 2 * P["REPS"] * Y()},
       "per_lineage_arm_ops": arms, "plans": {}}
for name, keys in (("FULL_§5", list(arms)), ("CORE", core)):
    per_l = sum(arms[k] for k in keys)
    for L in (4, 6, 8):
        ops = per_l * L; ch = cpu_h(ops)
        crit = cpu_h(G * gen_full() + final_eval())          # longest single chain: one lineage of one self-modifying arm (gens are sequential)
        cloud_wall = max(ch / P["CLOUD_VCPU"], crit)        # uncontended cloud cores at this box's per-core op rate
        miami = (per_l - sum(arms_dev[k] for k in keys)) * L
        mh = cpu_h(miami)
        out["plans"][f"{name} L={L}"] = {"miami_sealed_cpu_h": round(mh, 1),
            "miami_wall_d_at_0.73x2": round(mh / (2 * 0.73) / 24, 1), "miami_wall_d_at_0.95x2": round(mh / (2 * 0.95) / 24, 1),
            "cloud_dev_cpu_h": round(ch - mh, 1),"ops": ops, "cpu_h": round(ch, 1), "box_wall_h": round(box_wall_h(ops), 1),
            "box_wall_days": round(box_wall_h(ops) / 24, 1), "cloud_wall_h": round(cloud_wall, 1),
            "cloud_usd": [round(ch * P["PRICE_LO"]), round(ch * P["PRICE_HI"])]}
json.dump(out, sys.stdout, indent=1, default=float)
