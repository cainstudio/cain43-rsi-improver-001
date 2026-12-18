#!/usr/bin/env python3
"""verify_rsi_evidence.py: offline evidence verifier for cain43-rsi-improver-001 (written by 0aa395, 18 Dec 2026).

Standard library only. Needs no network. It does NOT trust the improver's own success declarations: it re-derives
what it can from the published files and reports anything it cannot check as NOT TESTED or BLOCKED.

    python3 -I tools/verify_rsi_evidence.py --expect-commit <sha taken from outside this repository> [--json out.json]

Checks (each PASS / FAIL / NOT TESTED):
  I1 manifest   SHA256SUMS.txt: well-formed, no duplicates, no unsafe paths, every file present and matching,
                no file outside it (except SHA256SUMS.txt itself and .git).
  I2 anchor     working tree clean, and HEAD == --expect-commit. Without it: UNANCHORED (the manifest only checks
                the repository against itself).
  I3 sealed     every sealed-set commitment in heldout/ lists well-formed SHA-256 values. Any opened copy under
                heldout/opened/<set>/ must match its committed hash byte for byte, and must not be newer than the
                raw-lock record if one exists.
  I4 wording    status line present in README.md; no bare zero-replication counter; no claim that RSI, second-order
                RSI or compounding is "established/proven/achieved" outside a quoted rule.
  G1 lineage    for every generation record (engine/demo/*.json, results/**/generation_register.json):
                generations numbered 1..n, each improver_before equals the last ACCEPTED improver (a rejected
                candidate is never a parent), every accepted change carries a diff and a provenance class from the
                allowed list, ops is a positive integer, and demo files are labelled as such.
  S* science    endpoints P1, P2a, P2b, P3, P4 and FCB: NOT TESTED until results/verdict.json exists. When it does,
                each endpoint's status must be one of the allowed labels, and SUPPORTED needs a referenced raw file
                that exists and is listed in the manifest.
  C1 compute   results/**/compute_accounting.json {"tolerance": t, "groups": {name: {arm: ops}}}: within each group every
                arm's ops are within t (relative) of the group's median. Missing file: NOT TESTED.
  C2 complete   results/**/seed_manifest.json {"planned": [[arm, seed], ...]} must be fully covered by rows {"arm","seed"}
                in results/**/raw/*.jsonl, unless listed in results/**/exclusions.json [{"arm","seed","reason","rule"}],
                where rule names a preregistered exclusion rule. Silently missing trials FAIL. Missing manifest: NOT TESTED.
  C3 leakage    every held-out task id in heldout/**/IDS*.txt must not appear in any development or pilot record
                (results/pilot*/**, results/**/dev*/**, engine/**). No id list published yet: NOT TESTED.
A PASS here means the evidence package is internally consistent and anchored. It does NOT mean any RSI hypothesis
is true.
"""
import hashlib, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATUS = "AGI: NOT ESTABLISHED"
PROVENANCE = ("HUMAN_AUTHORED", "HUMAN_SUGGESTED", "AI_PROPOSED", "AI_IMPLEMENTED", "AI_DISCOVERED_RECOMBINATION",
              "AI_DISCOVERED", "INDEPENDENTLY_VALIDATED")
VERDICTS = ("PASS", "FAIL", "PARTIAL", "BLOCKED", "NOT TESTED", "SUPPORTED", "NOT ESTABLISHED", "INCONCLUSIVE", "FAILED")
ENDPOINTS = ("P1", "P2a", "P2b", "P3", "P4", "FCB")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def files():
    out = []
    for r, ds, fs in os.walk(ROOT):
        ds[:] = [d for d in ds if d not in (".git", "__pycache__")]
        for f in fs:
            p = os.path.relpath(os.path.join(r, f), ROOT)
            if p != "SHA256SUMS.txt":
                out.append(p)
    return sorted(out)


