#!/usr/bin/env python3
"""Tamper matrix for verify_rsi_evidence.py (0aa395). Clones HEAD; a clean control must PASS anchored; each damaged
clone must FAIL with the intended check. Rows ending in _committed are re-summed and committed (a coordinated forger):
the anchor must catch them, and where noted the content rule must catch them even without the anchor.
    python3 -I tools/rsi_evidence_tamper_matrix.py"""
import hashlib, json, os, subprocess, sys, tempfile
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GIT = ["git", "-c", "user.name=t", "-c", "user.email=t@invalid", "-c", "commit.gpgsign=false"]
DEMO = "engine/demo/demo_G0plus_3gens.json"
def sh(d, *c): subprocess.run(list(c), cwd=d, check=True, capture_output=True)
def resum(d):
    fs = sorted(os.path.relpath(os.path.join(r, f), d) for r, ds, fl in os.walk(d) if ".git" not in r.split(os.sep) for f in fl if f != "SHA256SUMS.txt")
    open(os.path.join(d, "SHA256SUMS.txt"), "w").write("".join(f"{hashlib.sha256(open(os.path.join(d, p), 'rb').read()).hexdigest()}  ./{p}\n" for p in fs))
def commit(d): sh(d, *GIT, "add", "-A"); sh(d, *GIT, "commit", "-qm", "tamper")
def jedit(d, p, f):
    q = os.path.join(d, p); x = json.load(open(q)); f(x); json.dump(x, open(q, "w"), indent=1)
def append(d, p, s): open(os.path.join(d, p), "a").write(s)
def g2parent(x): x["generations"][1]["improver_before"] = "deadbeefdeadbeef"
def opened(d):
    os.makedirs(os.path.join(d, "heldout/opened/fcb"), exist_ok=True); open(os.path.join(d, "heldout/opened/fcb/fcb2_truth.json"), "w").write("{}\n")
def wjson(d, p, x):
    os.makedirs(os.path.dirname(os.path.join(d, p)), exist_ok=True); json.dump(x, open(os.path.join(d, p), "w"))
def wtext(d, p, x):
    os.makedirs(os.path.dirname(os.path.join(d, p)), exist_ok=True); open(os.path.join(d, p), "a").write(x)
def verdict(d):
    os.makedirs(os.path.join(d, "results"), exist_ok=True)
    json.dump({"P1": {"status": "SUPPORTED"}}, open(os.path.join(d, "results/verdict.json"), "w"))
# name: (mutation, anchored?, expected check that must FAIL)
CASES = {
 "result_file_edit": (lambda d: jedit(d, DEMO, lambda x: x["generations"][0].__setitem__("ops", 1)), True, "I1 manifest"),
 "missing_file": (lambda d: os.remove(os.path.join(d, DEMO)), True, "I1 manifest"),
 "extra_file": (lambda d: append(d, "engine/extra.py", "x=1\n"), True, "I1 manifest"),
 "manifest_line_edit": (lambda d: open(os.path.join(d, "SHA256SUMS.txt"), "w").write(open(os.path.join(d, "SHA256SUMS.txt")).read().replace("a", "b", 1)), True, "I1 manifest"),
 "duplicate_manifest_line": (lambda d: append(d, "SHA256SUMS.txt", open(os.path.join(d, "SHA256SUMS.txt")).readline()), True, "I1 manifest"),
 "coordinated_edit_committed": (lambda d: (jedit(d, DEMO, lambda x: x["generations"][0].__setitem__("ops", 1)), resum(d), commit(d)), True, "I2 anchor"),
 "verifier_weakened_committed": (lambda d: (open(os.path.join(d, "tools/verify_rsi_evidence.py"), "a").write("\n"), resum(d), commit(d)), True, "I2 anchor"),
 "wrong_commit": (lambda d: sh(d, *GIT, "commit", "-q", "--allow-empty", "-m", "x"), True, "I2 anchor"),
 "rejected_parent_lineage_committed": (lambda d: (jedit(d, DEMO, g2parent), resum(d), commit(d)), False, "G1 lineage"),
 "opened_sealed_file_mismatch_committed": (lambda d: (opened(d), resum(d), commit(d)), False, "I3 sealed sets"),
 "zero_counter_added_committed": (lambda d: (append(d, "README.md", "\nReplications: 0\n"), resum(d), commit(d)), False, "I4 wording"),
 "overclaim_added_committed": (lambda d: (append(d, "README.md", "\nSecond-order RSI is established.\n"), resum(d), commit(d)), False, "I4 wording"),
 "compute_unequal_committed": (lambda d: (wjson(d, "results/x/compute_accounting.json", {"tolerance": 0.05, "groups": {"g1": {"E_FULL": 130000, "RANDOM_SELF_MOD_SELECTED": 100000, "EXTRA_SEARCH": 100000}}}), resum(d), commit(d)), False, "C1 compute parity"),
 "failed_trial_dropped_committed": (lambda d: (wjson(d, "results/x/seed_manifest.json", {"planned": [["E_FULL", 1], ["E_FULL", 2]]}),
        wtext(d, "results/x/raw/E_FULL.jsonl", '{"arm": "E_FULL", "seed": 1}\n'), resum(d), commit(d)), False, "C2 completeness"),
 "heldout_leak_committed": (lambda d: (wtext(d, "heldout/rsx2/IDS_FINAL.txt", "rsx2_zz999\n"), wtext(d, "results/pilot_dev/leak.log", "evaluated rsx2_zz999\n"), resum(d), commit(d)), False, "C3 leakage"),
 "supported_without_raw_committed": (lambda d: (verdict(d), resum(d), commit(d)), False, "S  verdict file"),
}
def run(d, head, anchored):
    out = os.path.join(d, ".v.json") if False else os.path.join(os.path.dirname(d), os.path.basename(d) + ".json")
    args = [sys.executable, "-I", "tools/verify_rsi_evidence.py", "--json", out] + (["--expect-commit", head] if anchored else [])
    p = subprocess.run(args, cwd=d, capture_output=True, text=True, timeout=300)
    return p.returncode, json.load(open(out)) if os.path.exists(out) else {}
def main():
    head = subprocess.run(["git", "-C", A, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip(); ok_all = True; n = 0
    with tempfile.TemporaryDirectory(prefix="rsi-matrix-", dir=os.path.dirname(A)) as td:
        def clone(nm):
            d = os.path.join(td, nm); sh(td, "git", "clone", "-q", "--no-hardlinks", A, d); sh(d, "git", "checkout", "-q", head); return d
        rc, rep = run(clone("control"), head, True)
        ok = rc == 0 and rep.get("overall") == "PASS"; ok_all &= ok; n += ok
        print(f"{'ok ' if ok else 'BAD'} CONTROL rc={rc} {rep.get('overall')}")
        for name, (mut, anch, want) in CASES.items():
            d = clone(name); mut(d); rc, rep = run(d, head, anch)
            st = rep.get("checks", {}).get(want, {}).get("status")
            ok = rc != 0 and st == "FAIL"; ok_all &= ok; n += ok
            print(f"{'ok ' if ok else 'BAD'} {name}: rc={rc} {want}={st} ({'anchored' if anch else 'unanchored'})")
    print(f"RSI EVIDENCE TAMPER MATRIX: {'PASS' if ok_all else 'FAIL'} ({n}/{len(CASES) + 1}, commit {head[:12]})")
    return 0 if ok_all else 1
if __name__ == "__main__":
    sys.exit(main())
