"""CAIN_RECURSIVE_IMPROVER_IMPROVEMENT_001: DEVELOPMENT PILOT (not confirmatory; no held-out data).

Purpose (preregistration §9): measure, on development tasks only, the quantities the confirmatory design
needs before it can be frozen: yield variance, the noise of the self-modification judgement, the
false-promotion rate of a gate, headroom, and the cost per generation. Results are reported whatever they
show; nothing here is evidence for or against RSI.

Per lineage seed and arm, generations G1..GENS:
  S_g      = improve2(S_{g-1}, I_{g-1})                 (solver improvement, outcome A)
  I_g      = improve_meta2(S_g, I_{g-1}, crn=True)      (the improver modifies itself)
  Y(I_g)   = yield: improve2 from the FIXED S0 with budget B_IMP on a fixed yield stream, product
             evaluated on N_YEVAL fixed development eval instances, minus S0 on the same instances
             (outcome B uses Y; it cannot rise by inheriting a better solver)
  Y is measured on REPS independent yield streams, to estimate its noise.
Arms:
  E       self-modification judged by what the candidate produces (common instances)
  RANDOM  same candidate draws, accepted with probability 1/2 without judgement (random self-modification)
Start: G0+ = G0 genome, SM space params+structure, widened language (dsl-core-1) available to the
strategy edits (HUMAN_AUTHORED). S0 = ITI-1's G0 strategy.
usage: python3 -I -B pilot_recursive.py ENGINE_DIR ITI1_CODE_DIR OUT_JSONL SEEDS(comma) [GENS]"""
import sys, os, io, json, copy, random, time
eng, iti, out = sys.argv[1:4]
SEEDS = [int(x) for x in sys.argv[4].split(",")]
GENS = int(sys.argv[5]) if len(sys.argv) > 5 else 5
sys.path.insert(0, eng); sys.path.insert(0, iti); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(iti)
import run_iti1 as R
R.CFG.update({"B_DEV": 3000, "N_INST": 6, "ROUND_CAP": 200_000, "META_ROUND_CAP": 80_000, "N_JUDGE": 6, "META_CANDS": 3})
B_IMP, N_YEVAL, REPS = 200_000, 20, 2
from cain.ksr81r import domains as D
from cain.meta_v3 import runner as RN
import strategy as ST, meta as MT
import strategy_w as SW
import improver2 as I2
SW.activate()
tasks = R.dev_tasks(D, RN)
f = open(out, "a")


def yield_of(I, L, rep):
    """Y(I): what I produces from S0 with B_IMP; common yield/eval streams for every improver of a lineage."""
    c = R.Ctx(D, SW, tasks, 600000 + L * 10 + rep, io.StringIO())
    prod, _, ops = I2.improve2(c, copy.deepcopy(ST.G0), copy.deepcopy(I), {}, random.Random(f"y|{L}|{rep}"), B_IMP, "Y", R, MT)
    c2 = R.Ctx(D, SW, tasks, 700000 + L * 10 + rep, io.StringIO())
    ev = c2.instances("yeval", N_YEVAL)
    a = I2.run_seq2(c2, prod, ev, R.CFG["B_DEV"])["solve"]
    b = I2.run_seq2(c2, copy.deepcopy(ST.G0), ev, R.CFG["B_DEV"])["solve"]
    return a - b, ops, ST.shash(prod)[:12]


def random_meta(ctx, S, I, hist, rng, tag):
    """RANDOM control: same candidate generator, accepted with p = 1/2, no judgement, no ops spent judging."""
    best = I
    for c in range(I["SM"]["n_cands"] or R.CFG["META_CANDS"]):
        if best["SM"]["space"] == "params+structure" and rng.random() < 0.5:
            e = I2.random_struct_edit(best, rng, MT); Ic = I2.apply_struct_edit(best, e, MT)
        else:
            e = MT.random_meta_edit(rng); Mc = MT.apply_meta_edit(best["M"], e)
            Ic = None if Mc is None else {**copy.deepcopy(best), "M": Mc}
        if Ic is not None and rng.random() < 0.5:
            best = Ic
    return best


for L in SEEDS:
    for arm in ("E", "RANDOM"):
        ctx = R.Ctx(D, SW, tasks, 500000 + L, io.StringIO())
        I = I2.G0_genome(MT); I["SM"]["space"] = "params+structure"
        S, hist = copy.deepcopy(ST.G0), {}
        rng = random.Random(f"pilot|{L}|{arm}")
        t0 = time.time()
        ys = [yield_of(I, L, r) for r in range(REPS)]
        f.write(json.dumps({"lineage": L, "arm": arm, "gen": 0, "improver": I2.ghash(I, ST), "genome": I,
                            "Y": [y[0] for y in ys], "Y_products": [y[2] for y in ys], "wall_s": round(time.time() - t0)}) + "\n"); f.flush()
        for g in range(1, GENS + 1):
            t0 = time.time(); o0 = ctx.ops
            S2, acc, _ = I2.improve2(ctx, S, I, hist, rng, R.CFG["ROUND_CAP"], f"G{g}", R, MT)
            o1 = ctx.ops
            In = I2.improve_meta2(ctx, S2, I, hist, rng, f"G{g}meta", R, MT, crn=True) if arm == "E" else random_meta(ctx, S2, I, hist, rng, f"G{g}meta")
            o2 = ctx.ops
            ys = [yield_of(In, L, r) for r in range(REPS)]
            changed = json.dumps(In, sort_keys=True) != json.dumps(I, sort_keys=True)
            f.write(json.dumps({"lineage": L, "arm": arm, "gen": g, "parent": I2.ghash(I, ST), "improver": I2.ghash(In, ST),
                                "improver_changed": changed, "genome": In, "S_edits_accepted": acc, "S_hash": ST.shash(S2)[:12],
                                "S_has_dsl": "dsl" in S2["phases"], "ops_improve": o1 - o0, "ops_selfmod": o2 - o1,
                                "Y": [y[0] for y in ys], "Y_products": [y[2] for y in ys], "wall_s": round(time.time() - t0)}, default=str) + "\n"); f.flush()
            print(json.dumps({"L": L, "arm": arm, "g": g, "changed": changed, "S_edits": len(acc), "Y": [round(y[0], 3) for y in ys],
                              "wall": round(time.time() - t0)}), flush=True)
            S, I = S2, In