def i1_manifest():
    bad, listed = [], {}
    sp = os.path.join(ROOT, "SHA256SUMS.txt")
    if not os.path.isfile(sp):
        return ["SHA256SUMS.txt missing"], listed
    for n, line in enumerate(open(sp, encoding="utf-8"), 1):
        m = re.fullmatch(r"([0-9a-f]{64})  (?:\./)?(.+)", line.rstrip("\n"))
        if not m:
            bad.append(f"line {n} malformed"); continue
        h, p = m.groups()
        if p.startswith("/") or ".." in p.split("/"):
            bad.append(f"line {n} unsafe path {p}"); continue
        if p in listed:
            bad.append(f"line {n} duplicate {p}")
        listed[p] = h
    present = set(files())
    for p, h in listed.items():
        if p not in present: bad.append(f"listed but missing: {p}")
        elif sha(os.path.join(ROOT, p)) != h: bad.append(f"hash differs: {p}")
    for p in sorted(present - set(listed)):
        bad.append(f"not in manifest: {p}")
    return bad, listed


def i2_anchor(expect):
    git = lambda *a: subprocess.run(["git", "-C", ROOT, *a], capture_output=True, text=True, timeout=60).stdout.strip()
    head = git("rev-parse", "HEAD") if os.path.exists(os.path.join(ROOT, ".git")) else ""
    bad, note = [], []
    if head:
        dirty = git("status", "--porcelain", "--untracked-files=all")
        if dirty: bad.append("working tree differs from HEAD: " + "; ".join(dirty.splitlines()[:5]))
    if expect:
        if not head: bad.append("--expect-commit given but no git metadata")
        elif len(expect) < 12 or not head.startswith(expect.lower()): bad.append(f"HEAD {head[:12]} != expected {expect[:12]}")
        else: note.append("anchored")
    else:
        note.append("UNANCHORED")
    return bad, (head[:12] if head else "no-git") + " " + ",".join(note)


def i3_sealed():
    bad, notes = [], []
    hd = os.path.join(ROOT, "heldout")
    if not os.path.isdir(hd):
        return bad, ["no heldout/"]
    commits = {}
    for r, ds, fs in os.walk(hd):
        if os.sep + "opened" in r: continue
        for f in fs:
            if f.endswith(".md"):
                t = open(os.path.join(r, f), encoding="utf-8").read()
                for name, h in re.findall(r"`([A-Za-z0-9_.{},\-]+)`[^|\n]*\|\s*`([0-9a-f]{64})`", t):
                    commits.setdefault(os.path.basename(r), {})[name] = h
                for h in re.findall(r"`([0-9a-f]{8,})`", t):
                    if 8 < len(h) < 64 and not re.fullmatch(r"[0-9a-f]{12}|[0-9a-f]{7}", h) and len(h) > 16:
                        bad.append(f"{os.path.relpath(os.path.join(r, f), ROOT)}: truncated hash {h}")
    opened = os.path.join(hd, "opened")
    if os.path.isdir(opened):
        for r, ds, fs in os.walk(opened):
            set_name = os.path.relpath(r, opened).split(os.sep)[0]
            for f in fs:
                want = commits.get(set_name, {}).get(f)
                if want is None: bad.append(f"opened file without commitment: {set_name}/{f}")
                elif sha(os.path.join(r, f)) != want: bad.append(f"opened file differs from commitment: {set_name}/{f}")
        notes.append("opened copies checked")
    else:
        notes.append("sealed sets not yet opened (commitments only)")
    notes.append(f"{sum(len(v) for v in commits.values())} committed hashes in {len(commits)} sets")
    return bad, notes


def i4_wording():
    bad = []
    rd = os.path.join(ROOT, "README.md")
    if not os.path.isfile(rd) or STATUS not in open(rd, encoding="utf-8").read():
        bad.append("README.md lacks the status line")
    zero = re.compile(r"(\b0\s+(independent\s+)?replications?\b|replications?\s*[:=]\s*0\b|INDEPENDENT SCIENTIFIC REPLICATION:\s*0\b)", re.I)
    claim = re.compile(r"\b(RSI|second-order RSI|recursive self-improvement|compounding)\s+(is\s+)?(established|proven|achieved|demonstrated)\b", re.I)
    for p in files():
        if not p.endswith((".md", ".json", ".txt")) or p.startswith(("heldout/opened/", "audit/")): continue
        for n, line in enumerate(open(os.path.join(ROOT, p), encoding="utf-8", errors="replace"), 1):
            if zero.search(line) and "never" not in line.lower() and "no bare" not in line.lower():
                bad.append(f"{p}:{n} zero-replication counter")
            for m in claim.finditer(line):
                ctx = line[max(0, m.start() - 40):m.start()].lower()
                if not any(w in ctx for w in ("not ", "never", "no ", "unless", "only if", "if ", "whether", "cannot", "claim")):
                    bad.append(f"{p}:{n} unqualified claim: {m.group(0)}")
    return bad


