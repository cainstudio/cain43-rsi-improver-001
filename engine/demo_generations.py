"""ENGINEERING DEMO, NOT EVIDENCE. Development tasks only; tiny budgets; no held-out data; no controls.
Shows that self-modification in improver2 can change the improver's own components (D, X, F, SM, M) across
generations, with a diff and a provenance class for every change.

Start: G0+ = G0 genome with SM space "params+structure" (HUMAN_AUTHORED opening of the structural space;
pure G0 can only edit ITI-1's parameters and never reaches its own structure).
Each generation k: (1) improve2 improves the strategy S with the current improver I;
(2) improve_meta2 lets I modify I (candidates from I's own SM space, judged by what they produce).
usage: python3 -I -B demo_generations.py ENGINE_DIR ITI1_CODE_DIR OUT_JSON [GENS] [SEED] [crn|nocrn]"""
import sys, os, io, json, copy, random
eng, iti, out = sys.argv[1:4]
GENS = int(sys.argv[4]) if len(sys.argv) > 4 else 3
SEED = sys.argv[5] if len(sys.argv) > 5 else "demo"
CRN = (sys.argv[6] if len(sys.argv) > 6 else "crn") == "crn"
sys.path.insert(0, eng); sys.path.insert(0, iti); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(iti)
import run_iti1 as R
R.CFG.update({"B_DEV": 3000, "N_INST": 6, "ROUND_CAP": 300_000, "META_ROUND_CAP": 120_000, "N_JUDGE": 6, "META_CANDS": 4})
from cain.ksr81r import domains as D
from cain.meta_v3 import runner as RN
import strategy as ST, meta as MT
import improver2 as I2


def diff(a, b, path=""):
    out = []
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            out += diff(a.get(k), b.get(k), f"{path}/{k}")
    elif a != b:
        out.append({"path": path, "before": a, "after": b})
    return out


tasks = R.dev_tasks(D, RN)
log = io.StringIO()
ctx = R.Ctx(D, ST, tasks, 880000, log)
I = I2.G0_genome(MT); I["SM"]["space"] = "params+structure"
S, hist, gens = copy.deepcopy(ST.G0), {}, []
rng = random.Random(SEED)
for g in range(1, GENS + 1):
    ops0 = ctx.ops
    S2, acc, _ = I2.improve2(ctx, S, I, hist, rng, R.CFG["ROUND_CAP"], f"G{g}", R, MT)
    I2_ = I2.improve_meta2(ctx, S2, I, hist, rng, f"G{g}meta", R, MT, crn=CRN)
    d = diff(I, I2_)
    gens.append({"gen": g, "improver_before": I2.ghash(I, ST), "improver_after": I2.ghash(I2_, ST),
                 "strategy_edits_accepted": acc, "improver_diff": d,
                 "provenance": "AI_DISCOVERED_RECOMBINATION (chosen by the improver's own self-modification step from human-authored edit primitives)" if d else "no change",
                 "ops": ctx.ops - ops0})
    print(json.dumps({"gen": g, "S_edits": len(acc), "improver_changes": d}, default=str), flush=True)
    S, I = S2, I2_
json.dump({"label": "ENGINEERING DEMO, NOT EVIDENCE: development tasks, tiny budgets, no controls, no held-out evaluation",
           "start": "G0+ (G0 genome with SM space params+structure; HUMAN_AUTHORED)", "config": R.CFG, "seed": SEED, "crn": CRN,
           "generations": gens, "final_improver": I, "final_strategy": S,
           "log_rows": log.getvalue().count("\n")}, open(out, "w"), indent=1, default=str)
