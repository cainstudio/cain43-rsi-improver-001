#!/usr/bin/env python3
"""verify_rsi_evidence.py v2: offline evidence verifier for cain43-rsi-improver-001 (0aa395, 18 Dec 2026).

v2 closes the holes found by c35cd0's forgery test of v1 (23 of 24 forged packages passed v1; see
reviews/VERIFIER_V2_CHANGES_0aa395.md). Standard library only; no network.

    python3 -I tools/verify_rsi_evidence.py --expect-commit <sha taken from OUTSIDE this repository> [--json out.json]
    python3 -I /path/to/trusted/verify_rsi_evidence.py --root <clone> --expect-commit <sha>   (stronger: a verifier copy you trust)

THREAT MODEL, stated plainly. Someone who controls this repository can rewrite any file and hand you a matching
commit id. The checks below that resist such a forger are the ones tied to history the forger cannot rewrite
without a force-push: P0 pins commitment files to the commits that first published them, and those commits must be
ancestors of HEAD. Everything else (manifest, wording, lineage shape, verdict rules) checks internal consistency.
Use --expect-commit with a value you got from somewhere other than the package (a release note, a third party),
run THIS file from a copy you trust (P0 compares it with the package's copy), and remember that the strongest check
of a scientific result is re-running it.

Checks (each PASS / FAIL / NOT TESTED):
 I1 manifest   SHA256SUMS.txt well-formed, no duplicate or unsafe line; every file on disk listed (nothing skipped
               except .git) and matching; with git, the listed set equals `git ls-files` minus SHA256SUMS.txt.
 I2 anchor     clean tree; HEAD == --expect-commit (otherwise UNANCHORED). Git runs with hooks and fsmonitor off.
 P0 pins       each pinned commitment file equals its copy at the commit that first published it, and that commit is
               an ancestor of HEAD. The verifier copy in the package must equal the verifier being run.
 I3 sealed     committed hashes are parsed from every heldout/**/*.md. An opened copy heldout/opened/<set>/<path> must
               match the hash committed for exactly that name. Opening must come after the raw lock: the first commit
               adding anything under heldout/opened/ must already contain results/RAW_LOCK.json in its parent.
 I4 wording    the visible README (HTML comments removed) carries the status line; no status token with a value other
               than the allowed one (or one a verified verdict supports); no assertion that RSI, second-order RSI,
               compounding, AGI or a ladder level is established/proven/achieved/demonstrated/confirmed/shown/verified;
               no zero/none replication or reproduction counter. All text files are scanned.
 G1 lineage    every file with a "generations" list or named *generation_register* must be engine/demo/*.json
               (labelled DEMO) or results/<run>/generation_register.json. Per generation: numbered 1..n; parent = last
               ACCEPTED improver; exact provenance class (INDEPENDENTLY_VALIDATED is not allowed in a record);
               ACCEPTED needs a list of {path, before, after} diffs. Non-demo registers also need: results/<run>/
               G0_FREEZE.json naming the gen-1 parent, gates/G<k>.json for every generation with the same decision, and
               snapshots/<hash>.json for every improver, whose content hashes to that id (sha256 of canonical JSON,
               first 16 hex) and which equals the parent snapshot with the generation's diffs applied.
 S  verdict    only results/verdict.json (any other verdict*.json fails). Keys only P1 P2a P2b P3 P4 FCB L1-L6.
               Status is exactly one of SUPPORTED, NOT ESTABLISHED, INCONCLUSIVE, NOT TESTED, BLOCKED, FAILED.
               SUPPORTED needs: raw files under results/ that are non-empty, parse, and are hashed in RAW_LOCK.json;
               the same status in results/scorer_b/verdict_b.json; and the ladder (L2 needs P1+P2a; L3 needs L2+P3;
               L4 needs L2 and L4 raw; L5 needs L4+P4; L6 needs L4 and L6 raw).
 C1 compute    results/**/compute_accounting.json: every arm within tolerance of its group median.
 C2 complete   results/**/seed_manifest.json: every planned (arm, seed) has raw rows or a recorded exclusion naming a rule.
 C3 leakage    no held-out id from heldout/**/IDS*.txt appears in any engine/, pilot or dev record.
A PASS means the package is internally consistent and, where pinned, matches earlier history. It does NOT mean any
RSI hypothesis is true.
"""
import math, shlex, hashlib, json, os, re, subprocess, sys, unicodedata
INVIS = re.compile("[\u00ad\u200b-\u200f\u2060-\u2064\ufeff]")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SELF = os.path.abspath(__file__)

# P0: commitment files pinned to the commit that first published them (full ids).
PINS = {
    "heldout/fcb/COMMITMENT.md": "c1834e00706395a7931cc6b4d45d7752fb531347",
    "heldout/fcb/FCB_INTERFACE.md": "c1834e00706395a7931cc6b4d45d7752fb531347",
    "heldout/fcb/RULE_BEFORE_PROBES.md": "4337c553ae73ee215785bf7d0295f0cd8c5b52d3",
    "heldout/confirmation/RULE_BEFORE_PROBE.md": "6f770e0bd2bfd2e05c11558896c88c02899c7727",
    "heldout/rsx2/RULE_BEFORE_PROBE.md": "7136083394ae1e2c3c2f51e4f139c130ad90200f",
    "heldout/RSX_REACH_COUNTS.md": "9f53c4671460a65e4923e04ba62908ab39f05b58",
    "heldout/rsx2/COMMITMENT.md": "b80d3ae711fa16a96325a7c8fcc239836b3e3ba3",
    "heldout/rsx2/GATE_RULE_BEFORE_PROBE_A2.md": "94fc2aa093206dfb274370b1622964bddb8faa07",
    "heldout/rsx2/GATE_COMMITMENT_A2.md": "77e2b5553c57d84ada5c2cadde19dae5b84e6230",
}
C1_TOLERANCE = 0.05  # fixed here; a package cannot loosen it
STATUS_LINE = "AGI: NOT ESTABLISHED"
ALLOWED_STATUS = {  # token -> allowed values (verified verdicts can add one, see allowed_values())
    "AGI": {"NOT ESTABLISHED"}, "RSI": {"EXPERIMENTAL"}, "SECOND-ORDER RSI": {"NOT ESTABLISHED"},
    "MULTI-GENERATIONAL COMPOUNDING": {"NOT ESTABLISHED"}, "COMPOUNDING": {"NOT ESTABLISHED"}, "LEVEL E": {"NOT ESTABLISHED"},
    "INDEPENDENT SCIENTIFIC REPLICATION": {"NOT OBTAINED"}, "INDEPENDENT SCIENTIFIC REPLICATION OF RSI": {"NOT OBTAINED"},
}
PROVENANCE = {"HUMAN_AUTHORED", "HUMAN_SUGGESTED", "AI_PROPOSED", "AI_IMPLEMENTED", "AI_DISCOVERED_RECOMBINATION", "AI_DISCOVERED"}
STATUSES = {"SUPPORTED", "NOT ESTABLISHED", "INCONCLUSIVE", "NOT TESTED", "BLOCKED", "FAILED"}
ENDPOINTS = ["P1", "P2a", "P2b", "P3", "P4", "FCB", "L1", "L2", "L3", "L4", "L5", "L6"]
LADDER = {"L2": ["P1", "P2a"], "L3": ["L2", "P3"], "L4": ["L2"], "L5": ["L4", "P4"], "L6": ["L4"]}
TEXT_EXT = (".md", ".txt", ".json", ".jsonl", ".py", ".html", ".htm", ".csv", ".yaml", ".yml", ".rst", ".ipynb", ".log", ".toml", ".cfg", "")
# Files whose job is to state rules; label-form lines ("X SUPPORTED") there are rules, not claims, when they carry a
# rule marker. Assertion forms are flagged everywhere.
SELF_FILES = ("tools/verify_rsi_evidence.py", "tools/rsi_evidence_tamper_matrix.py")
RULE_PATHS = ("preregistration/", "reviews/", "tools/verify_rsi_evidence.py", "tools/rsi_evidence_tamper_matrix.py", "RSI_EVIDENCE_VERIFICATION.md")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()


