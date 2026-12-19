#!/usr/bin/env python3
"""Offline verifier for the RSI-X evidence headquarters (session b731b1). Stdlib + git only.
Checks:
  V1 registry schema and vocabularies
  V2 claim rules: no capability above NOT ESTABLISHED without supporting evidence of adequate class; 'ESTABLISHED WITHIN
     TESTED SCOPE' needs VERIFIED AND REPRODUCED + PASSED evidence; headline AGI / FULL RSI stay NOT ESTABLISHED unless an
     independent replication is recorded; UNVERIFIED or SUPERSEDED evidence never supports a status above NOT ESTABLISHED
  V3 every cited evidence id exists
  V4 every pinned artifact: commit exists locally and the file's SHA-256 at that commit matches (SELF = working tree)
  V5 every generated file matches the registry (build_status --check)
  V6 every relative link in the headquarters markdown files resolves
  V7 status.json replication count equals the registry's list
  V8 RSI-X/SHA256SUMS.txt matches the files it lists
External-repo pins (other repositories) are reported as NOT CHECKED OFFLINE, never as passed.
    python3 -I -B RSI-X/tools/verify_evidence.py [--root DIR]
Needs a clone with all branches fetched (git fetch origin '+refs/heads/*:refs/remotes/origin/*')."""
import hashlib, json, os, re, subprocess, sys

ROOT = sys.argv[sys.argv.index("--root") + 1] if "--root" in sys.argv else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
THIS = "cainstudio/cain43-rsi-improver-001"
res = []


def ok(name, cond, info=""):
    res.append((name, bool(cond), info)); print(f"{'PASS' if cond else 'FAIL'} {name} {info}")


def blob(commit, path):
    p = subprocess.run(["git", "-C", ROOT, "show", f"{commit}:{path}"], capture_output=True)
    return p.stdout if p.returncode == 0 else None


r = json.load(open(os.path.join(ROOT, "RSI-X", "registry.json")))
ev = {e["id"]: e for e in r["evidence"]}
ok("V1 schema", r.get("schema") == "rsix-hq-registry/1")
ok("V1 capability vocabulary", all(c["status"] in r["capability_statuses"] for c in r["capabilities"]))
ok("V1 evidence vocabulary", all(e["verification"] in r["verification_categories"] and e["outcome"] in r["outcome_categories"] for e in r["evidence"]))
ok("V1 unique evidence ids", len(ev) == len(r["evidence"]))

SUPPORTING = {"VERIFIED AND REPRODUCED", "LOCALLY VERIFIED", "PUBLISHED BUT NOT INDEPENDENTLY REPRODUCED"}
for c in r["capabilities"]:
    s = c["status"]
    if s == "ESTABLISHED WITHIN TESTED SCOPE":
        ok(f"V2 {c['id']} established needs independent reproduction", any(ev[i]["verification"] == "VERIFIED AND REPRODUCED" and ev[i]["outcome"] == "PASSED" for i in c["evidence"] if i in ev))
    elif s not in ("NOT ESTABLISHED", "NOT TESTED", "FAILED", "INCONCLUSIVE / NOT ESTABLISHED", "CONSISTENCY-CHECKED, NOT RE-EXECUTED", "NOT REPRODUCED (policy lineage diverges at G3)"):
        ok(f"V2 {c['id']} '{s}' cites supporting evidence", any(i in ev and ev[i]["verification"] in SUPPORTING for i in c["evidence"]))
nrep = len(r["independent_replications"])
ok("V2 headline AGI / FULL RSI not upgraded without independent replication",
   nrep > 0 or (r["headline"]["AGI"] == "NOT ESTABLISHED" and r["headline"]["FULL_RSI"] == "NOT ESTABLISHED"))
ok("V2 headline RSI stays EXPERIMENTAL without independent replication", nrep > 0 or r["headline"]["RSI"] == "EXPERIMENTAL")
ok("V2 central question answer not upgraded", nrep > 0 or r["central_question"]["answer"] == "NOT ESTABLISHED")
ok("V2 verified generation not above G0 without a promoted, validated change", r["current_generation"]["verified"] == "G0" or nrep > 0)

cited = {i for c in r["capabilities"] for i in c["evidence"]} | {i for b in r["blockers"] for i in b["evidence"]} | {a["evidence"] for a in r["activity"]}
ok("V3 every cited evidence id exists", cited <= set(ev), str(sorted(cited - set(ev))))

for e in r["evidence"]:
    if e["repo"] != THIS:
        print(f"NOT CHECKED OFFLINE {e['id']} external repository {e['repo']}@{e['commit'][:12]}"); continue
    for p in e["pins"]:
        if e["commit"] == "SELF":
            fp = os.path.join(ROOT, p["path"]); b = open(fp, "rb").read() if os.path.exists(fp) else None
        else:
            b = blob(e["commit"], p["path"])
        ok(f"V4 {e['id']} {p['path']}", b is not None and hashlib.sha256(b).hexdigest() == p["sha256"],
           "missing" if b is None else ("" if hashlib.sha256(b).hexdigest() == p["sha256"] else "sha256 mismatch"))

rc = subprocess.run([sys.executable, "-I", "-B", os.path.join(ROOT, "RSI-X", "tools", "build_status.py"), "--check"], capture_output=True, text=True)
ok("V5 generated files match registry", rc.returncode == 0, rc.stdout.strip())

MD = ["README.md", "CURRENT_STATUS.md", "EVIDENCE_INDEX.md", "TIMELINE.md", "ACCEPTANCE_MATRIX.md", "LIMITATIONS.md", "REPRODUCIBILITY.md", "RESEARCH_OVERVIEW.md", "GENERATIONS.md"]
broken = []
for m in MD:
    fp = os.path.join(ROOT, m)
    if not os.path.exists(fp): broken.append(f"{m} (file missing)"); continue
    for link in re.findall(r"\]\(([^)\s]+)\)", open(fp).read()):
        if re.match(r"[a-z]+:", link) or link.startswith("#"): continue
        if not os.path.exists(os.path.join(ROOT, os.path.dirname(m), link.split("#")[0])): broken.append(f"{m} -> {link}")
ok("V6 relative links resolve", not broken, "; ".join(broken[:8]))

st = json.load(open(os.path.join(ROOT, "status.json")))
ok("V7 status.json replication count matches registry", st["independent_replications"] == nrep)

man = os.path.join(ROOT, "RSI-X", "SHA256SUMS.txt"); bad = []
if os.path.exists(man):
    for line in open(man).read().splitlines():
        h, p = line.split(None, 1); fp = os.path.join(ROOT, p.strip())
        if not os.path.exists(fp) or hashlib.sha256(open(fp, "rb").read()).hexdigest() != h: bad.append(p)
ok("V8 RSI-X/SHA256SUMS.txt", os.path.exists(man) and not bad, f"{len(bad)} mismatched")

n_ok = sum(1 for _, c, _ in res if c)
print(f"RSI-X HQ VERIFY: {'PASS' if n_ok == len(res) else 'FAIL'} ({n_ok}/{len(res)})")
sys.exit(0 if n_ok == len(res) else 1)
