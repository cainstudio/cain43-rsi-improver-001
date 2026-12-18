"""RSI-X FULL-SCALE DEVELOPMENT PILOT (development tasks only; NOT confirmatory; no sealed data anywhere).

Purpose: fill preregistration §9 with measured numbers before freezing. Runs the real campaign machinery
(engine/campaign.py: promotion gate, rollback, inheritance, per-generation logs, capability metrics, export
in verifier-v2 layout) at full development scale, and measures what the earlier, too-small pilot could not:
  * yield Y and its noise at full scale (B_DEV 20000, N_INST 20, B_IMP = ITI-1's ROUND_CAP)
  * how often self-modification proposes a successor, and how often the gate accepts it
  * the gate's error rates: every gate decision is compared with a TRUTH yield difference measured on
    TRUTH_REPS further, independent instance streams the gate never sees
    -> false promotion = accepted while truth <= 0; missed = rejected while truth >= delta
  * cost per generation (ops, CPU-s, wall, RSS)
Arms (both through the SAME gate):
  E       the improver's own self-modification (improve_meta2, common instances)
  RANDOM  random self-modification: same candidate generator, no judgement (random control)
Development gate data: generation g, rep r use instance seeds derived from (lineage, g, r), common to
candidate and parent (CRN); truth uses disjoint seeds. All tasks are the 53 development tasks.
Every number this produces is DEVELOPMENT evidence. Nothing here can support any ladder level.

usage: python3 -I -B pilot_full.py ENGINE_DIR ITI1_CODE_DIR OUT_DIR LINEAGE ARM [CONFIG_JSON]
"""
import sys, os, io, json, copy, random, time, resource, hashlib
eng, iti, outroot, L, ARM = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]
HERE = os.path.dirname(os.path.abspath(__file__))
CFG_DEFAULT = {"B_DEV": 20000, "N_INST": 20, "ROUND_CAP": 3_000_000, "META_ROUND_CAP": 1_500_000, "N_JUDGE": 20,
               "META_CANDS": 2, "GENS": 5, "B_IMP": 3_000_000, "N_YEVAL": 40, "GATE_REPS": 4, "TRUTH_REPS": 6,
               "DELTA": 0.025}
cfg = dict(CFG_DEFAULT)
if len(sys.argv) > 6:
    cfg.update(json.load(open(sys.argv[6])))
sys.path.insert(0, eng); sys.path.insert(0, iti); sys.path.insert(0, HERE)
outdir = os.path.abspath(os.path.join(outroot, f"L{L}_{ARM}"))
os.makedirs(os.path.join(outdir, "logs"), exist_ok=True)
os.chdir(iti)
import run_iti1 as R
R.CFG.update({k: cfg[k] for k in ("B_DEV", "N_INST", "ROUND_CAP", "META_ROUND_CAP", "N_JUDGE", "META_CANDS")})
from cain.ksr81r import domains as D
from cain.meta_v3 import runner as RN
import strategy as ST, meta as MT
import strategy_w as SW
import improver2 as I2, campaign as CP
SW.activate()
tasks = R.dev_tasks(D, RN)
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
code = {f: sha(os.path.join(HERE, f)) for f in ("pilot_full.py", "campaign.py", "improver2.py", "improver_metrics.py", "strategy_w.py")}
code.update({f: sha(os.path.join(iti, f)) for f in ("run_iti1.py", "strategy.py", "meta.py")})
json.dump({"lineage": L, "arm": ARM, "cfg": cfg, "code_sha256": code, "python": sys.version, "label": "DEVELOPMENT PILOT"},
          open(os.path.join(outdir, "config.json"), "w"), indent=1)
ops_eval = [0]


def Y(I, stream):
    """Yield of improver I from the fixed S0 with budget B_IMP, minus S0, on N_YEVAL dev instances.
    stream fixes both the improvement randomness and the evaluation instances (common to every I)."""
    c = R.Ctx(D, SW, tasks, stream, io.StringIO())
    prod, _, ops = I2.improve2(c, copy.deepcopy(ST.G0), copy.deepcopy(I), {}, random.Random(f"y|{stream}"), cfg["B_IMP"], "Y", R, MT)
    c2 = R.Ctx(D, SW, tasks, stream + 7_000_000, io.StringIO())
    ev = c2.instances("yeval", cfg["N_YEVAL"])
    a = I2.run_seq2(c2, prod, ev, cfg["B_DEV"])["solve"]
    b = I2.run_seq2(c2, copy.deepcopy(ST.G0), ev, cfg["B_DEV"])["solve"]
    ops_eval[0] += c.ops + c2.ops
    return a - b