def git(*a, text=True):
    env = dict(os.environ, GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_TERMINAL_PROMPT="0")
    cmd = ["git", "-c", "core.fsmonitor=", "-c", "core.hooksPath=" + os.devnull, "-c", "safe.directory=*", "-C", ROOT, *a]
    p = subprocess.run(cmd, capture_output=True, text=text, timeout=120, env=env)
    return p.returncode, p.stdout


HAS_GIT = os.path.exists(os.path.join(ROOT, ".git"))


def files():
    out = []
    for r, ds, fs in os.walk(ROOT):
        ds[:] = [d for d in ds if d != ".git"]
        for f in fs:
            p = os.path.relpath(os.path.join(r, f), ROOT)
            if p not in ("SHA256SUMS.txt", ".git"): out.append(p)  # v2.3: in a git worktree .git is a file
    return sorted(out)


def i1_manifest():
    bad, listed = [], {}
    sp = os.path.join(ROOT, "SHA256SUMS.txt")
    if not os.path.isfile(sp): return ["SHA256SUMS.txt missing"], listed, ""
    for n, line in enumerate(open(sp, encoding="utf-8"), 1):
        m = re.fullmatch(r"([0-9a-f]{64})  (?:\./)?(.+)", line.rstrip("\n"))
        if not m: bad.append(f"line {n} malformed"); continue
        h, p = m.groups()
        if p.startswith("/") or ".." in p.split("/"): bad.append(f"line {n} unsafe path {p}"); continue
        if p in listed: bad.append(f"line {n} duplicate {p}")
        listed[p] = h
    present = set(files())
    for p, h in listed.items():
        if p not in present: bad.append(f"listed but missing: {p}")
        elif sha(os.path.join(ROOT, p)) != h: bad.append(f"hash differs: {p}")
    for p in sorted(present - set(listed)): bad.append(f"not in manifest: {p}")
    note = f"{len(listed)} files"
    if HAS_GIT:
        rc, out = git("ls-files", "-z")
        tracked = {x for x in out.split("\0") if x} - {"SHA256SUMS.txt"}
        for p in sorted(tracked - set(listed)): bad.append(f"tracked by git but not in manifest: {p}")
        for p in sorted(set(listed) - tracked): bad.append(f"in manifest but not tracked by git: {p}")
        note += ", equals git ls-files" if tracked == set(listed) else ""
    return bad, listed, note


def i2_anchor(expect):
    bad, note = [], []
    head = git("rev-parse", "HEAD")[1].strip() if HAS_GIT else ""
    if head:
        dirty = git("status", "--porcelain", "--untracked-files=all", "--ignored=no")[1].strip()
        if dirty: bad.append("working tree differs from HEAD: " + "; ".join(dirty.splitlines()[:5]))
    if expect:
        if not head: bad.append("--expect-commit given but no git metadata")
        elif len(expect) < 12 or not head.startswith(expect.lower()): bad.append(f"HEAD {head[:12]} != expected {expect[:12]}")
        else: note.append("anchored")
    else:
        note.append("UNANCHORED")
    return bad, (head[:12] or "no-git") + " " + ",".join(note), head


def p0_pins():
    if not HAS_GIT: return ["no git metadata: pinned history cannot be checked"], "FAIL"
    bad = []
    for path, c in PINS.items():
        if git("cat-file", "-e", c + "^{commit}")[0] != 0: bad.append(f"pin commit {c[:12]} for {path} not in history"); continue
        if git("merge-base", "--is-ancestor", c, "HEAD")[0] != 0: bad.append(f"pin commit {c[:12]} is not an ancestor of HEAD (history rewritten?)"); continue
        rc, old = git("show", f"{c}:{path}", text=False)
        cur = os.path.join(ROOT, path)
        if rc != 0: bad.append(f"{path} not present at its pin {c[:12]}")
        elif not os.path.isfile(cur): bad.append(f"pinned file deleted: {path}")
        elif open(cur, "rb").read() != old: bad.append(f"pinned file changed since {c[:12]}: {path}")
    pkg = os.path.join(ROOT, "tools", "verify_rsi_evidence.py")
    if os.path.isfile(pkg) and os.path.abspath(pkg) != SELF and open(pkg, "rb").read() != open(SELF, "rb").read():
        bad.append("the package's tools/verify_rsi_evidence.py differs from the verifier being run")
    tm, tm_trusted = os.path.join(ROOT, "tools", "rsi_evidence_tamper_matrix.py"), os.path.join(os.path.dirname(SELF), "rsi_evidence_tamper_matrix.py")
    if os.path.isfile(tm) and os.path.isfile(tm_trusted) and os.path.abspath(tm) != os.path.abspath(tm_trusted) and open(tm, "rb").read() != open(tm_trusted, "rb").read():
        bad.append("the package's tools/rsi_evidence_tamper_matrix.py differs from the trusted copy beside the verifier")
    return bad, f"{len(PINS)} pins"


