#!/usr/bin/env python3
"""Tests for verifier v2.3 (b731b1, LA, 18 Dec 2026; development branch la-dev-b731b1).

v2.3 adds: F0 (confirmatory thresholds, exclusion rules and planned trials come from a frozen
preregistration/FROZEN_PARAMS.json committed strictly before any confirmatory data), A1 (post-lock
re-execution audit: a public drand round fixed in FROZEN_PARAMS picks locked raw cells; an auditor-supplied
re-executor must reproduce them exactly), and the git-worktree manifest fix.

Every scenario below is a SYNTHETIC package built in a temporary clone. Nothing here is RSI-X data.
The stub re-executor is a toy function, not the RSI-X engine.
    python3 -I tools/test_verifier_v23.py"""
import hashlib, importlib.util, json, os, subprocess, sys, tempfile
sys.dont_write_bytecode = True  # importing the verifier must not leave __pycache__ in the repository

A = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GIT = ["git", "-c", "user.name=t", "-c", "user.email=t@invalid", "-c", "commit.gpgsign=false"]
PREREG = "preregistration/GENERATIVE_RSI_PREREGISTRATION_DRAFT_v1.md"
RUN = "results/run_confirm"
GENESIS, PERIOD = 1692803367, 3  # drand quicknet parameters, used here only as numbers
T_FREEZE, T_DATA, T_LOCK = 1767000000, 1767000100, 1767000200
ROUND = (T_LOCK + 3000 - GENESIS) // PERIOD + 1  # published ~50 min after the lock
CHAIN = "52db9ba70e0cc0f6eaf7803dd07447a1f5477735fd3f661792ba94600c84e971"
RANDOMNESS = hashlib.sha256(b"synthetic beacon for tests").hexdigest()
N_CELLS = 40

spec = importlib.util.spec_from_file_location("v", os.path.join(A, "tools", "verify_rsi_evidence.py"))
V = importlib.util.module_from_spec(spec); spec.loader.exec_module(V)

STUB = '''import json, sys
x = json.loads(sys.stdin.read())["x"]
print(json.dumps({"program": "p%d" % x, "outcome": x % 2, "ops": 10 * x + 7}))
'''


def sh(d, *c, env=None):
    p = subprocess.run(list(c), cwd=d, capture_output=True, text=True, env=env)
    if p.returncode: raise RuntimeError(f"{c}: {p.stderr[:300]}")
    return p.stdout


def commit(d, when, msg="t"):
    env = dict(os.environ, GIT_COMMITTER_DATE=f"@{when} +0000", GIT_AUTHOR_DATE=f"@{when} +0000")
    resum(d); sh(d, *GIT, "add", "-A", env=env); sh(d, *GIT, "commit", "-qm", msg, env=env)


def resum(d):
    fs = sorted(os.path.relpath(os.path.join(r, f), d) for r, ds, fl in os.walk(d) if ".git" not in r.split(os.sep) for f in fl if f not in ("SHA256SUMS.txt", ".git"))
    open(os.path.join(d, "SHA256SUMS.txt"), "w").write("".join(f"{hashlib.sha256(open(os.path.join(d, p), 'rb').read()).hexdigest()}  ./{p}\n" for p in fs))


def wjson(d, p, x):
    os.makedirs(os.path.dirname(os.path.join(d, p)), exist_ok=True); json.dump(x, open(os.path.join(d, p), "w"), indent=1)


def row(i, **over):
    r = {"cell_id": f"c{i:03d}", "arm": "E_FULL", "seed": str(i), "input": {"x": i}, "program": f"p{i}", "outcome": i % 2, "ops": 10 * i + 7}
    r.update(over); return r


def write_raw(d, rows):
    p = os.path.join(d, RUN, "raw", "cells.jsonl"); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w").write("".join(json.dumps(r) + "\n" for r in rows))
    wjson(d, "results/RAW_LOCK.json", {"files": {f"{RUN}/raw/cells.jsonl": hashlib.sha256(open(p, "rb").read()).hexdigest()}})


def frozen(d, **over):
    f = {"prereg_path": PREREG, "prereg_sha256": hashlib.sha256(open(os.path.join(d, PREREG), "rb").read()).hexdigest(),
         "delta_B": 0.05, "exclusion_rules": ["E1_crash_after_retry"],
         "planned": {RUN: [["E_FULL", str(i)] for i in range(N_CELLS)]},
         "audit": {"drand_chain_hash": CHAIN, "drand_genesis": GENESIS, "drand_period": PERIOD, "drand_round": ROUND, "k_min": 8, "k_frac": 0.2, "compare": ["program", "outcome", "ops"]}}
    f.update(over); wjson(d, "preregistration/FROZEN_PARAMS.json", f)


SNAP0, SNAP1 = (hashlib.sha256(json.dumps(x, sort_keys=True, separators=(",", ":")).encode()).hexdigest()[:16] for x in ({"a": 1}, {"a": 2}))
GATE_OK = {"integrity_ok": True, "y_candidate": [0.40, 0.42], "y_parent": [0.30, 0.31], "delta_B": 0.05, "y_random_sm": [0.2], "y_extra_search": [0.25],
           "retention": {}, "catC": [], "catC_status": "UNTESTABLE (Amendment A4: batch has no category-C tasks)"}