gate_stream = lambda g, r: 10_000_000 + L % 100_000 * 1000 + g * 10 + r            # gate data, generation g
truth_stream = lambda g, r: 50_000_000 + L % 100_000 * 1000 + g * 10 + r           # disjoint: never seen by the gate
memo = {}
gate = CP.make_yield_gate(lambda I, g, r: Y(I, gate_stream(g, r)), cfg["DELTA"], cfg["GATE_REPS"], memo)
truth_f = open(os.path.join(outdir, "truth.jsonl"), "w")


def gate_with_truth(C, P, g, S_g):
    o = ops_eval[0]
    v = gate(C, P, g, S_g)
    ctx.ops += ops_eval[0] - o            # the gate's cost is charged to the lineage (register ops_gate)
    o = ops_eval[0]                       # truth below is measurement overhead, recorded separately
    tc = [Y(C, truth_stream(g, r)) for r in range(cfg["TRUTH_REPS"])]
    tp = [Y(P, truth_stream(g, r)) for r in range(cfg["TRUTH_REPS"])]
    td = sum(a - b for a, b in zip(tc, tp)) / len(tc)
    truth_f.write(json.dumps({"gen": g, "accept": v["accept"], "gate_mean_diff": v["evidence"]["mean_diff"],
                              "truth_mean_diff": td, "truth_C": tc, "truth_P": tp,
                              "false_promotion": v["accept"] and td <= 0, "missed": (not v["accept"]) and td >= cfg["DELTA"],
                              "ops_truth": ops_eval[0] - o}) + "\n"); truth_f.flush()
    return v


def random_meta(ctx, S, I, hist, rng, tag, R_, MT_, crn=False):
    """RANDOM arm: the same candidate generator, no judgement (each draw kept with p = 1/2)."""
    best = I
    for _ in range(I["SM"]["n_cands"] or R.CFG["META_CANDS"]):
        if best["SM"]["space"] == "params+structure" and rng.random() < 0.5:
            Ic = I2.apply_struct_edit(best, I2.random_struct_edit(best, rng, MT), MT)
        else:
            Mc = MT.apply_meta_edit(best["M"], MT.random_meta_edit(rng))
            Ic = None if Mc is None else {**copy.deepcopy(best), "M": Mc}
        if Ic is not None and rng.random() < 0.5:
            best = Ic
    return best


if ARM == "RANDOM":
    CP.I2.improve_meta2 = random_meta
elif ARM != "E":
    raise SystemExit("ARM must be E or RANDOM")

I0 = I2.G0_genome(MT); I0["SM"]["space"] = "params+structure"
ctx = R.Ctx(D, SW, tasks, 500000 + L, io.StringIO())
t0 = time.time()
y0 = [Y(I0, gate_stream(0, r)) for r in range(cfg["GATE_REPS"])]          # G0+ yield and its noise
reg, S, I = CP.run_lineage(ctx, copy.deepcopy(ST.G0), I0, cfg["GENS"], gate_with_truth, R, MT, ST,
                           random.Random(f"pilotfull|{L}|{ARM}"), log_extra={"arm": ARM, "lineage": L},
                           log_dir=os.path.join(outdir, "logs"))
truth_f.close()
for r in reg:
    if r.get("log_file"):
        for k in ("log_file", "gate_log_file"):
            r[k] = "logs/" + r[k]
CP.export_run(outdir, I0, reg, meta={"label": "DEVELOPMENT PILOT, not confirmatory", "lineage": L, "arm": ARM, "cfg": cfg})
json.dump({"lineage": L, "arm": ARM, "Y_G0plus": y0, "ops_lineage": ctx.ops, "ops_eval": ops_eval[0],
           "cpu_s": resource.getrusage(resource.RUSAGE_SELF).ru_utime, "wall_s": round(time.time() - t0, 1),
           "peak_rss_kb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, "memo_entries": len(memo)},
          open(os.path.join(outdir, "summary.json"), "w"), indent=1)
open(os.path.join(outdir, "DONE"), "w").write("ok\n")