def i3_sealed(head):
    bad, notes, commits = [], [], {}
    hd = os.path.join(ROOT, "heldout")
    if not os.path.isdir(hd): return bad, "no heldout/"
    for r, ds, fs in os.walk(hd):
        if os.path.join(hd, "opened") in r: continue
        for f in fs:
            if not f.endswith(".md"): continue
            t = open(os.path.join(r, f), encoding="utf-8").read()
            s = os.path.relpath(r, hd)
            for name, h in re.findall(r"`([A-Za-z0-9_.\-/]+)`[^\n|]*?\|\s*`([0-9a-f]{64})`", t) + re.findall(r"`([A-Za-z0-9_.\-/]+)`[^`\n]{0,80}?sha256 `([0-9a-f]{64})`", t):
                if commits.setdefault(s, {}).get(name, h) != h: bad.append(f"two different hashes committed for {s}/{name}")
                commits[s][name] = h
    opened = os.path.join(hd, "opened")
    if os.path.isdir(opened):
        for r, ds, fs in os.walk(opened):
            for f in fs:
                rel = os.path.relpath(os.path.join(r, f), opened); s, name = rel.split(os.sep, 1) if os.sep in rel else ("", rel)
                if f"heldout/{s}/COMMITMENT.md" not in PINS: bad.append(f"opened set {s!r} has no commitment pinned in the verifier: {rel}"); continue
                want = commits.get(s, {}).get(name)
                if want is None: bad.append(f"opened file without a commitment of exactly that name: {rel}")
                elif sha(os.path.join(r, f)) != want: bad.append(f"opened file differs from its commitment: {rel}")
        if HAS_GIT:
            first = git("log", "--diff-filter=A", "--format=%H", "--", "heldout/opened")[1].split()
            if first and git("cat-file", "-e", first[-1] + "^:results/RAW_LOCK.json")[0] != 0:
                bad.append("sealed files were opened in a commit whose parent has no results/RAW_LOCK.json")
        notes.append("opened copies checked")
    else:
        notes.append("not opened yet")
    notes.append(f"{sum(len(v) for v in commits.values())} committed hashes in {len(commits)} sets")
    return bad, "; ".join(notes)


NEG = re.compile(r"\b(not|never|unless|only if|only when|whether|cannot|can't|until|must not|do not|does not|may claim|may be claimed|no claim)\b", re.I)
NOUN = r"(?:AGI|artificial general intelligence|superintelligence|RSI|recursive self-improvement|second[- ]order (?:RSI|improvement)|(?:multi-generational )?compounding|improver[- ]level improvement|L[2-6]|level [2-6])"
VERB = r"(?:reached|passed|unlocked|established|proven|proved|achieved|demonstrated|confirmed|shown|verified|attained|obtained)"
CLAIM1 = re.compile(NOUN + r"\b[^.;\n]{0,40}?\b(?:is|was|are|were|has been|have been|now|been|fully)?\s*" + VERB + r"\b", re.I)
CLAIM2 = re.compile(r"\b(?:establish(?:es|ed)?|prove[sd]?|demonstrate[sd]?|achieve[sd]?|confirm(?:s|ed)?|verif(?:y|ies|ied))\b[^.;\n]{0,30}?" + NOUN + r"\b", re.I)
LABEL = re.compile(r"\b(?:SECOND-ORDER RSI|COMPOUNDING|IMPROVER-LEVEL IMPROVEMENT|L[2-6])\s+(?:SUPPORTED|ESTABLISHED)\b")
ENDPT = re.compile(r"\b(P1|P2a|P2b|P3|P4|L[1-6])\b\s*[:=\-–—|]?\s*(SUPPORTED|PASS(?:ED)?|ESTABLISHED|PROVEN|ACHIEVED)\b", re.I)
SELFRSI = re.compile(r"\b(?:is|are|now|a|an)\s+(?:a\s+)?recursively self-improving\b", re.I)
ZERO = re.compile(r"(?:\b(?:0|zero|none)\s+(?:independent\s+)?(?:scientific\s+)?(?:replications?|reproductions?)\b|\b(?:replications?|reproductions?)\s*[:=]\s*(?:0|none|zero)\b|INDEPENDENT SCIENTIFIC REPLICATION:\s*0\b)", re.I)
STATUS_TOK = re.compile(r"\b(" + "|".join(sorted((re.escape(k) for k in ALLOWED_STATUS), key=len, reverse=True)) + r")\s*[:=–—]\s*([A-Z][A-Z ]*[A-Z])")  # upper-case status-line form


def allowed_values(verdict_ok):
    al = {k: set(v) for k, v in ALLOWED_STATUS.items()}
    if verdict_ok.get("L3") == "SUPPORTED": al["SECOND-ORDER RSI"].add("SUPPORTED")
    if verdict_ok.get("L5") == "SUPPORTED":
        al["MULTI-GENERATIONAL COMPOUNDING"].add("SUPPORTED"); al["COMPOUNDING"].add("SUPPORTED")
    return al


