#!/usr/bin/env python3
"""ARX offline/online verifier. Usage (from the ARX directory of a clean clone):
    python3 -I -B verify_arx.py [--rerun K] [--tamper] [--offline]
Integrity / provenance:
 V1 frozen code: code/*.py (and the LIB-1 substrate) match the sha256 list in PREREGISTRATION.md
 V2 prereg hash: PREREGISTRATION.md matches PREREGISTRATION.sha256
 V3 seeds: confirm/SEEDS.json re-derives from its drand randomness (online: >=2 relays must agree now)
 V4 raw: one confirm/world_<seed>.json per seed, each records the frozen code + substrate hash and the frozen config
Adaptive-architecture consistency (offline, every world, every generation, every arm):
 C1 capability identity: id == sha256(chain)[:12]; provenance world == seed, born gen <= gen, strategy known
 C2 promotion: every capability born in gen g has a 'promote' decision for its chain in that gen's log of the strategy
    that created it; cost-gate promotions require after > before; LIB-1 gate promotions require after >= before
 C3 retirement: RETIRED records keep evidence and have a leave-one-out record with without >= with at retired_gen
 C4 ancestry: no capability record disappears between generations (history preserved); a RETIRED record never
    returns to ACTIVE; the library each test arm used == the ACTIVE capabilities of its lineage
 C5 compute accounting: improvement ops are cumulative and non-decreasing; MATCHED budget == B + META ops // n_test;
    MATCHED_LITE budget == B + META_LITE ops // n_test; every test row's ops <= its arm's budget
 C6 held-out separation: rebuilding the world from its seed, dev probes and meta-probes share no task with the tests
    and meta-probe motifs share no motif with training or unseen-test motifs
 C7 task identity: every test row's task fingerprint equals the rebuilt test task in that position
 C8 invocation / fallback: a row that used the library has a non-empty library; with a non-empty library and f > 0,
    a row that never entered the library phase must be solved (fallback ends early only on success); with f == 0 and
    a non-empty library every row used the library
Statistics / reproduction:
 V5 analysis: code/analyze_arx.py on the raw files reproduces confirm/ANALYSIS.json exactly
 V7 raw lock: confirm/RAW_LOCK.json lists the sha256 of every raw world file and ANALYSIS.json; all must match. Its
    audit_round is a drand round that did not exist when the lock was committed (checked against the git commit time
    of RAW_LOCK.json when git history is available)
 V6 re-execution (--rerun K): K worlds chosen by sha256(audit_round randomness + seed) are re-run and must be
    byte-identical. The sample is unknowable before the raw data are locked (fixes the LIB-1 verifier gap found by the
    b731b1 review: LIB-1's rerun sample derived from the seed randomness, so an unsampled world could be forged)
 --tamper: applies 10 forgeries to a temp copy; each must FAIL.
PASS = these artifacts are internally consistent and are what this code produces from these seeds.
It does NOT mean any hypothesis is true (scientific validity) and is NOT an independent replication."""
import hashlib, json, os, re, shutil, subprocess, sys, tempfile, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
VERSION = "1.1"  # 1.0 (as committed at 4ef038d) failed on two verifier defects; see 15_VERIFIER_RED_TEAM.md
H = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()


def load_code(root):
    sys.path[:0] = [os.path.join(root, "code"), os.path.join(root, LIB1_REL)]
    import lib1, arx  # noqa
    return lib1, arx


LIB1_REL = "../../code"   # the frozen LIB-1 substrate at the repository root (code/lib1.py)


