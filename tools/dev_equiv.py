"""dev_equiv.py: black-box check for the sealed-set builder (0aa395). For each spec in SPECS_PY, answers
whether its target behaves identically to ANY development-pool task (the 53 tasks ITI-1 and RSI-X develop on)
on a fixed set of probe inputs. The builder never sees the dev code; da6199 never sees the specs or output.

Probe inputs: for each spec, the engine's own input generator for the spec's domain, seeds 0..9, tag
"dev_equiv" (train, val and test inputs of each instance: about 150-250 inputs), plus the domain's fixed
boundary inputs. A dev task counts as equivalent if it has the same domain and out_type and its output equals
the spec's output on every probe input. Errors in either function count as a mismatch on that input.

Output, one JSON line per spec: {"id", "dev_equivalent": true|false}. Nothing else is printed (no dev task
names, so no dev information leaks to the builder).
usage: python3 -I -B dev_equiv.py ENGINE_DIR ITI1_CODE_DIR SPECS_PY [OUT_JSONL]"""
import sys, os, json, importlib.util
ENGINE, ITI, SPECS_PY = sys.argv[1], sys.argv[2], sys.argv[3]
OUT = sys.argv[4] if len(sys.argv) > 4 and sys.argv[4] != "-" else None
sys.path.insert(0, ENGINE); sys.path.insert(0, ITI)
os.chdir(ITI)
import run_iti1 as R
from cain.ksr81r import domains as D
from cain.meta_v3 import runner as RN
dev = {t: D.TASKS_BY_ID[t] for t in R.dev_tasks(D, RN)}
spec = importlib.util.spec_from_file_location("dev_equiv_specs", SPECS_PY)
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
out = open(OUT, "w") if OUT else sys.stdout


def safe(fn, x):
    try:
        return ("ok", fn(x))
    except Exception:
        return ("err", None)


for s in mod.SPECS:
    D.TASKS_BY_ID[s["id"]] = s
    inputs = []
    for sd in range(10):
        t = D.build_task_instance(s["id"], sd, "dev_equiv")
        inputs += [x for x, _ in t["train"] + t["val"] + t["test"]]
    inputs += D.gen_adversarial_inputs(s["domain"])
    want = [safe(s["fn"], x) for x in inputs]
    eq = False
    for t, v in dev.items():
        if v["domain"] != s["domain"] or v["out_type"] != s["out_type"]:
            continue
        if all(w[0] == "ok" and safe(v["fn"], x) == w for x, w in zip(inputs, want)):
            eq = True; break
    out.write(json.dumps({"id": s["id"], "dev_equivalent": eq}) + "\n"); out.flush()