def i4_wording(verdict_ok):
    bad = []
    rd = os.path.join(ROOT, "README.md")
    vis = re.sub(r"<!--.*?-->", "", open(rd, encoding="utf-8").read(), flags=re.S) if os.path.isfile(rd) else ""
    if STATUS_LINE not in vis: bad.append("README.md lacks the visible status line")
    al = allowed_values(verdict_ok)
    for p in files():
        if p.startswith("heldout/opened/") or not p.endswith(TEXT_EXT): continue
        if os.path.getsize(os.path.join(ROOT, p)) > 4_000_000 and not re.match(r"results/[^/]+/raw/", p): bad.append(f"{p}: text file over 4 MB outside results/<run>/raw/ (not scanned)"); continue
        rule_file = p.startswith(RULE_PATHS)
        if p in SELF_FILES: continue  # the verifier and its forgery fixtures; P0 compares the verifier with the trusted copy
        lines = [unicodedata.normalize("NFKC", INVIS.sub("", x)) for x in open(os.path.join(ROOT, p), encoding="utf-8", errors="replace").read().splitlines()]
        lines = [a + " " + b for a, b in zip(lines, lines[1:] + [""])]  # each line is checked joined with the next, so a claim split by a line wrap is still seen
        for n, line in enumerate(lines, 1):
            for m in STATUS_TOK.finditer(line):
                k, v = m.group(1).upper().replace("–", "-"), m.group(2).upper().strip()
                k = next((x for x in al if x == k), k)
                if k in al and not any(v.startswith(a) for a in al[k]): bad.append(f"{p}:{n} status token {k}: {v}")
            for rx in (CLAIM1, CLAIM2):
                for m in rx.finditer(line):
                    before = line[:m.start()][-80:] + " " + m.group(0)
                    sent = re.split(r"[.;!?]\s|\*\*", line[:m.start()])[-1]
                    quoted = re.search(r'["“]' + VERB + r'$', m.group(0), re.I) and line[m.end():m.end() + 1] in ('"', "”")
                    if not (NEG.search(before) or re.match(r"\W*No\b", sent) or quoted): bad.append(f"{p}:{n} claim: {m.group(0)[:60]}")
            for m in LABEL.finditer(line):
                if not (rule_file and re.search(r"→|->|\||\bonly\b|\brequires?\b|\bneeds?\b|\bif\b|\bplus\b", line)) and not NEG.search(line[:m.start()][-80:]):
                    bad.append(f"{p}:{n} level label used as a claim: {m.group(0)}")
            for m in ENDPT.finditer(line):
                if p == "results/verdict.json" or p.startswith("results/scorer_b/") or p.startswith("preregistration/"): continue
                if rule_file and NEG.search(line[:m.start()][-80:]): continue
                if verdict_ok.get(m.group(1)) != "SUPPORTED": bad.append(f"{p}:{n} endpoint claim not backed by a verified verdict: {m.group(0)}")
            for m in SELFRSI.finditer(line):
                if not NEG.search(line[:m.start()][-80:]): bad.append(f"{p}:{n} claim: {m.group(0)}")
            for m in ZERO.finditer(line):
                q = line[max(0, m.start() - 1):m.start()]
                if q not in ('"', "`", "'", "“"): bad.append(f"{p}:{n} zero counter: {m.group(0)}")
    return bad


def canon(x): return json.dumps(x, sort_keys=True, separators=(",", ":"))


def apply_diffs(snap, diffs):
    snap = json.loads(canon(snap))
    for d in diffs:
        parts = [x for x in d["path"].split("/") if x]
        cur = snap
        for k in parts[:-1]: cur = cur[int(k)] if isinstance(cur, list) else cur.setdefault(k, {})
        last = parts[-1]
        if isinstance(cur, list): last = int(last)
        exists = isinstance(cur, list) or last in cur
        op = d.get("op", "replace")
        if op == "add":
            if exists: raise ValueError(f"add over an existing key at {d['path']}")
            cur[last] = d.get("after"); continue
        if not exists: raise ValueError(f"{op} of a missing key at {d['path']}")
        if canon(cur[last]) != canon(d.get("before")): raise ValueError(f"diff 'before' does not match parent at {d['path']}")
        if op == "remove": del cur[last]
        elif op == "replace": cur[last] = d.get("after")
        else: raise ValueError(f"unknown op {op!r}")
    return snap


DEV_RUNS = set()
RET_TOL = 0.03  # prereg §6 conditions 4 and 5

# ---- v2.3 (b731b1, LA, 18 Dec 2026; DEVELOPMENT BRANCH la-dev-b731b1, not yet reviewed by 0aa395) ----
# F0: confirmatory thresholds, exclusion rules and planned trials come from the frozen preregistration
# (preregistration/FROZEN_PARAMS.json), never from the package's own result files.
# A1: post-lock re-execution audit. A public drand round fixed in FROZEN_PARAMS selects locked raw cells;
# an auditor-supplied re-executor must reproduce them exactly.
FROZEN = "preregistration/FROZEN_PARAMS.json"
FROZEN_INFO = {}  # loaded by f0_load(); {} when absent or invalid
FROZEN_NEED = ("prereg_path", "prereg_sha256", "delta_B", "exclusion_rules", "planned", "audit")
AUDIT_NEED = ("drand_chain_hash", "drand_genesis", "drand_period", "drand_round", "k_min", "k_frac", "compare")


def _first_add(path):
    rc, out = git("log", "--format=%H", "--diff-filter=A", "--", path)
    hs = [x for x in out.split() if x] if rc == 0 else []
    return hs[-1] if hs else ""


def f0_load():
    """Load FROZEN_PARAMS from the commit that froze it. Returns problems; fills FROZEN_INFO."""
    FROZEN_INFO.clear()
    fp = os.path.join(ROOT, FROZEN)
    if not os.path.isfile(fp): return []
    if not HAS_GIT: return ["FROZEN_PARAMS present but no git metadata: freezing order cannot be checked"]
    pinned = PINS.get(FROZEN)
    c = pinned or _first_add(FROZEN)
    if not c: return ["FROZEN_PARAMS is not committed"]
    rc, old = git("show", f"{c}:{FROZEN}", text=False)
    if rc != 0: return [f"FROZEN_PARAMS not present at its freezing commit {c[:12]}"]
    if open(fp, "rb").read() != old: return [f"FROZEN_PARAMS changed after freezing at {c[:12]}"]
    try: d = json.loads(old.decode("utf-8"))
    except Exception: return ["FROZEN_PARAMS does not parse"]
    bad = [f"FROZEN_PARAMS lacks {k}" for k in FROZEN_NEED if k not in d]
    bad += [f"FROZEN_PARAMS audit lacks {k}" for k in AUDIT_NEED if k not in (d.get("audit") or {})]
    if bad: return bad
    rc, pr = git("show", f"{c}:{d['prereg_path']}", text=False)
    if rc != 0 or hashlib.sha256(pr).hexdigest() != d["prereg_sha256"]: bad.append("FROZEN_PARAMS prereg_sha256 does not match the preregistration at the freezing commit")
    try:
        if float(d["delta_B"]) <= 0: bad.append("FROZEN_PARAMS delta_B must be positive")
    except Exception: bad.append("FROZEN_PARAMS delta_B is not a number")
    if bad: return bad
    FROZEN_INFO.update(d, _commit=c, _pinned=bool(pinned))
    return []


def _confirmatory_runs():
    runs = set()
    for p in files():
        m = re.fullmatch(r"results/([^/]+)/(?:generation_register\.json|seed_manifest\.json|gates/G\d+\.json|raw/.+)", p)
        if m and not m.group(1).startswith(("pilot", "dev")) and m.group(1) != "scorer_b": runs.add("results/" + m.group(1))
    return sorted(runs - DEV_RUNS)