def lineage(d, gate):
    wjson(d, f"{RUN}/G0_FREEZE.json", {"improver_hash": SNAP0})
    wjson(d, f"{RUN}/snapshots/{SNAP0}.json", {"a": 1}); wjson(d, f"{RUN}/snapshots/{SNAP1}.json", {"a": 2})
    wjson(d, f"{RUN}/gates/G1.json", dict(gate, decision="ACCEPTED"))
    wjson(d, f"{RUN}/generation_register.json", {"meta": {"label": "SYNTHETIC TEST PACKAGE"}, "generations": [{"gen": 1, "improver_before": SNAP0, "improver_after": SNAP1, "decision": "ACCEPTED", "ops": 100000,
        "provenance": "AI_DISCOVERED_RECOMBINATION: synthetic", "improver_diff": [{"op": "replace", "path": "/a", "before": 1, "after": 2}]}]})


def build(d, freeze=True, data_with_freeze=False, gate=GATE_OK, lock_time=T_LOCK, exclusions=None, manifest_planned=None, n_rows=N_CELLS, rows=None):
    if freeze: frozen(d)
    if freeze and not data_with_freeze: commit(d, T_FREEZE, "freeze")
    lineage(d, gate)
    wjson(d, f"{RUN}/seed_manifest.json", {"planned": manifest_planned or [["E_FULL", str(i)] for i in range(N_CELLS)]})
    if exclusions is not None: wjson(d, f"{RUN}/exclusions.json", exclusions)
    commit(d, T_DATA, "data")
    write_raw(d, rows or [row(i) for i in range(n_rows)])
    commit(d, lock_time, "raw lock")


def lock_sha_of(rows):
    raw = "".join(json.dumps(r) + "\n" for r in rows).encode()
    lock = {"files": {f"{RUN}/raw/cells.jsonl": hashlib.sha256(raw).hexdigest()}}
    return hashlib.sha256(json.dumps(lock, indent=1).encode()).hexdigest()


def forged_rows(pick_sampled):
    """A forger alters one row BEFORE locking (the beacon does not exist yet). Find a cell whose forgery
    lands inside (or outside) the sample that the final lock produces."""
    for i in range(N_CELLS):
        rows = [row(j) for j in range(N_CELLS)]; rows[i]["ops"] += 1
        pick = V.audit_sample(RANDOMNESS, lock_sha_of(rows), [r["cell_id"] for r in rows], 8)
        if (rows[i]["cell_id"] in pick) == pick_sampled: return rows
    raise RuntimeError("no suitable cell")


def beacon(td, **over):
    b = {"round": ROUND, "chain_hash": CHAIN, "randomness": RANDOMNESS}; b.update(over)
    p = os.path.join(td, f"beacon_{len(os.listdir(td))}.json"); json.dump(b, open(p, "w")); return p


def verify(d, td, beacon_path=None, audit=True):
    out = os.path.join(td, "rep.json")
    stub = os.path.join(td, "stub_reexec.py")
    args = [sys.executable, "-I", os.path.join(d, "tools", "verify_rsi_evidence.py"), "--root", d, "--json", out, "--expect-commit", sh(d, "git", "rev-parse", "HEAD").strip()]
    if audit: args += ["--audit-beacon", beacon_path or beacon(td), "--audit-reexec", f"{sys.executable} -I {stub}"]
    subprocess.run(args, capture_output=True, text=True, timeout=600)
    rep = json.load(open(out)); os.remove(out); return rep


def st(rep, name): return rep["checks"].get(name, {}).get("status")


CASES = []
def case(fn): CASES.append(fn); return fn


@case
def honest_package_passes(d, td):
    build(d); r = verify(d, td)
    a = r["audit"]
    ok = r["overall"] == "PASS" and st(r, "A1 audit") == "PASS" and st(r, "F0 frozen prereg") == "PASS" and st(r, "C2 completeness") == "PASS" and a["k"] == 8 and a["n_cells"] == N_CELLS
    return ok, f"overall={r['overall']} A1={st(r, 'A1 audit')} k={a.get('k')} P(detect 1)={a.get('p_detect_1_forged')}"

@case
def forged_row_in_sampled_cell_fails(d, td):
    build(d, rows=forged_rows(True)); r = verify(d, td)
    return st(r, "A1 audit") == "FAIL", f"A1={st(r, 'A1 audit')}"

@case
def relocked_after_first_lock_fails(d, td):
    build(d); rows = [row(i) for i in range(N_CELLS)]; rows[0]["ops"] += 1
    write_raw(d, rows); commit(d, T_LOCK + 10, "rewrite raw and lock consistently"); r = verify(d, td)
    return st(r, "A1 audit") == "FAIL", f"A1={st(r, 'A1 audit')}"

