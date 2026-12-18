"""Floor / gate-power analog on DEVELOPMENT tasks (asked for by c35cd0 and 0aa395, 18 Dec; development only).

Question: RSX-2 and the A2 gate batches keep a task only if the frozen reach_w can NOT reach it at 30k and CAN
at 120k. If gates evaluate at 30k, does S0 (and what an improver produces) solve ~0 of such tasks, so that a gate
cannot tell candidate from parent? Measured here on the development analog, with the SAME frozen reach_w
(sha256 86c7204c...) and the SAME 30k/120k criterion:
  A. reach_w on the 53 development tasks at 30,000 and at 120,000 -> analog set = not reachable at 30k AND
     reachable at 120k.
  B. On the analog set, for B_EVAL in {30k, 120k} (same instances for both budgets): solve rate of S0 and of the
     products of the G0+ improver (improve2 from S0 with B_IMP on REPS development streams), per rep; Y = product
     minus S0; per-cell ops -> fill = ops / budget.
Output OUT_DIR/floor.json (+ the reach_w outputs). Nothing here touches sealed data.
usage: python3 -I -B floor_analog.py ENGINE_DIR ITI1_CODE_DIR OUT_DIR [REPS] [N_INST] [B_IMP] [SEL] [LO,HI]
  SEL and LO,HI are for smoke tests only; the analog itself is the default: all 53 tasks, 30000,120000.
"""
import sys, os, io, json, copy, random, subprocess, hashlib, statistics as st, time
eng, iti, out = sys.argv[1], sys.argv[2], os.path.abspath(sys.argv[3])
REPS = int(sys.argv[4]) if len(sys.argv) > 4 else 4
N_INST = int(sys.argv[5]) if len(sys.argv) > 5 else 20
B_IMP = int(sys.argv[6]) if len(sys.argv) > 6 else 3_000_000
SEL = sys.argv[7] if len(sys.argv) > 7 else ""                 # smoke tests only: N (first N) or task ids "a,b"
LO, HI = (int(x) for x in (sys.argv[8] if len(sys.argv) > 8 else "30000,120000").split(","))   # smoke only
HERE = os.path.dirname(os.path.abspath(__file__))
REACH_W = os.path.join(HERE, "..", "tools", "reach_w.py")
REACH_W_SHA = "86c7204c7e160f74763abc4462a2d9d0c4365d32c26485fcb01773762c8d0064"
os.makedirs(out, exist_ok=True)
if hashlib.sha256(open(REACH_W, "rb").read()).hexdigest() != REACH_W_SHA:
    raise SystemExit("reach_w.py is not the frozen version")
sys.path.insert(0, eng); sys.path.insert(0, iti); sys.path.insert(0, HERE)
os.chdir(iti)
import run_iti1 as R
from cain.ksr81r import domains as D
from cain.meta_v3 import runner as RN
dev = R.dev_tasks(D, RN)
if SEL:
    dev = dev[:int(SEL)] if SEL.isdigit() else [t for t in dev if t in SEL.split(",")]

# A. reach_w on the development tasks, both budgets
specs = os.path.join(out, "dev_specs.py")
open(specs, "w").write("import run_iti1 as R\nfrom cain.ksr81r import domains as D\nfrom cain.meta_v3 import runner as RN\n"
                       f"SPECS = [dict(D.TASKS_BY_ID[t], id=t) for t in {dev!r}]\n")
reach = {}
for B in (LO, HI):
    o = os.path.join(out, f"reach_w_dev_{B}.jsonl")
    if not os.path.exists(o):
        env = dict(os.environ, PYTHONPATH=os.pathsep.join([eng, iti]))
        subprocess.run([sys.executable, "-I", "-B", REACH_W, eng, iti, specs, str(B), o, HERE], check=True, env=env, cwd=iti)
    reach[B] = {json.loads(l)["id"]: json.loads(l)["reachable"] for l in open(o)}
analog = sorted(t for t in dev if not reach[LO].get(t) and reach[HI].get(t))
summary = {"label": "DEVELOPMENT ANALOG (not confirmatory)", "reach_w_sha256": REACH_W_SHA, "dev_tasks": len(dev),
           "budgets": [LO, HI], "official_criterion": (LO, HI) == (30000, 120000),
           "reachable_lo": sum(map(bool, reach[LO].values())), "reachable_hi": sum(map(bool, reach[HI].values())),
           "analog_set": analog, "REPS": REPS, "N_INST": N_INST, "B_IMP": B_IMP}
if not analog:
    summary["result"] = f"analog set empty: no development task is unreachable at {LO} and reachable at {HI}"
    summary["reading"] = "UNDERPOWERED: no analog tasks; no conclusion about a 30k floor"
    json.dump(summary, open(os.path.join(out, "floor.json"), "w"), indent=1); raise SystemExit(0)

# B. S0 and G0+ products on the analog set at both budgets
import strategy as ST, meta as MT
import strategy_w as SW
import improver2 as I2
SW.activate()
I0 = I2.G0_genome(MT); I0["SM"]["space"] = "params+structure"
t0 = time.time()
prods = []
for r in range(REPS):
    c = R.Ctx(D, SW, dev, 81_000_000 + r, io.StringIO())
    p, _, ops = I2.improve2(c, copy.deepcopy(ST.G0), copy.deepcopy(I0), {}, random.Random(f"floor|{r}"), B_IMP, "Y", R, MT)
    prods.append(p)
cells = {}
for B in (LO, HI):
    rows = []
    for r in range(REPS):
        ce = R.Ctx(D, SW, analog, 82_000_000 + r, io.StringIO())
        inst = ce.instances("floor", N_INST)                     # same instances for both budgets (same seed, counter)
        s0 = I2.run_seq2(ce, copy.deepcopy(ST.G0), inst, B)
        pr = I2.run_seq2(ce, prods[r], inst, B)
        rows.append({"rep": r, "S0_solve": s0["solve"], "prod_solve": pr["solve"], "Y": pr["solve"] - s0["solve"],
                     "S0_fill": s0["ops"] / (N_INST * B), "prod_fill": pr["ops"] / (N_INST * B),
                     "S0_cells": s0["sts"], "prod_cells": pr["sts"]})
    sd = lambda k: st.stdev([x[k] for x in rows]) if len(rows) > 1 else None
    cells[str(B)] = {"reps": rows,
                     "S0_solve_mean": st.mean(x["S0_solve"] for x in rows), "S0_solve_sd": sd("S0_solve"),
                     "prod_solve_mean": st.mean(x["prod_solve"] for x in rows), "prod_solve_sd": sd("prod_solve"),
                     "Y_mean": st.mean(x["Y"] for x in rows), "Y_sd": sd("Y"),
                     "fill_mean": st.mean((x["S0_fill"] + x["prod_fill"]) / 2 for x in rows)}
summary.update({"by_budget": cells, "products_sha": [ST.shash(p)[:16] for p in prods], "wall_s": round(time.time() - t0)})
MIN_ANALOG = 8          # fixed before the run (c35cd0, 18 Dec): fewer analog tasks -> no floor conclusion
summary["reading"] = ("UNDERPOWERED: only %d analog tasks (< %d); no conclusion about a 30k floor" % (len(analog), MIN_ANALOG)
                      if len(analog) < MIN_ANALOG else "analog large enough to read (>= %d tasks)" % MIN_ANALOG)
json.dump(summary, open(os.path.join(out, "floor.json"), "w"), indent=1)
print(json.dumps({k: v for k, v in summary.items() if k != "by_budget"}))
for B, c in cells.items():
    print(B, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in c.items() if k != "reps"})