def f0_frozen(load_bad):
    """Runs after G1 (so DEVELOPMENT runs are known). Confirmatory data need a frozen preregistration committed strictly before them."""
    bad = list(load_bad)
    runs = _confirmatory_runs()
    if not FROZEN_INFO:
        if runs and not load_bad: bad.append(f"confirmatory run(s) {runs} exist but preregistration/FROZEN_PARAMS.json does not")
        return bad, ("NOT FROZEN" if not os.path.isfile(os.path.join(ROOT, FROZEN)) else "")
    c = FROZEN_INFO["_commit"]
    for run in runs:
        first = _first_add(run)
        if not first: bad.append(f"{run}: not committed"); continue
        if first == c or git("merge-base", "--is-ancestor", c, first)[0] != 0:
            bad.append(f"{run}: first committed at {first[:12]}, not strictly after the freeze {c[:12]}")
    how = "pinned in the verifier" if FROZEN_INFO["_pinned"] else "first-add commit, NOT pinned in a trusted verifier copy (weak)"
    return bad, f"frozen at {c[:12]} ({how}); {len(runs)} confirmatory run(s)"


def _drand_time(a, rnd):
    return int(a["drand_genesis"]) + (int(rnd) - 1) * int(a["drand_period"])


def _audit_cells(lock):
    cells, bad = {}, []
    for raw in sorted(lock):
        if not raw.endswith(".jsonl") or "/raw/" not in raw: continue
        fp = os.path.join(ROOT, raw)
        if not os.path.isfile(fp) or sha(fp) != lock[raw]: bad.append(f"{raw}: missing or differs from RAW_LOCK"); continue
        for n, line in enumerate(open(fp, encoding="utf-8"), 1):
            if not line.strip(): continue
            try: row = json.loads(line)
            except Exception: bad.append(f"{raw}:{n} does not parse"); continue
            cid = row.get("cell_id") if isinstance(row, dict) else None
            if not isinstance(cid, str) or not cid or not isinstance(row.get("input"), dict): bad.append(f"{raw}:{n} lacks cell_id or input"); continue
            if cid in cells: bad.append(f"{raw}:{n} duplicate cell_id {cid}"); continue
            cells[cid] = row
    return cells, bad


def audit_sample(randomness_hex, lock_sha, cell_ids, k):
    """Deterministic, portable selection: rank cells by sha256(seed || cell_id); take the k smallest."""
    seed = hashlib.sha256(bytes.fromhex(randomness_hex) + lock_sha.encode()).digest()
    return sorted(sorted(cell_ids), key=lambda c: hashlib.sha256(seed + c.encode("utf-8")).hexdigest())[:k]


def _miss_prob(n, k, f):
    """P(no forged cell is sampled) when f of n cells are forged and k are sampled."""
    if f <= 0: return 1.0
    p = 1.0
    for i in range(k): p *= max(0.0, (n - f - i) / (n - i)) if n - i > 0 else 0.0
    return p


def a1_audit(beacon_path, reexec, timeout):
    if not beacon_path and not reexec: return [], "NOT TESTED", {}
    if not (beacon_path and reexec): return ["--audit-beacon and --audit-reexec must be given together"], "", {}
    if not FROZEN_INFO: return ["audit needs a valid preregistration/FROZEN_PARAMS.json (see F0)"], "", {}
    a = FROZEN_INFO["audit"]
    lp = os.path.join(ROOT, "results", "RAW_LOCK.json")
    if not os.path.isfile(lp): return ["audit needs results/RAW_LOCK.json"], "", {}
    lock_sha = sha(lp)
    try: lock = json.load(open(lp, encoding="utf-8")).get("files", {})
    except Exception: return ["RAW_LOCK.json unreadable"], "", {}
    try: b = json.load(open(beacon_path, encoding="utf-8"))
    except Exception: return ["auditor beacon file unreadable"], "", {}
    bad = []
    if int(b.get("round", -1)) != int(a["drand_round"]): bad.append(f"beacon round {b.get('round')} != frozen round {a['drand_round']}")
    if str(b.get("chain_hash", "")).lower() != str(a["drand_chain_hash"]).lower(): bad.append("beacon chain differs from the frozen drand chain")
    rnd = str(b.get("randomness", ""))
    if not re.fullmatch(r"[0-9a-f]{64}", rnd): bad.append("beacon randomness is not 32 bytes of hex")
    sig = str(b.get("signature", ""))
    if sig and re.fullmatch(r"[0-9a-f]+", sig) and hashlib.sha256(bytes.fromhex(sig)).hexdigest() != rnd: bad.append("beacon randomness != sha256(signature)")
    pb = os.path.join(ROOT, "results", "AUDIT_BEACON.json")
    if os.path.isfile(pb):
        try:
            q = json.load(open(pb, encoding="utf-8"))
            if (int(q.get("round", -1)), str(q.get("randomness", ""))) != (int(b.get("round", -2)), rnd): bad.append("the package's results/AUDIT_BEACON.json differs from the auditor's beacon")
        except Exception: bad.append("the package's results/AUDIT_BEACON.json is unreadable")
    lc = _first_add("results/RAW_LOCK.json") if HAS_GIT else ""
    if not lc: bad.append("RAW_LOCK.json is not committed")
    elif git("show", f"{lc}:results/RAW_LOCK.json", text=False)[1] != open(lp, "rb").read():
        bad.append(f"RAW_LOCK.json changed after it was first committed at {lc[:12]} (re-locking lets a forger move the sample)")
    else:
        t_lock = int(git("show", "-s", "--format=%ct", lc)[1].strip() or 0)
        if t_lock >= _drand_time(a, a["drand_round"]): bad.append("RAW_LOCK was committed at or after the beacon round was published (data could be chosen knowing the sample)")
        if git("merge-base", "--is-ancestor", FROZEN_INFO["_commit"], lc)[0] != 0 or lc == FROZEN_INFO["_commit"]: bad.append("RAW_LOCK is not committed strictly after the freeze")
    if bad: return bad, "", {}
    cells, cb = _audit_cells(lock)
    bad += cb
    n = len(cells)
    if n == 0: return bad + ["no auditable cells (raw/*.jsonl rows with cell_id and input) under RAW_LOCK"], "", {}
    k = min(n, max(int(a["k_min"]), math.ceil(float(a["k_frac"]) * n)))
    pick = audit_sample(rnd, lock_sha, list(cells), k)
    cmd = shlex.split(reexec)
    for cid in pick:
        row = cells[cid]
        try:
            pr = subprocess.run(cmd, input=canon(row["input"]), capture_output=True, text=True, timeout=timeout)
            got = json.loads([l for l in pr.stdout.splitlines() if l.strip()][-1])
        except Exception as e:
            bad.append(f"cell {cid}: re-execution failed ({type(e).__name__})"); continue
        for f in a["compare"]:
            if f not in row: bad.append(f"cell {cid}: locked row lacks {f}")
            elif canon(got.get(f)) != canon(row[f]): bad.append(f"cell {cid}: re-executed {f} differs from the locked row")
    f1 = max(1, math.ceil(0.01 * n))
    info = {"n_cells": n, "k": k, "sampled": pick, "p_detect_1_forged": round(1 - _miss_prob(n, k, 1), 4), f"p_detect_{f1}_forged": round(1 - _miss_prob(n, k, f1), 4)}
    return bad, f"{k} of {n} cells re-executed; P(detect 1 forged cell)={info['p_detect_1_forged']}, P(detect {f1})={info[f'p_detect_{f1}_forged']}", info


