"""Write a DEVELOPMENT split-gate request for the end-to-end dry run (no sealed data anywhere).
Products of four improvers (parent G0+, a candidate, a random self-modification, extra search), REPS reps, plus
S0.json and a development SPECS file (category "C" = the inf_* stand-in), so the gate operator can run
split_gate.evaluate_request with eval_w as solve_fn and check hand-off, hashes and decision.json.
usage: python3 -I -B split_dryrun_request.py ENGINE_DIR ITI1_CODE_DIR REQ_DIR [REPS] [B_IMP]"""
import sys, os, io, json, copy, random
eng, iti, req = sys.argv[1], sys.argv[2], os.path.abspath(sys.argv[3])
REPS = int(sys.argv[4]) if len(sys.argv) > 4 else 2
B_IMP = int(sys.argv[5]) if len(sys.argv) > 5 else 200_000
HERE = os.path.dirname(os.path.abspath(__file__)); ENG2 = os.path.join(HERE, "..", "engine")
sys.path.insert(0, eng); sys.path.insert(0, iti); sys.path.insert(0, ENG2)
os.makedirs(req, exist_ok=True); os.chdir(iti)
import run_iti1 as R
from cain.ksr81r import domains as D
from cain.meta_v3 import runner as RN
import strategy as ST, strategy_w as SW, meta as MT, improver2 as I2, split_gate as SG
SW.activate()
tasks = R.dev_tasks(D, RN)
P = I2.G0_genome(MT); P["SM"]["space"] = "params+structure"
C = copy.deepcopy(P); C["F"]["on"] = True
RS = copy.deepcopy(P); RS["X"]["extra"] = 40
stream = lambda r: 90_000_000 + r
prod = lambda I, r, b: SG.produce(I, stream(r), ST.G0, R, D, SW, tasks, I2, MT, b)[0]
roles = {"parent": [prod(P, r, B_IMP) for r in range(REPS)], "candidate": [prod(C, r, B_IMP) for r in range(REPS)],
         "random_sm": [prod(RS, r, B_IMP) for r in range(REPS)], "extra_search": [prod(P, r, 2 * B_IMP) for r in range(REPS)]}
rs = SG.write_request(req, 1, P, C, roles, extra={"label": "DEVELOPMENT DRY RUN (no sealed data)", "determinism_ok": True})
SG.put(os.path.join(req, "S0.json"), SG.canon(ST.G0))
SG.put(os.path.join(req, "dev_specs.py"), "import run_iti1 as R\nfrom cain.ksr81r import domains as D\nfrom cain.meta_v3 import runner as RN\n"
       "SPECS = [dict(D.TASKS_BY_ID[t], id=t, category=('C' if t.startswith('inf_') else 'A')) for t in R.dev_tasks(D, RN)]\n")
print(json.dumps({"req_dir": req, "gen": 1, "request_sha256": rs, "reps": REPS, "B_IMP": B_IMP}))
