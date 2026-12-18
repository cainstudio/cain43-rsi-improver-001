#!/usr/bin/env python3
"""Tamper tests for verify_ps1.py (b731b1). Copies a VALID package, damages it, and requires FAIL on the intended check.
    python3 -I -B tamper_ps1.py PKG REPO BEACON OUT_JSON
The control (undamaged copy) must PASS. Each case names the check that must FAIL."""
import copy, hashlib, json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))


def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()
def jl(p): return json.load(open(p))
def jd(p, x): json.dump(x, open(p, "w"), indent=1, sort_keys=True)


def first_raw(d): return os.path.join(d, "RAW", sorted(f for f in os.listdir(os.path.join(d, "RAW")) if f.endswith(".json"))[0])


def relock(d):
    raw = os.path.join(d, "RAW"); jd(os.path.join(d, "RAW_LOCK.json"), {f: sha(os.path.join(raw, f)) for f in sorted(os.listdir(raw)) if f.endswith(".json")})


def reanalyze(d):
    subprocess.run([sys.executable, "-I", "-B", os.path.join(HERE, "analyze.py"), os.path.join(d, "RAW"), os.path.join(d, "RESULTS.json"), os.path.join(d, "LINEAGE_IDS.txt")], check=True, capture_output=True)
    R = jl(os.path.join(d, "RESULTS.json")); st = jl(os.path.join(d, "STATUS.json"))
    st.update({k: v["status"] for k, v in R["levels"].items()}); jd(os.path.join(d, "STATUS.json"), st)


def edit_raw(d, f, consistent):
    p = first_raw(d); r = jl(p); f(r); json.dump(r, open(p, "w"))
    if consistent: relock(d); reanalyze(d)


def forge_cell(r, arm="HYP_LEARN_G3"):
    for c in r["cells"]:
        if c["arm"] == arm and c["pool"] == "IN":
            c["outcome"] = min(1.0, round(c["outcome"] + 10 / 48, 6))


def forge_gate(r):
    g = r["generations"]["HYP_LEARN"][0]
    g["gate"]["y_candidate"] = [1.0, 1.0]


def forge_parent(r):
    r["generations"]["HYP_LEARN"][1]["improver_before"] = "0" * 16


def drop_cell(r):
    r["cells"] = [c for c in r["cells"] if not (c["arm"] == "RANDOM_SELF_MOD" and c["pool"] == "IN" and c["rep"] == 0)]


def contaminate(r):
    for c in r["cells"]:
        if c["arm"] == "HYP_LEARN_G3" and c["pool"] == "OUT": c["pool"] = "IN"; break


def snapshot_swap(r):
    g = r["generations"]["HYP_LEARN"][0]; s = r["snapshots"][g["candidate"]]; s["X"]["band"] = 0.123


def all_cells_forged(r):
    for c in r["cells"]:
        if c["arm"] in ("HYP_LEARN_G3",): c["outcome"] = min(1.0, round(c["outcome"] + 5 / 48, 6))