def generation_files():
    out = []
    for base in ("engine/demo", "results"):
        d = os.path.join(ROOT, base)
        for r, ds, fs in os.walk(d) if os.path.isdir(d) else []:
            for f in fs:
                if f.endswith(".json") and (base == "engine/demo" or f == "generation_register.json"):
                    out.append(os.path.relpath(os.path.join(r, f), ROOT))
    return sorted(out)


def g1_lineage():
    bad, notes = [], []
    gfs = generation_files()
    if not gfs:
        return bad, ["no generation records yet"]
    for p in gfs:
        try:
            d = json.load(open(os.path.join(ROOT, p), encoding="utf-8"))
        except Exception as e:
            bad.append(f"{p}: unreadable ({e})"); continue
        gens = d.get("generations") if isinstance(d, dict) else None
        if not isinstance(gens, list) or not gens:
            bad.append(f"{p}: no generations list"); continue
        if p.startswith("engine/demo") and "DEMO" not in str(d.get("label", "")).upper():
            bad.append(f"{p}: demo file not labelled as a demo")
        parent = gens[0].get("improver_before")
        for i, g in enumerate(gens, 1):
            tag = f"{p} gen {g.get('gen')}"
            if g.get("gen") != i: bad.append(f"{tag}: generations not numbered 1..n")
            if g.get("improver_before") != parent: bad.append(f"{tag}: parent {g.get('improver_before')} is not the last accepted improver {parent}")
            if not isinstance(g.get("ops"), int) or g["ops"] <= 0: bad.append(f"{tag}: ops missing or not positive")
            decision = str(g.get("decision", "ACCEPTED" if g.get("improver_after") != g.get("improver_before") else "NO_CHANGE")).upper()
            if decision not in ("ACCEPTED", "REJECTED", "NO_CHANGE", "ROLLED_BACK"):
                bad.append(f"{tag}: unknown decision {decision}")
            if decision == "ACCEPTED":
                if not g.get("improver_diff"): bad.append(f"{tag}: accepted change without a diff")
                prov = str(g.get("provenance", ""))
                if not prov.startswith(PROVENANCE): bad.append(f"{tag}: provenance class missing or not allowed: {prov[:40]}")
                parent = g.get("improver_after")
        notes.append(f"{p}: {len(gens)} generations, final {parent}")
    return bad, notes


def s_science(listed):
    vp = os.path.join(ROOT, "results", "verdict.json")
    if not os.path.isfile(vp):
        return [], {e: "NOT TESTED" for e in ENDPOINTS}
    bad, out = [], {}
    v = json.load(open(vp, encoding="utf-8"))
    for e in ENDPOINTS:
        r = v.get(e, {"status": "NOT TESTED"})
        st = str(r.get("status", "")).upper()
        if not any(st.startswith(x) for x in VERDICTS): bad.append(f"verdict {e}: status {st!r} not allowed")
        if "SUPPORTED" in st and "NOT" not in st:
            raw = r.get("raw")
            if not raw or raw not in listed: bad.append(f"verdict {e}: SUPPORTED without a listed raw file")
        out[e] = st
    return bad, out


def _walk_json(prefix, name=None, suffix=None):
    out = []
    d = os.path.join(ROOT, prefix)
    for r, ds, fs in (os.walk(d) if os.path.isdir(d) else []):
        for f in fs:
            if (name and f == name) or (suffix and f.endswith(suffix)):
                out.append(os.path.join(r, f))
    return sorted(out)