def check_world(w, A, L, cfg, errs):
    s = w["seed"]; tag = f"world {s}"
    wb = A.build(s, cfg)
    tests = {"motif": wb["test_motif"], "unseen": wb["test_unseen"], "struct": wb["test_struct"]}
    n_test = sum(len(v) for v in tests.values())
    key = lambda t: A.task_id(t)
    tk = {key(t) for v in tests.values() for t in v}
    if tk & ({key(t) for t in wb["probe"]} | {key(t) for b in wb["meta_probe"] for t in b}):
        errs.append(f"C6 {tag}: dev probe overlaps test tasks")
    if {tuple(m) for m in wb["meta_probe_motifs"]} & {tuple(m) for m in wb["motifs"] + wb["unseen_motifs"]}:
        errs.append(f"C6 {tag}: meta-probe motif overlaps training/unseen motifs")
    prev = {}; prev_inv = None
    for g, row in enumerate(w["generations"]):
        inv = row["inv_ops_cum"]
        if prev_inv and any(inv[k] < prev_inv[k] for k in inv):
            errs.append(f"C5 {tag} g{g}: improvement ops decreased")
        prev_inv = inv
        for arm, caps in row["capabilities"].items():
            ids = {}; recs = {}
            for c in caps:
                if c["id"] != A.cap_id(c["chain"]):
                    errs.append(f"C1 {tag} g{g} {arm}: id/chain mismatch {c['id']}")
                b = c["born"]
                if b["world"] != s or b["gen"] > g or b["strategy"] not in A.STRATEGIES:
                    errs.append(f"C1 {tag} g{g} {arm}: bad provenance {c['id']}")
                ids[c["id"]] = c; recs[(c["id"], c["born"]["gen"])] = c
                if b["gen"] == g:
                    log = row["decision_logs"].get(arm, [])
                    pr = [e for e in log if e["op"] == "promote" and e["cand"] == c["chain"]]
                    if not pr:
                        errs.append(f"C2 {tag} g{g} {arm}: capability {c['id']} has no promote decision")
                    gate = A.STRATEGIES[b["strategy"]][0]
                    for e in pr:
                        if (gate == "cost" and not e["after"] > e["before"]) or (gate == "lib1" and not e["after"] >= e["before"]):
                            errs.append(f"C2 {tag} g{g} {arm}: promotion of {c['id']} not supported by its gate")
                if c["status"] == "RETIRED":
                    rg = c.get("retired_gen")
                    loo = [e for e in c["evidence"] if e.get("gen") == rg and "loo_without" in e]
                    if rg is None or not loo or loo[-1]["loo_without"] < loo[-1]["loo_with"]:
                        errs.append(f"C3 {tag} g{g} {arm}: retirement of {c['id']} lacks supporting evidence")
            # v1.1: records are keyed by (id, born gen). Re-discovery of a retired chain legitimately creates a NEW record
            # with the same id (it needs its own promote decision, checked by C2); an existing record must never vanish
            # and a RETIRED record must never become ACTIVE again.
            for rk, c in prev.get(arm, {}).items():
                if rk not in recs:
                    errs.append(f"C4 {tag} g{g} {arm}: capability record {rk[0]} (born g{rk[1]}) disappeared")
                elif c["status"] == "RETIRED" and recs[rk]["status"] == "ACTIVE":
                    errs.append(f"C4 {tag} g{g} {arm}: retired record {rk[0]} (born g{rk[1]}) returned to ACTIVE")
            prev[arm] = recs
        arms = row["arms"]; B = cfg["B"]
        for arm in ("LIB1", "ADAPT_FIXED", "META", "RANDOM_STRATEGY", "META_LITE"):
            if arms[arm]["lib"] != [c["chain"] for c in row["capabilities"][arm] if c["status"] == "ACTIVE"]:
                errs.append(f"C4 {tag} g{g} {arm}: test library != ACTIVE capabilities")
        if arms["MATCHED"]["budget"] != B + inv["META"] // n_test:
            errs.append(f"C5 {tag} g{g}: MATCHED budget does not equal B + META improvement ops / n_test")
        if arms["MATCHED_LITE"]["budget"] != B + inv["META_LITE"] // n_test:
            errs.append(f"C5 {tag} g{g}: MATCHED_LITE budget does not equal B + META_LITE improvement ops / n_test")
        for arm, a in arms.items():
            for split, ts in tests.items():
                rows = a["tests"][split]
                if len(rows) != len(ts):
                    errs.append(f"C7 {tag} g{g} {arm} {split}: row count"); continue
                for r, t in zip(rows, ts):
                    solved, ops, used, depth, tid = r
                    if tid != key(t) or depth != len(t["chain"]):
                        errs.append(f"C7 {tag} g{g} {arm} {split}: task identity mismatch"); break
                    if ops > a["budget"]:
                        errs.append(f"C5 {tag} g{g} {arm}: row ops exceed budget"); break
                    if used and not a["lib"]:
                        errs.append(f"C8 {tag} g{g} {arm}: library use reported with empty library"); break
                    if a["lib"] and a["f"] > 0 and not used and not solved:
                        errs.append(f"C8 {tag} g{g} {arm}: fallback reported without library phase on an unsolved task"); break
                    if a["lib"] and a["f"] == 0 and not used:
                        errs.append(f"C8 {tag} g{g} {arm}: library not invoked although f == 0"); break