CASES = {
    "raw_cell_edited_not_relocked": (lambda d: edit_raw(d, forge_cell, False), "V3 raw integrity and completeness"),
    "raw_cell_edited_relocked_results_stale": (lambda d: (edit_raw(d, forge_cell, False), relock(d)), "V6 statistics recomputed from raw"),
    "forged_gate_numbers_consistent_package": (lambda d: edit_raw(d, forge_gate, True), "V4 lineage replay and gate recomputation"),
    "forged_parent_link": (lambda d: edit_raw(d, forge_parent, True), "V4 lineage replay and gate recomputation"),
    "edited_snapshot": (lambda d: edit_raw(d, snapshot_swap, True), "V4 lineage replay and gate recomputation"),
    "missing_trial_cell": (lambda d: edit_raw(d, drop_cell, True), "V5 cell completeness and pool separation"),
    "heldout_cell_relabelled_in_family": (lambda d: edit_raw(d, contaminate, True), "V5 cell completeness and pool separation"),
    "missing_lineage_file": (lambda d: (os.remove(first_raw(d)), relock(d)), "V3 raw integrity and completeness"),
    "duplicate_lineage_renamed": (lambda d: (shutil.copy(first_raw(d), os.path.join(d, "RAW", "zzzzzzzzzzzz.json")), relock(d)), "V3 raw integrity and completeness"),
    "lineage_ids_not_from_beacon": (lambda d: open(os.path.join(d, "LINEAGE_IDS.txt"), "a").write("extra0000000\n"), "V2 seed provenance (drand)"),
    "package_beacon_swapped": (lambda d: jd(os.path.join(d, "BEACON.json"), {**jl(os.path.join(d, "BEACON.json")), "randomness": "11" * 32}), "V2 seed provenance (drand)"),
    "prereg_edited_after_freeze": (lambda d: open(os.path.join(d, "PREREGISTRATION.md"), "a").write("\nL2 threshold lowered.\n"), "V1 freeze and source identity"),
    "frozen_delta_changed": (lambda d: jd(os.path.join(d, "FROZEN.json"), {**jl(os.path.join(d, "FROZEN.json")), "delta_G": 0.0}), "V4 lineage replay and gate recomputation"),
    "results_statistic_edited": (lambda d: jd(os.path.join(d, "RESULTS.json"), {**jl(os.path.join(d, "RESULTS.json")), "n_lineages": 999}), "V6 statistics recomputed from raw"),
    "status_upgraded": (lambda d: jd(os.path.join(d, "STATUS.json"), {**jl(os.path.join(d, "STATUS.json")), "L5": "SUPPORTED", "L3": "SUPPORTED"}), "V7 published status equals recomputed"),
    "agi_status_changed": (lambda d: jd(os.path.join(d, "STATUS.json"), {**jl(os.path.join(d, "STATUS.json")), "AGI": "ESTABLISHED"}), "V7 published status equals recomputed"),
    "missing_frozen_file": (lambda d: os.remove(os.path.join(d, "FROZEN.json")), "V1 freeze and source identity"),
    "every_HYP_cell_forged_consistently_AUDIT": (lambda d: forge_all(d), "V8 re-execution audit"),
}


def forge_all(d):
    for f in sorted(os.listdir(os.path.join(d, "RAW"))):
        if not f.endswith(".json"): continue
        p = os.path.join(d, "RAW", f); r = jl(p); all_cells_forged(r); json.dump(r, open(p, "w"))
    relock(d); reanalyze(d)


def verify(d, repo, beacon, k):
    out = d + ".v.json"
    subprocess.run([sys.executable, "-I", "-B", os.path.join(HERE, "verify_ps1.py"), "--pkg", d, "--repo", repo, "--beacon", beacon, "--audit-k", str(k), "--json", out], capture_output=True, timeout=36000)
    return jl(out)


def main():
    pkg, repo, beacon, out = sys.argv[1:5]
    rows, ok_all = [], True
    with tempfile.TemporaryDirectory() as td:
        d = os.path.join(td, "control"); shutil.copytree(pkg, d, ignore=shutil.ignore_patterns("log_*"))
        v = verify(d, repo, beacon, 2); ok = v["overall"] == "PASS"; ok_all &= ok
        rows.append({"case": "CONTROL (undamaged)", "expected": "PASS", "got": v["overall"], "ok": ok}); print(f"{'ok ' if ok else 'BAD'} CONTROL {v['overall']}", flush=True)
        for name, (mut, want) in CASES.items():
            d = os.path.join(td, name); shutil.copytree(pkg, d, ignore=shutil.ignore_patterns("log_*"))
            mut(d)
            k = 24 if name.endswith("_AUDIT") else 1
            v = verify(d, repo, beacon, k); st = v["checks"].get(want, {}).get("status")
            ok = v["overall"] == "FAIL" and (st == "FAIL" or (name == "missing_frozen_file" and "V1 freeze and source identity" in v["checks"]))
            ok_all &= ok
            rows.append({"case": name, "must_fail": want, "overall": v["overall"], "check_status": st, "ok": ok,
                         "failed_checks": [n for n, c in v["checks"].items() if c["status"] == "FAIL"]})
            print(f"{'ok ' if ok else 'BAD'} {name}: overall={v['overall']} {want}={st}", flush=True)
    json.dump({"tamper_matrix": rows, "result": "PASS" if ok_all else "FAIL", "n": len(rows), "n_ok": sum(r["ok"] for r in rows)}, open(out, "w"), indent=1)
    print(f"PS1 TAMPER MATRIX: {'PASS' if ok_all else 'FAIL'} ({sum(r['ok'] for r in rows)}/{len(rows)})")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
