import json, os, subprocess, sys, hashlib
REPO, REQ = sys.argv[1], sys.argv[2]
E = "/root/cain-work/project-genesis-recursive-improver-20261217/rerun"; ITI = "/root/cain-work/iti1-b5544a-20261218"
W = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(REPO, "engine")); import split_gate as SG
def solve_fn(S, batch_id, rep, category=None):
    b = json.dumps(S, sort_keys=True, separators=(",", ":")).encode()
    f = os.path.join(W, hashlib.sha256(b).hexdigest()[:16] + ".json"); open(f, "wb").write(b)
    out = subprocess.run(["python3", "-I", "-B", os.path.join(REPO, "tools/eval_w.py"), E, ITI, os.path.join(REQ, "dev_specs.py"), f, "30000", str(batch_id), str(rep), category or "-"],
                         capture_output=True, text=True, timeout=3600, env=dict(os.environ, PYTHONPATH=E))
    if out.returncode: raise SystemExit(out.stderr[-800:])
    r = json.loads(out.stdout.strip().splitlines()[-1]); print("eval", batch_id, rep, category, r["solve_rate"], file=sys.stderr); return r["solve_rate"]
S0 = json.load(open(os.path.join(REQ, "S0.json")))
d = SG.evaluate_request(REQ, 1, solve_fn, 0.025, S0, earlier_batches=("D0",))
print(json.dumps(d)[:1500])
