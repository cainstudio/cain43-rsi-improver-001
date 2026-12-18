"""campaign.export_run: layout and rules of verify_rsi_evidence.py v2 (0aa395), on a synthetic register."""
import sys, os, json, copy, tempfile, hashlib
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import campaign as CP
fails = 0
def check(n, ok):
    global fails; fails += not ok; print(("PASS " if ok else "FAIL ") + n)

I0 = {"M": {"margin": 0.02, "n_props": 8}, "D": {"rules": []}, "X": {"band": 0.0, "extra": 0}, "F": {"on": False, "penalty": 1.0}, "SM": {"space": "params+structure", "n_cands": None}}
c1 = copy.deepcopy(I0); c1["D"]["rules"] = [["frac_budget", ">", 0.5, "toggle", 1.0]]; c1["F"]["on"] = True       # list replaced, bool
c2 = copy.deepcopy(c1); c2["X"]["new_key"] = 3; del c2["M"]["n_props"]                                                  # add + remove
c4 = copy.deepcopy(c1); c4["SM"]["n_cands"] = 4                                                                          # None -> value
plan = [(c1, True), (c2, False), (None, None), (c4, True)]
reg, acc = [], I0
for g, (C, ok) in enumerate(plan, 1):
    C = copy.deepcopy(acc) if C is None else C
    d = CP.diff(acc, C)
    dec = "NO_CHANGE" if not d else ("ACCEPTED" if ok else "REJECTED")
    row = {"gen": g, "improver_before": CP.gid(acc), "improver_after": CP.gid(C), "candidate_genome": C,
           "improver_diff": d, "decision": dec, "ops": 1000 + g, "provenance": "AI_DISCOVERED_RECOMBINATION: test" if d else "NO_CHANGE: test",
           "gate": None if not d else {"mean_diff": 0.1 if ok else -0.1}}
    if dec == "ACCEPTED":
        acc = C
    row["genome_after_decision"] = copy.deepcopy(acc)
    reg.append(row)

out = tempfile.mkdtemp(dir=os.environ.get("TEST_TMP"))  # default: the system temp dir, never the repository
ids = CP.export_run(out, I0, reg)
R = json.load(open(os.path.join(out, "generation_register.json")))["generations"]
canon = lambda x: hashlib.sha256(json.dumps(x, sort_keys=True, separators=(",", ":")).encode()).hexdigest()[:16]
snap = lambda i: json.load(open(os.path.join(out, "snapshots", f"{i}.json")))
check("register = {'generations': [...]} with required fields", all({"gen", "improver_before", "improver_after", "decision", "ops", "provenance"} <= set(r) for r in R))
check("G0_FREEZE.improver_hash = gen-1 improver_before = id of G0+", json.load(open(os.path.join(out, "G0_FREEZE.json")))["improver_hash"] == R[0]["improver_before"] == CP.gid(I0))
check("every snapshot file name = sha256(canonical JSON)[:16] of its content", all(canon(snap(i)) == i for i in ids))
check("a snapshot exists for every improver id in the register", all(os.path.exists(os.path.join(out, "snapshots", f"{r[k]}.json")) for r in R for k in ("improver_before", "improver_after")))
check("parent snapshot + diff = child snapshot, every row (incl. rejected, add, remove, None->value)",
      all(canon(CP.apply_diff(snap(r["improver_before"]), r["improver_diff"])) == r["improver_after"] for r in R))
check("diff ops cover replace, add, remove", {e["op"] for r in R for e in r["improver_diff"]} == {"replace", "add", "remove"})
last = R[0]["improver_before"]; okc = True
for r in R:
    okc &= r["improver_before"] == last
    if r["decision"] == "ACCEPTED": last = r["improver_after"]
check("improver_before = last ACCEPTED improver_after (rollback after REJECTED)", okc)
check("gates/G<k>.json decision equals the register's, for every generation", all(json.load(open(os.path.join(out, "gates", f"G{r['gen']}.json")))["decision"] == r["decision"] for r in R))
check("decisions as planned", [r["decision"] for r in R] == ["ACCEPTED", "REJECTED", "NO_CHANGE", "ACCEPTED"])
check("register rows carry no full genomes (those live in snapshots/)", all("candidate_genome" not in r and "genome_after_decision" not in r for r in R))
print("ALL PASS" if not fails else f"{fails} FAIL"); sys.exit(1 if fails else 0)
