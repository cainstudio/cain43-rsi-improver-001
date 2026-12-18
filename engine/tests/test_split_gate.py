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
def solve(S, batch, r, cat=None):                    # fake sealed evaluation: batch, rep, category
    return min(1.0, S["q"] / 100 + 0.01 * r + (0.0 if cat is None else -0.005))
stream = lambda g, r: 1000 * g + r
DELTA, REPS = 0.05, 3
P, C_good, C_bad, C_tie = {"k": 1}, {"k": 2}, {"k": 0}, {"k": 1, "inert": 1}
ref = CP.make_yield_gate(lambda I, g, r: solve(produce(I, stream(g, r))[0], g, r) - solve(S0, g, r), DELTA, REPS)

root = tempfile.mkdtemp(dir=os.environ.get("TEST_TMP"))  # default: the system temp dir, never the repository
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

# full prereg §6 gate: every condition can block on its own
base = {"integrity_ok": True, "y_candidate": [0.30, 0.32], "y_parent": [0.20, 0.22], "y_random_sm": [0.25, 0.25],
        "y_extra_search": [0.26, 0.24], "retention": {"1": [[0.4], [0.41]], "2": [[0.5], [0.5]]}, "catC": [[0.10], [0.11]]}
check("full gate: all five conditions met -> accept", SG.decide_full(base, 0.05)["accept"])
breaks = {"1_integrity": {"integrity_ok": False},
          "2_B_k_ge_delta": {"y_candidate": [0.255, 0.255]},
          "3_beats_random_sm": {"y_random_sm": [0.40, 0.40]},
          "3_beats_extra_search": {"y_extra_search": [0.40, 0.40]},
          "4_retention": {"retention": {"1": [[0.30], [0.41]]}},
          "5_category_C": {"catC": [[0.05], [0.11]]}}
for name, patch in breaks.items():
    d = SG.decide_full({**base, **patch}, 0.05)
    check(f"full gate: breaking {name} alone -> reject, and only that condition fails",
          not d["accept"] and [k for k, v in d["conditions"].items() if not v] == [name])
check("full gate: retention drop exactly at tolerance is allowed", SG.decide_full({**base, "retention": {"1": [[0.38], [0.41]]}}, 0.05)["accept"])
# evaluator with all four roles writes the verifier's fields
g = 7
roles = {r: [produce(I, stream(g, k))[0] for k in range(REPS)] for r, I in
         (("parent", P), ("candidate", C_good), ("random_sm", C_bad), ("extra_search", {"k": 1, "x": 1}))}
SG.write_request(root, g, P, C_good, roles)
out = SG.evaluate_request(root, g, solve, DELTA, S0, earlier_batches=(5, 6))
ev = out["evidence"]
check("full evaluator: carries integrity_ok, y_candidate, y_parent, delta_B, y_random_sm, y_extra_search, retention, catC",
      {"integrity_ok", "y_candidate", "y_parent", "delta_B", "y_random_sm", "y_extra_search", "retention", "catC"} <= set(ev))
check("full evaluator: decision recomputes from its own numbers", SG.decide_full(ev, DELTA)["accept"] == out["accept"] and out["rule"] == "prereg §6 full")
check("full evaluator: retention covers exactly the earlier batches", sorted(ev["retention"]) == ["5", "6"])
# Amendment A4: condition 5 untestable is explicit, never silent
un = {**base, "catC": [], "catC_status": SG.CATC_UNTESTABLE}
check("A4: catC untestable, recorded -> condition 5 does not block", SG.decide_full(un, 0.05)["accept"])
try: SG.decide_full({**base, "catC": []}, 0.05); silent = True
except ValueError: silent = False
check("A4: empty catC WITHOUT the untestable record is an error, not a pass", not silent)
g = 8
SG.write_request(root, g, P, C_good, roles)
out = SG.evaluate_request(root, g, solve, DELTA, S0, earlier_batches=(5,), catC_untestable=True)
check("A4: evaluator with catC_untestable writes the record and no catC values", out["evidence"]["catC"] == [] and out["evidence"]["catC_status"] == SG.CATC_UNTESTABLE)
print("ALL PASS" if not fails else f"{fails} FAIL"); sys.exit(1 if fails else 0)