@case
def forged_row_in_unsampled_cell_passes_LIMITATION(d, td):
    build(d, rows=forged_rows(False)); r = verify(d, td)
    return st(r, "A1 audit") == "PASS", f"A1={st(r, 'A1 audit')} (expected: sampling cannot see every cell; P(detect 1)={r['audit'].get('p_detect_1_forged')})"

@case
def beacon_wrong_round_fails(d, td):
    build(d); r = verify(d, td, beacon(td, round=ROUND + 1))
    return st(r, "A1 audit") == "FAIL", f"A1={st(r, 'A1 audit')}"

@case
def beacon_signature_mismatch_fails(d, td):
    build(d); r = verify(d, td, beacon(td, signature="ab" * 48))
    return st(r, "A1 audit") == "FAIL", f"A1={st(r, 'A1 audit')}"

@case
def package_beacon_differs_from_auditor_fails(d, td):
    build(d); wjson(d, "results/AUDIT_BEACON.json", {"round": ROUND, "randomness": "00" * 32}); commit(d, T_LOCK + 20)
    r = verify(d, td)
    return st(r, "A1 audit") == "FAIL", f"A1={st(r, 'A1 audit')}"

@case
def lock_after_beacon_published_fails(d, td):
    build(d, lock_time=T_LOCK + 4000); r = verify(d, td)
    return st(r, "A1 audit") == "FAIL", f"A1={st(r, 'A1 audit')}"

@case
def frozen_params_edited_after_freeze_fails(d, td):
    build(d); frozen(d, delta_B=0.01); commit(d, T_LOCK + 30); r = verify(d, td)
    return st(r, "F0 frozen prereg") == "FAIL", f"F0={st(r, 'F0 frozen prereg')}"

@case
def frozen_in_same_commit_as_data_fails(d, td):
    build(d, data_with_freeze=True); r = verify(d, td)
    return st(r, "F0 frozen prereg") == "FAIL", f"F0={st(r, 'F0 frozen prereg')}"

@case
def confirmatory_run_without_frozen_params_fails(d, td):
    build(d, freeze=False); r = verify(d, td, audit=False)
    return st(r, "F0 frozen prereg") == "FAIL" and st(r, "G1 lineage") == "FAIL", f"F0={st(r, 'F0 frozen prereg')} G1={st(r, 'G1 lineage')}"

@case
def gate_delta_B_differs_from_frozen_fails(d, td):
    g = dict(GATE_OK, delta_B=0.01, y_candidate=[0.33], y_parent=[0.31])  # consistent with 0.01, not with frozen 0.05
    build(d, gate=g); r = verify(d, td)
    return st(r, "G1 lineage") == "FAIL", f"G1={st(r, 'G1 lineage')}"

@case
def exclusion_rule_not_frozen_fails(d, td):
    build(d, exclusions=[{"arm": "E_FULL", "seed": "39", "rule": "E9_inconvenient", "reason": "x"}], n_rows=39); r = verify(d, td)
    return st(r, "C2 completeness") == "FAIL", f"C2={st(r, 'C2 completeness')}"

@case
def frozen_exclusion_rule_accepted(d, td):
    build(d, exclusions=[{"arm": "E_FULL", "seed": "39", "rule": "E1_crash_after_retry", "reason": "crashed twice"}], n_rows=39); r = verify(d, td)
    return st(r, "C2 completeness") == "PASS", f"C2={st(r, 'C2 completeness')}"

@case
def planned_trials_shrunk_in_package_fails(d, td):
    build(d, manifest_planned=[["E_FULL", str(i)] for i in range(30)]); r = verify(d, td)
    return st(r, "C2 completeness") == "FAIL", f"C2={st(r, 'C2 completeness')}"

@case
def worktree_checkout_manifest_passes(d, td):
    wt = os.path.join(td, "wt"); sh(d, "git", "worktree", "add", "-q", "--detach", wt, "HEAD")
    out = os.path.join(td, "wt.json")
    subprocess.run([sys.executable, "-I", os.path.join(wt, "tools", "verify_rsi_evidence.py"), "--root", wt, "--json", out], capture_output=True, timeout=600)
    r = json.load(open(out))
    return st(r, "I1 manifest") == "PASS", f"I1 in worktree={st(r, 'I1 manifest')}"


def main():
    head = sh(A, "git", "rev-parse", "HEAD").strip(); ok_all, n = True, 0
    for fn in CASES:
        with tempfile.TemporaryDirectory(prefix="rsi-v23-") as td:
            d = os.path.join(td, "pkg"); sh(td, "git", "clone", "-q", "--no-hardlinks", A, d); sh(d, "git", "checkout", "-q", head)
            open(os.path.join(td, "stub_reexec.py"), "w").write(STUB)
            try: ok, msg = fn(d, td)
            except Exception as e: ok, msg = False, f"crashed: {type(e).__name__}: {str(e)[:200]}"
        ok_all &= ok; n += ok
        print(f"{'PASS' if ok else 'FAIL'} {fn.__name__}: {msg}")
    print(f"VERIFIER v2.3 TESTS: {'ALL PASS' if ok_all else 'FAIL'} ({n}/{len(CASES)}, commit {head[:12]})")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