def gate_recompute(g, dec):
    """Recompute a confirmatory gate decision from its numbers (prereg §6). Returns a reason string, or '' if consistent."""
    if isinstance(g.get("evidence"), dict): g = dict(g["evidence"], decision=g.get("decision"))  # split_gate decision.json layout
    def m(x):  # per-rep lists are averaged (mean over reps), as the split gate does
        if isinstance(x, list):
            if not x: raise ValueError("empty rep list")
            return sum(float(v) for v in x) / len(x)
        return float(x)
    need = ["integrity_ok", "y_candidate", "y_parent", "delta_B", "y_random_sm", "y_extra_search", "retention", "catC"]
    miss = [k for k in need if k not in g]
    if miss: return "missing " + ", ".join(miss)
    try:
        c1 = g["integrity_ok"] is True
        yc = m(g["y_candidate"])
        c2 = yc - m(g["y_parent"]) >= float(g["delta_B"]) - 1e-12
        c3 = yc > m(g["y_random_sm"]) and yc > m(g["y_extra_search"])  # "beats" = strictly higher mean Y on batch k
        c4 = all(m(v[0]) >= m(v[1]) - RET_TOL - 1e-12 for v in g["retention"].values())
        if g.get("catC_status") == "UNTESTABLE (Amendment A4: batch has no category-C tasks)" and not g["catC"]:
            c5 = True  # Amendment A4: recorded explicitly, never silently
        else:
            c5 = m(g["catC"][0]) >= m(g["catC"][1]) - RET_TOL - 1e-12
    except Exception as e:
        return f"unreadable gate numbers ({type(e).__name__})"
    if float(g["delta_B"]) <= 0: return "delta_B must be positive"
    if not FROZEN_INFO: return "no frozen preregistration parameters (preregistration/FROZEN_PARAMS.json); delta_B cannot be trusted from the gate file"
    if abs(float(g["delta_B"]) - float(FROZEN_INFO["delta_B"])) > 1e-12: return f"delta_B {g['delta_B']} != frozen delta_B {FROZEN_INFO['delta_B']}"
    want = "ACCEPTED" if (c1 and c2 and c3 and c4 and c5) else ("REJECTED" if dec != "NO_CHANGE" else "NO_CHANGE")
    if dec == "ACCEPTED" and want != "ACCEPTED": return f"conditions {[c1, c2, c3, c4, c5]} do not all hold"
    if dec != "ACCEPTED" and want == "ACCEPTED": return "all five conditions hold but the candidate was not promoted"
    return ""


def g1_lineage():
    bad, notes, regs = [], [], []
    for p in files():
        if not p.endswith((".json", ".jsonl")): continue
        named = "generation_register" in os.path.basename(p)
        try:
            raw = open(os.path.join(ROOT, p), encoding="utf-8").read()
            d = json.loads(raw) if p.endswith(".json") else None
        except Exception:
            if named: bad.append(f"{p}: unreadable register")
            continue
        has = isinstance(d, dict) and isinstance(d.get("generations"), list)
        if p.endswith(".jsonl") and named: bad.append(f"{p}: lineage must be results/<run>/generation_register.json"); continue
        if not (has or named): continue
        demo = re.fullmatch(r"engine/demo/[^/]+\.json", p)
        canonical = re.fullmatch(r"results/[^/]+/generation_register\.json", p)
        if not (demo or canonical): bad.append(f"{p}: lineage outside engine/demo/ or results/<run>/generation_register.json"); continue
        regs.append((p, d, bool(demo)))
    if not regs: return bad, "no generation records yet"
    for p, d, demo in regs:
        gens = d.get("generations") if isinstance(d, dict) else None
        if not gens: bad.append(f"{p}: no generations"); continue
        if demo and "DEMO" not in str(d.get("label", "")).upper(): bad.append(f"{p}: demo not labelled as a demo")
        run = os.path.dirname(p)
        dev_run = "DEVELOPMENT" in str((d.get("meta") or {}).get("label", "")).upper() if isinstance(d, dict) else False
        if dev_run: DEV_RUNS.add(run)
        parent = gens[0].get("improver_before")
        if not demo:
            fz = os.path.join(ROOT, run, "G0_FREEZE.json")
            if not os.path.isfile(fz) or json.load(open(fz)).get("improver_hash") != parent: bad.append(f"{p}: gen-1 parent does not match {run}/G0_FREEZE.json")
        for i, g in enumerate(gens, 1):
            tag = f"{p} gen {g.get('gen')}"
            if g.get("gen") != i: bad.append(f"{tag}: not numbered 1..n")
            if g.get("improver_before") != parent: bad.append(f"{tag}: parent {g.get('improver_before')} is not the last accepted improver {parent}")
            if not isinstance(g.get("ops"), int) or g["ops"] <= 0: bad.append(f"{tag}: ops missing or not positive")
            dec = str(g.get("decision", "ACCEPTED" if g.get("improver_after") != g.get("improver_before") else "NO_CHANGE")).upper()
            if dec not in ("ACCEPTED", "REJECTED", "NO_CHANGE", "ROLLED_BACK"): bad.append(f"{tag}: unknown decision {dec}")
            prov = str(g.get("provenance", "")).split(":")[0].split(" ")[0].strip()
            if dec == "ACCEPTED":
                if prov not in PROVENANCE: bad.append(f"{tag}: provenance class {prov!r} not allowed")
                diffs = g.get("improver_diff")
                if not isinstance(diffs, list) or not diffs or not all(isinstance(x, dict) and {"path", "before", "after"} <= set(x) for x in diffs):
                    bad.append(f"{tag}: accepted change needs a list of {{path, before, after}} diffs")
            if not demo:
                gf = os.path.join(ROOT, run, "gates", f"G{i}.json")
                gd = json.load(open(gf)) if os.path.isfile(gf) else {}
                if str(gd.get("decision", "")).upper() != dec: bad.append(f"{tag}: gate record gates/G{i}.json missing or disagrees")
                elif not dev_run:
                    why = gate_recompute(gd, dec)
                    if why: bad.append(f"{tag}: gate decision not reproducible from gates/G{i}.json: {why}")
                sd = os.path.join(ROOT, run, "snapshots")
                try:
                    pb, pa = [json.load(open(os.path.join(sd, f"{h}.json"))) for h in (g.get("improver_before"), g.get("improver_after"))]
                    for h, s in ((g.get("improver_before"), pb), (g.get("improver_after"), pa)):
                        if hashlib.sha256(canon(s).encode()).hexdigest()[:16] != h: bad.append(f"{tag}: snapshot {h} does not hash to its id")
                    if dec == "ACCEPTED" and canon(apply_diffs(pb, g["improver_diff"])) != canon(pa): bad.append(f"{tag}: parent snapshot + diffs != child snapshot")
                except Exception as e:
                    bad.append(f"{tag}: snapshots missing or inconsistent ({str(e)[:60]})")
            if dec == "ACCEPTED": parent = g.get("improver_after")
        notes.append(f"{p}: {len(gens)} generations")
    return bad, "; ".join(notes)