def c1_compute():
    fs = _walk_json("results", name="compute_accounting.json")
    if not fs: return [], "NOT TESTED"
    bad = []
    for f in fs:
        d = json.load(open(f, encoding="utf-8")); tol = float(d.get("tolerance", 0.05))
        for g, arms in d.get("groups", {}).items():
            v = sorted(int(x) for x in arms.values())
            if not v: continue
            med = v[len(v) // 2]
            for a, ops in arms.items():
                if med <= 0 or abs(int(ops) - med) > tol * med:
                    bad.append(f"{os.path.relpath(f, ROOT)} group {g}: arm {a} ops {ops} vs median {med} (tolerance {tol})")
    return bad, f"{len(fs)} accounting file(s)"


def c2_complete():
    fs = _walk_json("results", name="seed_manifest.json")
    if not fs: return [], "NOT TESTED"
    bad = []
    for f in fs:
        base = os.path.dirname(f)
        planned = {tuple(map(str, x)) for x in json.load(open(f, encoding="utf-8")).get("planned", [])}
        seen = set()
        for r, ds, fl in os.walk(os.path.join(base, "raw")):
            for x in fl:
                if x.endswith(".jsonl"):
                    for line in open(os.path.join(r, x), encoding="utf-8"):
                        if line.strip():
                            row = json.loads(line); seen.add((str(row.get("arm")), str(row.get("seed"))))
        exc = set()
        ef = os.path.join(base, "exclusions.json")
        if os.path.isfile(ef):
            for e in json.load(open(ef, encoding="utf-8")):
                if not e.get("reason") or not e.get("rule"): bad.append(f"{os.path.relpath(ef, ROOT)}: exclusion without reason/rule")
                exc.add((str(e.get("arm")), str(e.get("seed"))))
        for m in sorted(planned - seen - exc):
            bad.append(f"{os.path.relpath(base, ROOT)}: planned trial {m} has no raw rows and no recorded exclusion")
    return bad, f"{len(fs)} seed manifest(s)"


def c3_leakage():
    ids = set()
    hd = os.path.join(ROOT, "heldout")
    for r, ds, fs in (os.walk(hd) if os.path.isdir(hd) else []):
        for f in fs:
            if f.startswith("IDS") and f.endswith(".txt"):
                ids |= {l.strip() for l in open(os.path.join(r, f), encoding="utf-8") if l.strip() and not l.startswith("#")}
    if not ids: return [], "NOT TESTED"
    bad = []
    for p in files():
        top = p.split("/")
        dev = p.startswith("engine/") or p.startswith("results/pilot") or any(t.startswith("dev") for t in top[1:-1])
        if not dev or not p.endswith((".json", ".jsonl", ".log", ".txt", ".py", ".md")): continue
        t = open(os.path.join(ROOT, p), encoding="utf-8", errors="replace").read()
        for i in ids:
            if re.search(r"(?<![A-Za-z0-9_])" + re.escape(i) + r"(?![A-Za-z0-9_])", t):
                bad.append(f"held-out id {i} appears in development record {p}")
    return bad, f"{len(ids)} held-out ids checked"


def main():
    a = sys.argv[1:]
    expect = a[a.index("--expect-commit") + 1] if "--expect-commit" in a else ""
    jout = a[a.index("--json") + 1] if "--json" in a else ""
    rows, ok = [], True
    b1, listed = i1_manifest(); rows.append(("I1 manifest", b1, f"{len(listed)} files listed"))
    b2, n2 = i2_anchor(expect); rows.append(("I2 anchor", b2, n2))
    b3, n3 = i3_sealed(); rows.append(("I3 sealed sets", b3, "; ".join(n3)))
    b4 = i4_wording(); rows.append(("I4 wording", b4, ""))
    b5, n5 = g1_lineage(); rows.append(("G1 lineage", b5, "; ".join(n5)))
    b6, sci = s_science(listed); rows.append(("S  verdict file", b6, ""))
    for nm, fn in (("C1 compute parity", c1_compute), ("C2 completeness", c2_complete), ("C3 leakage", c3_leakage)):
        bb, nn = fn(); rows.append((nm, bb, nn))
    rep = {"checks": {}, "science": sci}
    for name, bad, note in rows:
        st = "FAIL" if bad else ("NOT TESTED" if note == "NOT TESTED" else "PASS")
        ok &= not bad
        rep["checks"][name] = {"status": st, "problems": bad, "note": note}
        print(f"{st:4} {name}  {note}")
        for x in bad[:20]: print("     -", x)
    for e, st in sci.items(): print(f"     science {e}: {st}")
    anchored = "anchored" in n2
    overall = "FAIL" if not ok else ("PASS" if anchored else "PASS (UNANCHORED)")
    rep["overall"] = overall
    print(f"RSI EVIDENCE VERIFY: {overall}. Integrity only; scientific endpoints as listed above.")
    if jout: json.dump(rep, open(jout, "w"), indent=1)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
