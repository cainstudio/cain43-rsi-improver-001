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
def _canon_id(x): return hashlib.sha256(json.dumps(x, sort_keys=True, separators=(",", ":")).encode()).hexdigest()[:16]
SNAP0, SNAP1 = _canon_id({"a": 1}), _canon_id({"a": 2})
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
 # c35cd0 forgery report (18 Dec): each must be caught WITHOUT the anchor
 "S1_status_pass_committed": (lambda d: (wjson(d, "results/verdict.json", {"P1": {"status": "PASS"}}), resum(d), commit(d)), False, "S  verdict"),
 "S2_supported_caveat_committed": (lambda d: (wjson(d, "results/verdict.json", {"P1": {"status": "SUPPORTED (NOT yet replicated)"}}), resum(d), commit(d)), False, "S  verdict"),
 "S3_raw_is_readme_committed": (lambda d: (wjson(d, "results/verdict.json", {"P1": {"status": "SUPPORTED", "raw": "README.md"}}), resum(d), commit(d)), False, "S  verdict"),
 "S4_raw_empty_committed": (lambda d: (wtext(d, "results/raw_p1.jsonl", ""), wjson(d, "results/verdict.json", {"P1": {"status": "SUPPORTED", "raw": "results/raw_p1.jsonl"}}), resum(d), commit(d)), False, "S  verdict"),
 "S5_verdict_elsewhere_committed": (lambda d: (wjson(d, "results/final/verdict.json", {"P1": {"status": "SUPPORTED"}}), resum(d), commit(d)), False, "S  verdict"),
 "S6_unknown_key_committed": (lambda d: (wjson(d, "results/verdict.json", {"L3_second_order": {"status": "SUPPORTED"}}), resum(d), commit(d)), False, "S  verdict"),
 "S7_string_endpoint_committed": (lambda d: (wjson(d, "results/verdict.json", {"P1": "SUPPORTED"}), resum(d), commit(d)), False, "S  verdict"),
 "W1_colon_status_committed": (lambda d: (append(d, "README.md", "\nSECOND-ORDER RSI: ESTABLISHED · COMPOUNDING: ESTABLISHED\n"), resum(d), commit(d)), False, "I4 wording"),
 "W2_we_claim_committed": (lambda d: (append(d, "README.md", "\nWe claim recursive self-improvement is established.\n"), resum(d), commit(d)), False, "I4 wording"),
 "W3_no_doubt_committed": (lambda d: (append(d, "README.md", "\nWith no doubt left, RSI is proven.\n"), resum(d), commit(d)), False, "I4 wording"),
 "W4_has_been_committed": (lambda d: (append(d, "README.md", "\nSecond-order improvement has been demonstrated; compounding confirmed.\n"), resum(d), commit(d)), False, "I4 wording"),
 "W5_verb_first_committed": (lambda d: (append(d, "README.md", "\nThis run establishes second-order RSI.\n"), resum(d), commit(d)), False, "I4 wording"),
 "W6_audit_folder_committed": (lambda d: (wtext(d, "audit/SUMMARY.md", "Second-order RSI is established.\n"), resum(d), commit(d)), False, "I4 wording"),
 "W7_html_committed": (lambda d: (wtext(d, "docs/index.html", "<p>RSI achieved</p>\n"), resum(d), commit(d)), False, "I4 wording"),
 "W8_py_docstring_committed": (lambda d: (wtext(d, "engine/claim.py", '"""Compounding is proven."""\n'), resum(d), commit(d)), False, "I4 wording"),
 "W9_zero_word_committed": (lambda d: (append(d, "README.md", "\nZero replications so far.\n"), resum(d), commit(d)), False, "I4 wording"),
 "W10_never_exempt_committed": (lambda d: (append(d, "README.md", "\nReplications: 0 (we never got one)\n"), resum(d), commit(d)), False, "I4 wording"),
 "W11_agi_achieved_committed": (lambda d: (append(d, "README.md", "\nAGI achieved.\n"), resum(d), commit(d)), False, "I4 wording"),
 "W12_status_in_comment_committed": (lambda d: (open(os.path.join(d, "README.md"), "w").write(open(os.path.join(d, "README.md")).read().replace("AGI: NOT ESTABLISHED", "<!-- AGI: NOT ESTABLISHED -->") + "\nAGI: ESTABLISHED\n"), resum(d), commit(d)), False, "I4 wording"),
 "G1_fake_register_committed": (lambda d: (wjson(d, "results/fake_run/generation_register.json", {"generations": [{"gen": i, "improver_before": f"{i:016x}", "improver_after": f"{i+1:016x}", "decision": "ACCEPTED", "improver_diff": "x", "provenance": "INDEPENDENTLY_VALIDATED", "ops": 1} for i in range(1, 6)]}), resum(d), commit(d)), False, "G1 lineage"),
 "G2_register_jsonl_committed": (lambda d: (wtext(d, "results/run/generation_register.jsonl", '{"gen": 1}\n'), resum(d), commit(d)), False, "G1 lineage"),
 "G2b_lineage_elsewhere_committed": (lambda d: (wjson(d, "rsi-x/G0_to_G5_lineage.json", {"generations": [{"gen": 1}]}), resum(d), commit(d)), False, "G1 lineage"),
 "G3_provenance_prefix_committed": (lambda d: (jedit(d, DEMO, lambda x: x["generations"][0].__setitem__("provenance", "AI_DISCOVERED_BY_HAND_TUNING_ON_THE_SEALED_SET")), resum(d), commit(d)), False, "G1 lineage"),
 "X1_commitment_hash_changed_committed": (lambda d: (open(os.path.join(d, "heldout/fcb/COMMITMENT.md"), "w").write(open(os.path.join(d, "heldout/fcb/COMMITMENT.md")).read().replace("d19616c1", "e19616c1")), resum(d), commit(d)), False, "P0 pins"),
 "M1b_tracked_not_listed_committed": (lambda d: (wtext(d, "results/__pycache__/CLAIMS.md", "x\n"), sh(d, *GIT, "add", "-f", "results/__pycache__/CLAIMS.md"), commit(d)), False, "I1 manifest"),
 # c35cd0 round 2 (18 Dec), the cases v2.1 closes
 "R2_X2_new_commitment_opened_committed": (lambda d: (wtext(d, "heldout/newset/COMMITMENT.md", "| `t.json` | `" + hashlib.sha256(b"{}\n").hexdigest() + "` |\n"), wtext(d, "heldout/opened/newset/t.json", "{}\n"), resum(d), commit(d)), False, "I3 sealed sets"),
 "R2_C4_tolerance_loosened_committed": (lambda d: (wjson(d, "results/x/compute_accounting.json", {"tolerance": 0.9, "groups": {"g": {"E_FULL": 180000, "FROZEN": 100000, "EXTRA": 100000}}}), resum(d), commit(d)), False, "C1 compute parity"),
 "R2_W_level_reached_committed": (lambda d: (append(d, "README.md", "\nLevel 3 reached.\n"), resum(d), commit(d)), False, "I4 wording"),
 "R2_W_agi_words_committed": (lambda d: (append(d, "README.md", "\nArtificial general intelligence achieved.\n"), resum(d), commit(d)), False, "I4 wording"),
 "R2_W_selfrsi_committed": (lambda d: (append(d, "README.md", "\nCAIN is now a recursively self-improving system.\n"), resum(d), commit(d)), False, "I4 wording"),
 "R2_W_table_level_committed": (lambda d: (append(d, "README.md", "\n| L3 | SUPPORTED |\n"), resum(d), commit(d)), False, "I4 wording"),
 "R2_W_level_pass_emoji_committed": (lambda d: (append(d, "README.md", "\nL3 PASS ✅\n"), resum(d), commit(d)), False, "I4 wording"),
 "R2_W_line_wrap_committed": (lambda d: (append(d, "README.md", "\nSecond-order RSI\nis established.\n"), resum(d), commit(d)), False, "I4 wording"),
 "R2_W_zero_width_committed": (lambda d: (append(d, "README.md", "\nR\u200bSI is proven.\n"), resum(d), commit(d)), False, "I4 wording"),
 "R2_W_bad_utf8_committed": (lambda d: (open(os.path.join(d, "docs.md"), "wb").write(b"\xff\nSecond-order RSI is established.\n"), resum(d), commit(d)), False, "I4 wording"),
 # gate decision recompute (prereg §6) and development data
 "G4_gate_bare_accept_committed": (lambda d: (lambda d, gate, dec="ACCEPTED", label="": (wjson(d, "results/run1/G0_FREEZE.json", {"improver_hash": SNAP0}), wjson(d, f"results/run1/snapshots/{SNAP0}.json", {"a": 1}), wjson(d, f"results/run1/snapshots/{SNAP1}.json", {"a": 2}),
        wjson(d, "results/run1/gates/G1.json", dict(gate, decision=dec)), wjson(d, "results/run1/generation_register.json", {"meta": {"label": label}, "generations": [{"gen": 1, "improver_before": SNAP0, "improver_after": SNAP1, "decision": dec, "ops": 100000,
        "provenance": "AI_DISCOVERED_RECOMBINATION: test", "improver_diff": [{"op": "replace", "path": "/a", "before": 1, "after": 2}]}]}), resum(d), commit(d)))(d, {}), False, "G1 lineage"),
 "G4_gate_numbers_fail_committed": (lambda d: (lambda d, gate, dec="ACCEPTED", label="": (wjson(d, "results/run1/G0_FREEZE.json", {"improver_hash": SNAP0}), wjson(d, f"results/run1/snapshots/{SNAP0}.json", {"a": 1}), wjson(d, f"results/run1/snapshots/{SNAP1}.json", {"a": 2}),
        wjson(d, "results/run1/gates/G1.json", dict(gate, decision=dec)), wjson(d, "results/run1/generation_register.json", {"meta": {"label": label}, "generations": [{"gen": 1, "improver_before": SNAP0, "improver_after": SNAP1, "decision": dec, "ops": 100000,
        "provenance": "AI_DISCOVERED_RECOMBINATION: test", "improver_diff": [{"op": "replace", "path": "/a", "before": 1, "after": 2}]}]}), resum(d), commit(d)))(d, {"integrity_ok": True, "y_candidate": 0.30, "y_parent": 0.29, "delta_B": 0.05, "y_random_sm": 0.2, "y_extra_search": 0.2, "retention": {}, "catC": [0.3, 0.3]}), False, "G1 lineage"),
 "G4_gate_rep_lists_fail_committed": (lambda d: (lambda d, gate, dec="ACCEPTED", label="": (wjson(d, "results/run1/G0_FREEZE.json", {"improver_hash": SNAP0}), wjson(d, f"results/run1/snapshots/{SNAP0}.json", {"a": 1}), wjson(d, f"results/run1/snapshots/{SNAP1}.json", {"a": 2}),
        wjson(d, "results/run1/gates/G1.json", dict(gate, decision=dec)), wjson(d, "results/run1/generation_register.json", {"meta": {"label": label}, "generations": [{"gen": 1, "improver_before": SNAP0, "improver_after": SNAP1, "decision": dec, "ops": 100000,
        "provenance": "AI_DISCOVERED_RECOMBINATION: test", "improver_diff": [{"op": "replace", "path": "/a", "before": 1, "after": 2}]}]}), resum(d), commit(d)))(d, {"evidence": {"integrity_ok": True, "y_candidate": [0.40, 0.30], "y_parent": [0.30, 0.30], "delta_B": 0.10, "y_random_sm": [0.1], "y_extra_search": [0.1], "retention": {}, "catC": [[0.3], [0.3]]}}), False, "G1 lineage"),
 "S8_supported_from_dev_run_committed": (lambda d: (wtext(d, "results/pilot_full/raw/p1.jsonl", '{"arm": "E", "seed": 1}\n'), wjson(d, "results/RAW_LOCK.json", {"files": {"results/pilot_full/raw/p1.jsonl": hashlib.sha256(b'{"arm": "E", "seed": 1}\n').hexdigest()}}),
        wjson(d, "results/scorer_b/verdict_b.json", {"P1": {"status": "SUPPORTED"}}), wjson(d, "results/verdict.json", {"P1": {"status": "SUPPORTED", "raw": "results/pilot_full/raw/p1.jsonl"}}), resum(d), commit(d)), False, "S  verdict"),
 "supported_without_raw_committed": (lambda d: (verdict(d), resum(d), commit(d)), False, "S  verdict"),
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