def verify(root, rerun=0, online=True):
    errs = []
    pre = open(os.path.join(root, "PREREGISTRATION.md")).read()
    frozen = dict((f, h) for h, f in re.findall(r"^([0-9a-f]{64})  (\S+\.py)$", pre, re.M))
    if not frozen:
        errs.append("V1 no frozen hashes in prereg")
    for f, h in frozen.items():
        p = os.path.join(root, f)
        if not os.path.exists(p) or H(p) != h:
            errs.append(f"V1 {f} differs from frozen hash")
    if H(os.path.join(root, "PREREGISTRATION.md")) != open(os.path.join(root, "PREREGISTRATION.sha256")).read().split()[0]:
        errs.append("V2 PREREGISTRATION.md hash mismatch")
    # v1.1: the ARX-1 preregistration writes the round as "round **N**"; v1.0 only matched "drand round N" (the dry-run wording)
    m = re.search(r"drand round (\d+)", pre) or re.search(r"round \*\*(\d+)\*\*", pre); R = int(m.group(1)) if m else None
    S = json.load(open(os.path.join(root, "confirm/SEEDS.json")))
    sys.path.insert(0, os.path.join(root, "code"))
    import derive_seeds_arx as D
    if S["round"] != R or S["seeds"] != D.seeds_from(S["randomness"], len(S["seeds"])):
        errs.append("V3 seeds do not re-derive from the preregistered round")
    if online:
        got = {k: v for k, v in D.fetch(R).items() if "randomness" in v}
        if len(got) < 2 or {v["randomness"] for v in got.values()} != {S["randomness"]}:
            errs.append(f"V3 drand online check failed ({len(got)} relays)")
    cfg = json.load(open(os.path.join(root, "code/CONFIG.json")))
    code_h = frozen.get("code/arx.py"); lib_h = frozen.get(LIB1_REL + "/lib1.py")
    files = sorted(f for f in os.listdir(os.path.join(root, "confirm")) if f.startswith("world_"))
    if sorted(f"world_{s}.json" for s in S["seeds"]) != files:
        errs.append("V4 raw world files do not match the seed list exactly")
    L, A = load_code(root)
    for s in S["seeds"]:
        p = os.path.join(root, f"confirm/world_{s}.json")
        if not os.path.exists(p):
            continue
        w = json.load(open(p))
        if w["seed"] != s or w["code_sha256"] != code_h or w["lib1_sha256"] != lib_h or w["cfg"] != cfg:
            errs.append(f"V4 world {s}: code hash / substrate hash / config differ from frozen")
        check_world(w, A, L, cfg, errs)
    out = os.path.join(tempfile.mkdtemp(), "a.json")
    subprocess.run([sys.executable, "-I", "-B", os.path.join(root, "code/analyze_arx.py"), out] +
                   [os.path.join(root, f"confirm/{f}") for f in files], capture_output=True, check=False)
    if not os.path.exists(out) or json.load(open(out)) != json.load(open(os.path.join(root, "confirm/ANALYSIS.json"))):
        errs.append("V5 recomputed analysis differs from confirm/ANALYSIS.json")
    lockp = os.path.join(root, "confirm/RAW_LOCK.json")
    lock = json.load(open(lockp)) if os.path.exists(lockp) else None
    if not lock:
        errs.append("V7 no RAW_LOCK.json")
    else:
        for f, h in lock["sha256"].items():
            if not os.path.exists(os.path.join(root, "confirm", f)) or H(os.path.join(root, "confirm", f)) != h:
                errs.append(f"V7 {f} differs from RAW_LOCK")
        if set(lock["sha256"]) != set(files) | {"ANALYSIS.json"}:
            errs.append("V7 RAW_LOCK does not cover exactly the raw files + ANALYSIS.json")
        try:
            ct = int(subprocess.run(["git", "-C", root, "log", "-1", "--format=%ct", "--", "confirm/RAW_LOCK.json"],
                                    capture_output=True, text=True).stdout.strip() or 0)
        except Exception:
            ct = 0
        nlock = len(subprocess.run(["git", "-C", root, "log", "--format=%H", "--", "confirm/RAW_LOCK.json"],
                                   capture_output=True, text=True).stdout.split())
        if nlock > 1:
            errs.append(f"V7 RAW_LOCK.json was committed {nlock} times (re-locking could be used to fish for a favourable audit sample)")
        rt = 1595431050 + (lock["audit_round"] - 1) * 30
        if ct and rt <= ct:
            errs.append("V7 audit_round was already public when RAW_LOCK.json was committed")
        print("info: V7 lock commit time", ct or "unknown (no git)", "audit round time", rt)
    if rerun and lock:
        got = {k: v for k, v in D.fetch(lock["audit_round"]).items() if "randomness" in v}
        ar = {v["randomness"] for v in got.values()}
        if len(got) < 2 or len(ar) != 1:
            errs.append("V6 audit round not available from >=2 agreeing relays"); ar = {""}
        ar = ar.pop()
        pick = sorted(S["seeds"], key=lambda s: hashlib.sha256(f"{ar}:audit:{s}".encode()).hexdigest())[:rerun]
        print("info: V6 audit sample from round", lock["audit_round"], ":", pick)
        for s in pick:
            r = subprocess.run([sys.executable, "-I", "-B", os.path.join(root, "code/arx.py"), str(s), "--lib1",
                                os.path.join(root, LIB1_REL), os.path.join(root, "code/CONFIG.json")], capture_output=True)
            if r.stdout != open(os.path.join(root, f"confirm/world_{s}.json"), "rb").read():
                errs.append(f"V6 world {s} re-execution not byte-identical")
            else:
                print(f"V6 world {s} re-executed byte-identically")
    return errs


