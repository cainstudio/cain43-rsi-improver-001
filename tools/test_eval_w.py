"""eval_w.py (CLI, separate process) == in-process evaluation (improver2.run_seq2) on development tasks.
usage: python3 -I -B test_eval_w.py ENGINE_DIR ITI1_CODE_DIR WORK_DIR"""
import sys, os, io, json, copy, hashlib, subprocess
eng, iti, work = sys.argv[1], sys.argv[2], os.path.abspath(sys.argv[3])
HERE = os.path.dirname(os.path.abspath(__file__)); ENG2 = os.path.join(HERE, "..", "engine")
sys.path.insert(0, eng); sys.path.insert(0, iti); sys.path.insert(0, ENG2)
os.makedirs(work, exist_ok=True); os.chdir(iti)
import run_iti1 as R
from cain.ksr81r import domains as D
from cain.meta_v3 import runner as RN
import strategy as ST, strategy_w as SW, improver2 as I2
SW.activate()
fails = 0
def check(n, ok):
    global fails; fails += not ok; print(("PASS " if ok else "FAIL ") + n)

TASKS = [("seq_prefix_sum", "A"), ("alg_sum_all", "C"), ("seq_running_max", "A"), ("dyn_cusum_pos", "C"), ("nb_state_span", "A")]
specs = os.path.join(work, "evalw_specs.py")
open(specs, "w").write("import run_iti1 as R\nfrom cain.ksr81r import domains as D\nfrom cain.meta_v3 import runner as RN\nR.dev_tasks(D, RN)\nSPECS = [dict(D.TASKS_BY_ID[t], id=t, category=c) for t, c in %r]\n" % TASKS)
S_g0 = copy.deepcopy(ST.G0)
S_dsl = copy.deepcopy(ST.G0); S_dsl["phases"] = ["dsl"] + S_dsl["phases"]; S_dsl["shares"] = [1.0] + S_dsl["shares"]
canon = lambda x: json.dumps(x, sort_keys=True, separators=(",", ":"))
seed_of = lambda b, r, t: int(hashlib.sha256(f"evalw|{b}|{r}|{t}".encode()).hexdigest()[:12], 16)
for name, S in (("G0", S_g0), ("G0+dsl", S_dsl)):
    sj = os.path.join(work, f"S_{name}.json"); open(sj, "w").write(canon(S))
    for rep in (0, 1):
        for cat in (None, "C"):
            cli = json.loads(subprocess.run([sys.executable, "-I", "-B", os.path.join(HERE, "eval_w.py"), eng, iti, specs, sj,
                                             "30000", "batchT", str(rep), cat or "-", ENG2], capture_output=True, text=True, check=True).stdout)
            inst = [(t, seed_of("batchT", rep, t)) for t, c in TASKS if cat is None or c == cat]
            ctx = R.Ctx(D, SW, [t for t, _ in TASKS], 1, io.StringIO())
            ref = I2.run_seq2(ctx, json.loads(canon(S)), inst, 30000)
            same = (abs(cli["solve_rate"] - ref["solve"]) < 1e-12 and cli["ops"] == ref["ops"]
                    and [(p["status"], p["ops"]) for p in cli["per_task"]] == [tuple(x) for x in ref["sts"]])
            check(f"{name} rep {rep} category {cat or 'all'}: CLI == in-process (solve {cli['solve_rate']:.2f}, ops {cli['ops']})", same)
    check(f"{name}: JSON round trip keeps the strategy identical", json.loads(canon(S)) == S)
r0 = json.loads(subprocess.run([sys.executable, "-I", "-B", os.path.join(HERE, "eval_w.py"), eng, iti, specs, os.path.join(work, "S_G0.json"),
                                "30000", "batchT", "0", "-", ENG2], capture_output=True, text=True, check=True).stdout)
r1 = json.loads(subprocess.run([sys.executable, "-I", "-B", os.path.join(HERE, "eval_w.py"), eng, iti, specs, os.path.join(work, "S_G0.json"),
                                "30000", "batchU", "0", "-", ENG2], capture_output=True, text=True, check=True).stdout)
check("instances depend on batch_id (different batches give different per-task ops)", [p["ops"] for p in r0["per_task"]] != [p["ops"] for p in r1["per_task"]])
check("output carries the strategy's sha256", r0["strategy_sha256"] == hashlib.sha256(open(os.path.join(work, "S_G0.json"), "rb").read()).hexdigest())
print("ALL PASS" if not fails else f"{fails} FAIL"); sys.exit(1 if fails else 0)