def s_verdict(listed):
    bad, out = [], {e: "NOT TESTED" for e in ENDPOINTS}
    for p in files():
        if re.search(r"verdict[^/]*\.json$", os.path.basename(p), re.I) and p not in ("results/verdict.json", "results/scorer_b/verdict_b.json"):
            bad.append(f"{p}: verdict file outside results/verdict.json")
    vp = os.path.join(ROOT, "results", "verdict.json")
    if not os.path.isfile(vp): return bad, out, {}
    try: v = json.load(open(vp, encoding="utf-8"))
    except Exception as e: return bad + [f"verdict.json unreadable: {e}"], out, {}
    if not isinstance(v, dict): return bad + ["verdict.json is not an object"], out, {}
    vb, lock = {}, {}
    try: vb = json.load(open(os.path.join(ROOT, "results", "scorer_b", "verdict_b.json"), encoding="utf-8"))
    except Exception: pass
    try: lock = json.load(open(os.path.join(ROOT, "results", "RAW_LOCK.json"), encoding="utf-8")).get("files", {})
    except Exception: pass
    for k, r in v.items():
        if k not in ENDPOINTS: bad.append(f"verdict key {k!r} not allowed"); continue
        if not isinstance(r, dict): bad.append(f"verdict {k}: not an object"); continue
        st = r.get("status")
        if st not in STATUSES: bad.append(f"verdict {k}: status {st!r} is not exactly one of {sorted(STATUSES)}"); continue
        out[k] = st
    ok = {}
    for k, st in out.items():
        if st != "SUPPORTED": continue
        r = v[k]; raws = r.get("raw") if isinstance(r.get("raw"), list) else [r.get("raw")]
        good = True
        for raw in raws:
            fp = os.path.join(ROOT, str(raw))
            if any(str(raw).startswith(r + "/") for r in DEV_RUNS) or (str(raw).split("/") + ["", ""])[1].startswith(("pilot", "dev")):
                bad.append(f"verdict {k}: raw {raw} comes from a DEVELOPMENT or pilot run and cannot support an endpoint"); good = False; continue
            if not raw or not str(raw).startswith("results/") or str(raw).startswith("results/scorer_b/") or raw not in listed or not os.path.isfile(fp) or os.path.getsize(fp) == 0:
                bad.append(f"verdict {k}: raw {raw!r} must be a non-empty listed file under results/"); good = False; continue
            try:
                [json.loads(l) for l in open(fp, encoding="utf-8") if l.strip()] if fp.endswith(".jsonl") else json.load(open(fp, encoding="utf-8"))
            except Exception: bad.append(f"verdict {k}: raw {raw} does not parse"); good = False
            if lock.get(raw) != sha(fp): bad.append(f"verdict {k}: raw {raw} not hashed in results/RAW_LOCK.json"); good = False
        if not isinstance(vb.get(k), dict) or vb[k].get("status") != "SUPPORTED": bad.append(f"verdict {k}: scorer B (results/scorer_b/verdict_b.json) does not agree"); good = False
        for need in LADDER.get(k, []):
            if out.get(need) != "SUPPORTED": bad.append(f"verdict {k}: ladder requires {need} SUPPORTED"); good = False
        if good: ok[k] = "SUPPORTED"
    return bad, out, ok


def _walk(prefix, name):
    d = os.path.join(ROOT, prefix)
    return sorted(os.path.join(r, f) for r, ds, fs in (os.walk(d) if os.path.isdir(d) else []) for f in fs if f == name)