def tamper(root):
    """Each forgery is applied to a fresh temp copy; verification must FAIL."""
    S = json.load(open(os.path.join(root, "confirm/SEEDS.json"))); s0 = S["seeds"][0]
    wp = f"confirm/world_{s0}.json"

    def edit_world(fn):
        def f(d):
            p = os.path.join(d, wp); w = json.load(open(p)); fn(w); json.dump(w, open(p, "w"), separators=(",", ":"))
        return f

    def last_with(w, arm, pred):
        for row in reversed(w["generations"]):
            for c in row["capabilities"][arm]:
                if pred(c):
                    return row, c
        return None, None

    def fabricate(w):   # T1 fabricated successful capability
        row = w["generations"][-1]
        row["capabilities"]["META"].append({"id": "x", "chain": ["inc", "dbl"], "born": {"world": w["seed"], "gen": row["gen"], "strategy": "S0_LIB1"},
                                            "status": "ACTIVE", "evidence": [{"gen": row["gen"], "gate": "lib1", "before": 1, "after": 9}]})
        row["capabilities"]["META"][-1]["id"] = hashlib.sha256(b"inc+dbl").hexdigest()[:12]

    def false_prov(w):  # T2 false provenance
        row, c = last_with(w, "LIB1", lambda c: True); c["born"]["world"] = 12345

    def edit_promo(w):  # T3 edited promotion decision: a promotion whose gate evidence was lowered below 'before'
        for row in w["generations"]:
            for e in row["decision_logs"]["LIB1"]:
                if e["op"] == "promote":
                    e["after"] = e["before"] - 1; return

    def omit_cost(w):   # T4 omitted retrieval/improvement cost
        w["generations"][-1]["inv_ops_cum"]["META"] //= 2

    def false_fb(w):    # T5 falsely reported fallback (library phase hidden on an unsolved task)
        for row in w["generations"]:
            for arm in ("META", "LIB1", "META_LITE", "ADAPT_FIXED"):
                a = row["arms"][arm]
                if a["lib"]:
                    for r in a["tests"]["struct"]:
                        if not r[0]:
                            r[2] = 0; return

    def swap_task(w):   # T6 swapped task identity
        rows = w["generations"][-1]["arms"]["META"]["tests"]["unseen"]; rows[0], rows[1] = rows[1], rows[0]

    def forge_parent(w):  # T7 forged generation parent: a capability record vanishes from the ancestry
        g = w["generations"]
        for i in range(1, len(g)):
            if g[i - 1]["capabilities"]["LIB1"]:
                cid = g[i - 1]["capabilities"]["LIB1"][0]["id"]
                g[i]["capabilities"]["LIB1"] = [c for c in g[i]["capabilities"]["LIB1"] if c["id"] != cid]
                g[i]["arms"]["LIB1"]["lib"] = [c["chain"] for c in g[i]["capabilities"]["LIB1"] if c["status"] == "ACTIVE"]
                return

    def mod_raw(w):     # T8 modified raw result
        r = w["generations"][-1]["arms"]["META"]["tests"]["unseen"]
        for x in r:
            if not x[0]:
                x[0] = 1; return

    def worse_cap(w):   # T10 capability performing worse than its declared baseline, recorded as promoted by the cost gate
        for row in w["generations"]:
            for arm in ("ADAPT_FIXED", "META", "META_LITE"):
                for c in row["capabilities"][arm]:
                    if c["born"]["gen"] == row["gen"] and A_STR[c["born"]["strategy"]][0] == "cost":
                        for e in row["decision_logs"][arm]:
                            if e["op"] == "promote" and e["cand"] == c["chain"]:
                                e["after"] = e["before"] - 2; return
        # no cost-gate promotion in this world: fall back to recording a LIB-1 capability as cost-gate born
        row, c = last_with(w, "LIB1", lambda c: True); c["born"]["strategy"] = "S1_COST"
        for e in w["generations"][c["born"]["gen"]]["decision_logs"]["LIB1"]:
            if e["cand"] == c["chain"]:
                e["after"] = e["before"] - 2

    def prereg(d):      # T9 changed preregistration
        p = os.path.join(d, "PREREGISTRATION.md"); open(p, "a").write("\nH1 margin changed after results.\n")

    cases = [("T0 CONTROL: untampered copy (must PASS)", lambda d: None), ("T1 fabricated successful capability", edit_world(fabricate)), ("T2 false provenance", edit_world(false_prov)),
             ("T3 edited promotion decision", edit_world(edit_promo)), ("T4 omitted improvement/retrieval cost", edit_world(omit_cost)),
             ("T5 falsely reported fallback", edit_world(false_fb)), ("T6 swapped task identity", edit_world(swap_task)),
             ("T7 forged generation parent", edit_world(forge_parent)), ("T8 modified raw result", edit_world(mod_raw)),
             ("T9 changed preregistration", prereg), ("T10 capability worse than declared baseline", edit_world(worse_cap))]
    results = []
    top = os.path.abspath(os.path.join(root, "../.."))
    rel = os.path.relpath(root, top)
    for name, fn in cases:
        d = tempfile.mkdtemp(); shutil.copytree(top, os.path.join(d, "r"), ignore=shutil.ignore_patterns(".git"))
        rr = os.path.join(d, "r", rel); fn(rr)
        r = subprocess.run([sys.executable, "-I", "-B", os.path.join(rr, "verify_arx.py"), "--offline"], capture_output=True, text=True)
        detected = r.returncode != 0
        if r.returncode not in (0, 1):
            detected = False; why = ["verifier crashed: " + r.stderr.strip().splitlines()[-1] if r.stderr.strip() else "crash"]
        why = why if r.returncode not in (0, 1) else [l for l in r.stdout.splitlines() if l.startswith(("V", "C")) and not l.startswith("VERIFY")][:2]
        results.append({"case": name, "detected": detected, "first_errors": why}); shutil.rmtree(d)
        label = ("CONTROL PASS" if not detected else "CONTROL FAIL") if name.startswith("T0") else ("DETECTED" if detected else "MISSED")
        print(f"{label:12s}  {name}", why[:1])
    return results


if __name__ == "__main__":
    root = HERE
    rerun = int(sys.argv[sys.argv.index("--rerun") + 1]) if "--rerun" in sys.argv else 0
    if "--tamper" in sys.argv:
        sys.path.insert(0, os.path.join(root, "code")); sys.path.insert(0, os.path.join(root, LIB1_REL))
        import arx as _A; A_STR = _A.STRATEGIES
        res = tamper(root)
        ok = (not res[0]["detected"]) and all(r["detected"] for r in res[1:])
        json.dump(res, open(os.path.join(tempfile.gettempdir(), "arx_tamper.json"), "w"), indent=1)
        print(f"TAMPER {'ALL DETECTED, CONTROL PASSES' if ok else 'FAIL'} ({sum(r['detected'] for r in res[1:])}/{len(res) - 1} forgeries detected; control {'passed' if not res[0]['detected'] else 'FAILED'})")
        sys.exit(0 if ok else 1)
    errs = verify(root, rerun, online="--offline" not in sys.argv)
    for e in errs[:40]:
        print(e)
    print("VERIFY", "PASS" if not errs else f"FAIL ({len(errs)} errors)")
    sys.exit(1 if errs else 0)
