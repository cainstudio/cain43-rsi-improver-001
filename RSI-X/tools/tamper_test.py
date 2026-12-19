#!/usr/bin/env python3
"""Tamper tests for the RSI-X headquarters verifier. Each test copies the working tree (with .git) to a temp dir,
applies one forgery, and requires verify_evidence.py to FAIL. Also requires the untampered copy to PASS.
    python3 -I -B RSI-X/tools/tamper_test.py"""
import json, os, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def run(root):
    return subprocess.run([sys.executable, "-I", "-B", os.path.join(root, "RSI-X", "tools", "verify_evidence.py"), "--root", root],
                          capture_output=True, text=True).returncode == 0


def reg_edit(f):
    def t(root):
        p = os.path.join(root, "RSI-X", "registry.json"); r = json.load(open(p)); f(r); json.dump(r, open(p, "w"), indent=1, ensure_ascii=False)
    return t


def rebuild(t):          # forger also regenerates README/status.json so V5 alone cannot catch it
    def u(root):
        t(root); subprocess.run([sys.executable, "-I", "-B", os.path.join(root, "RSI-X", "tools", "build_status.py")], capture_output=True)
    return u


def set_cap(cid, s):
    return lambda r: next(c for c in r["capabilities"] if c["id"] == cid).update(status=s)


def append(path, text):
    def t(root):
        open(os.path.join(root, path), "a").write(text)
    return t


TESTS = {
    "T1 upgrade second-order to ESTABLISHED (README regenerated)": rebuild(reg_edit(set_cap("second_order", "ESTABLISHED WITHIN TESTED SCOPE"))),
    "T2 headline AGI upgraded (regenerated)": rebuild(reg_edit(lambda r: r["headline"].update(AGI="ESTABLISHED"))),
    "T3 claim invention PARTIAL citing only UNVERIFIED evidence (regenerated)": rebuild(reg_edit(lambda r: next(c for c in r["capabilities"] if c["id"] == "invention").update(status="PARTIAL", evidence=["E11"]))),
    "T4 change a pinned hash (regenerated)": rebuild(reg_edit(lambda r: r["evidence"][2]["pins"][0].update(sha256="0" * 64))),
    "T5 edit README status table by hand": lambda root: open(os.path.join(root, "README.md"), "w").write(open(os.path.join(root, "README.md")).read().replace("**NOT TESTED**", "**PARTIAL**", 1)),
    "T6 status.json replication count edited": lambda root: open(os.path.join(root, "status.json"), "w").write(open(os.path.join(root, "status.json")).read().replace('"independent_replications": 0', '"independent_replications": 1')),
    "T7 edit the published /root/RSI-X copy": append("RSI-X/experiments/local-RSI-X-provenance-unknown/reports/CAMPAIGN2_REPORT.md", "\nSecond order SUPPORTED.\n"),
    "T8 cite a nonexistent evidence id (regenerated)": rebuild(reg_edit(lambda r: r["capabilities"][0]["evidence"].append("E99"))),
    "T9 fake an independent replication without changing the verified generation (regenerated)": rebuild(reg_edit(lambda r: (r["independent_replications"].append({"by": "x"}), r["current_generation"].update(verified="G10")) and None)),
    "T10 break a relative link": append("LIMITATIONS.md", "\n[x](does/not/exist.md)\n"),
}
# T9 is a KNOWN LIMIT: a recorded replication legitimately unlocks the V2 rules, and no offline check can judge whether a
# replication record is genuinely independent. That needs human review of the record.
KNOWN_LIMIT = {"T9 fake an independent replication without changing the verified generation (regenerated)"}

results = {}
with tempfile.TemporaryDirectory() as td:
    base = os.path.join(td, "base"); shutil.copytree(ROOT, base, symlinks=True)
    results["T0 untampered copy passes"] = run(base)
    for name, f in TESTS.items():
        d = os.path.join(td, name.split()[0]); shutil.copytree(base, d, symlinks=True); f(d)
        results[name] = not run(d)
for k, v in results.items():
    tag = "KNOWN LIMIT (not detected; needs human review)" if k in KNOWN_LIMIT and not v else ("DETECTED" if v and k != "T0 untampered copy passes" else ("PASS" if v else "FAIL"))
    print(f"{tag:46s} {k}")
need = [k for k in results if k not in KNOWN_LIMIT]
allok = all(results[k] for k in need)
print(f"RSI-X HQ TAMPER TESTS: {'PASS' if allok else 'FAIL'} ({sum(results[k] for k in need)}/{len(need)} required; known limits: {len(KNOWN_LIMIT)})")
sys.exit(0 if allok else 1)
