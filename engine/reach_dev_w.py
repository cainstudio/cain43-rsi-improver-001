"""Development-pool reachability, old v widened language (dev tasks only; no held-out data).
usage: python3 -I -B reach_dev_w.py ENGINE_DIR ITI1_CODE_DIR OUT_JSONL BUDGET"""
import sys, os, json, copy
eng, iti, out, B = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
sys.path.insert(0, eng); sys.path.insert(0, iti); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(iti)
import run_iti1 as R
from cain.ksr81r import domains as D
from cain.meta_v3 import runner as RN
import strategy as ST
import strategy_w as SW
UNION = {"phases": list(ST.GENERATORS), "shares": [1.0] * len(ST.GENERATORS), "inits": list(ST.ALL_INITS),
         "emits": list(ST.ALL_EMITS), "prune": {"drop_const": False, "drop_identity": False}, "order": "enum",
         "learn": {"rule": "none", "fail_penalty": 0.0, "decay": 1.0, "phase_credit": False}}
UW = copy.deepcopy(UNION); UW["phases"] = ["dsl"] + UW["phases"]; UW["shares"] = [1.0] * len(UW["phases"])
DSL_ONLY = copy.deepcopy(UNION); DSL_ONLY["phases"] = ["dsl"]; DSL_ONLY["shares"] = [1.0]
f = open(out, "w")
for t in R.dev_tasks(D, RN):
    row = {"task": t, "budget": B}
    for name, S, inv in (("old", UNION, ST.invent), ("dsl_only", DSL_ONLY, SW.invent)):
        sts = []
        for sd in (0, 1, 2):
            task = D.build_task_instance(t, sd, "rsx_reach")
            p, o, st, ph = inv(S, task, B, None); sts.append(st)
        row[name] = sts
    row["old_reach"] = row["old"].count("solved") >= 2
    row["dsl_reach"] = row["dsl_only"].count("solved") >= 2
    f.write(json.dumps(row) + "\n"); f.flush()
    print(t, row["old"], row["dsl_only"], flush=True)
