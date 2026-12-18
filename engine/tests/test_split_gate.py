"""split_gate: same decisions as the in-process yield gate; hash binding; tamper refusal; blocking."""
import sys, os, json, threading, tempfile, time, copy
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import split_gate as SG, campaign as CP
fails = 0
def check(n, ok):
    global fails; fails += not ok; print(("PASS " if ok else "FAIL ") + n)

S0 = {"phases": ["base"], "q": 0}
def produce(I, stream):                              # deterministic fake improver: quality from genome + stream
    return {"phases": ["base"], "q": I["k"] * 10 + stream % 3}, 1000
def solve(S, r):                                     # fake sealed evaluation, rep r
    return min(1.0, S["q"] / 100 + 0.01 * r)
stream = lambda g, r: 1000 * g + r
DELTA, REPS = 0.05, 3
P, C_good, C_bad, C_tie = {"k": 1}, {"k": 2}, {"k": 0}, {"k": 1, "inert": 1}
ref = CP.make_yield_gate(lambda I, g, r: solve(produce(I, stream(g, r))[0], r) - solve(S0, r), DELTA, REPS)

root = tempfile.mkdtemp(dir=os.environ.get("TEST_TMP", "."))
gate = SG.make_split_gate(root, REPS, stream, produce, poll_s=0.05, timeout_s=20)

def operator(g):                                     # origin-server side, run when the request appears
    gd = os.path.join(root, f"G{g}")
    while not os.path.exists(os.path.join(gd, "request.sha256")):
        time.sleep(0.02)
    SG.evaluate_request(root, g, solve, DELTA, S0)

for g, C in enumerate([C_good, C_bad, C_tie], 1):
    th = threading.Thread(target=operator, args=(g,)); th.start()
    v = gate(C, P, g, None); th.join()
    r = ref(C, P, g, None)
    check(f"G{g}: split decision == in-process decision ({r['accept']})", v["accept"] == r["accept"])
    check(f"G{g}: evidence identical (mean_diff)", abs(v["evidence"]["mean_diff"] - r["evidence"]["mean_diff"]) < 1e-12)
check("decisions as constructed: better accepted, worse and inert rejected",
      [json.load(open(os.path.join(root, f"G{g}", "decision.json")))["accept"] for g in (1, 2, 3)] == [True, False, False])

# tampered product -> evaluator refuses
g = 4; SG.write_request(root, g, P, C_good, {"parent": [produce(P, stream(g, r))[0] for r in range(REPS)],
                                              "candidate": [produce(C_good, stream(g, r))[0] for r in range(REPS)]})
req = json.load(open(os.path.join(root, "G4", "request.json"))); h = req["products"]["candidate"][0]
pp = os.path.join(root, "products", f"{h}.json"); orig = open(pp).read()
open(pp, "w").write(orig.replace('"q":', '"q":9'))
try:
    SG.evaluate_request(root, g, solve, DELTA, S0); ok = False
except ValueError:
    ok = True
check("tampered product is refused by the evaluator", ok)
open(pp, "w").write(orig)
# edited request -> evaluator refuses
rq = os.path.join(root, "G4", "request.json"); body = open(rq).read()
open(rq, "w").write(body.replace('"gen":4', '"gen":40'))
try:
    SG.evaluate_request(root, g, solve, DELTA, S0); ok = False
except ValueError:
    ok = True
check("request edited after its hash was committed is refused", ok)
open(rq, "w").write(body)
# decision for another request -> run host refuses
json.dump({"request_sha256": "0" * 64, "accept": True}, open(os.path.join(root, "G4", "decision.json"), "w"))
try:
    SG.wait_decision(root, 4, open(os.path.join(root, "G4", "request.sha256")).read().strip(), 0.01, 1); ok = False
except ValueError:
    ok = True
check("decision bound to a different request is refused by the run host", ok)
# blocking: no decision -> no progress
try:
    SG.wait_decision(root, 99, "x", 0.01, 0.2); ok = False
except TimeoutError:
    ok = True
check("run host does not proceed without a decision", ok)
print("ALL PASS" if not fails else f"{fails} FAIL"); sys.exit(1 if fails else 0)