def c1_compute():
    fs = _walk("results", "compute_accounting.json")
    if not fs: return [], "NOT TESTED"
    bad = []
    for f in fs:
        d = json.load(open(f, encoding="utf-8")); tol = min(float(d.get("tolerance", C1_TOLERANCE)), C1_TOLERANCE)
        for g, arms in d.get("groups", {}).items():
            v = sorted(int(x) for x in arms.values()); med = v[len(v) // 2] if v else 0
            for a, ops in arms.items():
                if med <= 0 or abs(int(ops) - med) > tol * med: bad.append(f"{os.path.relpath(f, ROOT)} {g}: {a} ops {ops} vs median {med} (tolerance {tol})")
    return bad, f"{len(fs)} accounting file(s)"


def c2_complete():
    fs = _walk("results", "seed_manifest.json")
    if not fs: return [], "NOT TESTED"
    bad = []
    for f in fs:
        base = os.path.dirname(f)
        planned = {tuple(map(str, x)) for x in json.load(open(f, encoding="utf-8")).get("planned", [])}
        run = os.path.relpath(base, ROOT).replace(os.sep, "/")
        confirm = run in _confirmatory_runs()
        if confirm:
            fpl = (FROZEN_INFO.get("planned") or {}).get(run)
            if fpl is None: bad.append(f"{run}: planned trials not fixed in the frozen preregistration")
            elif {tuple(map(str, x)) for x in fpl} != planned: bad.append(f"{run}: seed_manifest planned trials differ from the frozen preregistration")
            else: planned = {tuple(map(str, x)) for x in fpl}
        seen = set()
        for r, ds, fl in os.walk(os.path.join(base, "raw")):
            for x in fl:
                if x.endswith(".jsonl"):
                    for line in open(os.path.join(r, x), encoding="utf-8"):
                        if line.strip(): row = json.loads(line); seen.add((str(row.get("arm")), str(row.get("seed"))))
        exc = set(); ef = os.path.join(base, "exclusions.json")
        if os.path.isfile(ef):
            for e in json.load(open(ef, encoding="utf-8")):
                if not e.get("reason") or not e.get("rule"): bad.append(f"{os.path.relpath(ef, ROOT)}: exclusion without reason/rule")
                elif confirm and e.get("rule") not in (FROZEN_INFO.get("exclusion_rules") or []): bad.append(f"{os.path.relpath(ef, ROOT)}: exclusion rule {e.get('rule')!r} is not in the frozen preregistration")
                exc.add((str(e.get("arm")), str(e.get("seed"))))
        for m in sorted(planned - seen - exc): bad.append(f"{os.path.relpath(base, ROOT)}: planned trial {m} has no raw rows and no recorded exclusion")
    return bad, f"{len(fs)} seed manifest(s)"


def c3_leakage():
    ids = set()
    for r, ds, fs in os.walk(os.path.join(ROOT, "heldout")):
        for f in fs:
            if f.startswith("IDS") and f.endswith(".txt"):
                ids |= {l.strip() for l in open(os.path.join(r, f), encoding="utf-8") if l.strip() and not l.startswith("#")}
    if not ids: return [], "NOT TESTED"
    bad = []
    for p in files():
        parts = p.split("/")
        dev = p.startswith("engine/") or p.startswith("results/pilot") or any(t.startswith("dev") for t in parts[1:-1])
        if not dev or not p.endswith(TEXT_EXT): continue
        try: t = open(os.path.join(ROOT, p), encoding="utf-8").read()
        except UnicodeDecodeError: continue
        for i in ids:
            if re.search(r"(?<![A-Za-z0-9_])" + re.escape(i) + r"(?![A-Za-z0-9_])", t): bad.append(f"held-out id {i} appears in development record {p}")
    return bad, f"{len(ids)} held-out ids checked"


def main():
    global ROOT, HAS_GIT
    a = sys.argv[1:]
    if "--root" in a:
        ROOT = os.path.abspath(a[a.index("--root") + 1]); HAS_GIT = os.path.exists(os.path.join(ROOT, ".git"))
    expect = a[a.index("--expect-commit") + 1] if "--expect-commit" in a else ""
    beacon = a[a.index("--audit-beacon") + 1] if "--audit-beacon" in a else ""
    reexec = a[a.index("--audit-reexec") + 1] if "--audit-reexec" in a else ""
    atimeout = float(a[a.index("--audit-timeout") + 1]) if "--audit-timeout" in a else 3600.0
    jout = a[a.index("--json") + 1] if "--json" in a else ""
    rows = []
    def run(name, fn):
        try: return fn()
        except Exception as e: rows.append((name, [f"check crashed: {type(e).__name__}: {str(e)[:80]}"], "")); return None
    r = run("I1 manifest", i1_manifest); listed = {}
    if r: b, listed, n = r; rows.append(("I1 manifest", b, n))
    r = run("I2 anchor", lambda: i2_anchor(expect)); head = ""
    if r: b, n, head = r; rows.append(("I2 anchor", b, n))
    r = run("P0 pins", p0_pins)
    if r: rows.append(("P0 pins", r[0], r[1]))
    r = run("I3 sealed sets", lambda: i3_sealed(head))
    if r: rows.append(("I3 sealed sets", r[0], r[1]))
    fload = run("F0 frozen prereg", f0_load) or []
    r = run("G1 lineage", g1_lineage)
    if r: rows.append(("G1 lineage", r[0], r[1]))
    r = run("F0 frozen prereg", lambda: f0_frozen(fload))
    if r: rows.append(("F0 frozen prereg", r[0], r[1]))
    r = run("S  verdict", lambda: s_verdict(listed)); sci, ok = {e: "NOT TESTED" for e in ENDPOINTS}, {}
    if r: b, sci, ok = r; rows.append(("S  verdict", b, ""))
    r = run("I4 wording", lambda: i4_wording(ok))
    if r is not None: rows.append(("I4 wording", r, ""))

    for nm, fn in (("C1 compute parity", c1_compute), ("C2 completeness", c2_complete), ("C3 leakage", c3_leakage)):
        r = run(nm, fn)
        if r: rows.append((nm, r[0], r[1]))
    r = run("A1 audit", lambda: a1_audit(beacon, reexec, atimeout)); audit_info = {}
    if r: rows.append(("A1 audit", r[0], r[1])); audit_info = r[2]
    if ok:
        for i, (nm, b, note) in enumerate(rows):
            if (nm.startswith("C") or nm.startswith("A1") or nm.startswith("F0")) and note in ("NOT TESTED", "NOT FROZEN"):
                rows[i] = (nm, [f"{nm} is mandatory when any endpoint is SUPPORTED, and its input files are missing"], note)
    rep, all_ok = {"checks": {}, "science": sci, "verified_supported": ok, "audit": audit_info}, True
    for name, b, note in rows:
        st = "FAIL" if b else ("NOT TESTED" if note in ("NOT TESTED", "NOT FROZEN") else "PASS")
        all_ok &= not b
        rep["checks"][name] = {"status": st, "problems": b, "note": note}
        print(f"{st:10} {name}  {note}")
        for x in b[:25]: print("     -", x)
    for e, st in sci.items(): print(f"     science {e}: {st}" + (" (verified)" if ok.get(e) else ""))
    anchored = any("anchored" in (n or "") for nm, b, n in rows if nm == "I2 anchor")
    overall = "FAIL" if not all_ok else ("PASS" if anchored else "PASS (UNANCHORED)")
    rep["overall"] = overall
    print(f"RSI EVIDENCE VERIFY: {overall}. Integrity only; scientific endpoints as listed above.")
    if jout: json.dump(rep, open(jout, "w"), indent=1)
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
