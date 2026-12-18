#!/usr/bin/env python3
"""Offline verifier for PS1-EXP1 evidence packages (b731b1). FAIL-CLOSED: anything missing or inconsistent fails.
It trusts nothing the package asserts: sources are hashed against the freeze, lineage ids are re-derived from an
AUDITOR-SUPPLIED drand beacon, every generation transition and gate decision is replayed, every statistic is recomputed,
published statuses are compared with recomputed ones, and k randomly chosen cells are RE-EXECUTED from frozen source.

    python3 -I -B verify_ps1.py --pkg PKG_DIR --repo REPO_ROOT --beacon AUDITOR_BEACON.json [--audit-k K] [--json OUT]

A PASS means: the package is internally consistent, matches its frozen inputs, and sampled cells reproduce.
It does NOT mean the scientific hypotheses are true, and it is not an independent replication."""
import hashlib, json, os, random, subprocess, sys, tempfile

SRC = ["studies/ps1/ps1.py", "studies/ps1/exp1.py", "studies/ps1/analyze.py", "engine/improver2.py", "engine/improver3.py"]
FINAL_ARMS = ["G0", "RAND_G3", "HYP_FROZEN_G3", "HYP_LEARN_G1", "HYP_LEARN_G2", "HYP_LEARN_G3", "ONE_SHOT_POOLED", "RANDOM_SELF_MOD"]


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def canon(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"), default=str)


def ghash(I):
    return hashlib.sha256(json.dumps(I, sort_keys=True, separators=(",", ":"), default=str).encode()).hexdigest()[:16]


def bhash(I):
    return ghash({k: v for k, v in I.items() if k != "H"})


def lineage_ids(randomness, n):
    return [hashlib.sha256(f"{randomness}|ps1-exp1|{i}".encode()).hexdigest()[:12] for i in range(n)]


def apply_diff(snap, diffs):
    s = json.loads(json.dumps(snap))
    for d in diffs:
        keys = [k for k in d["path"].split("/") if k]
        cur = s
        for k in keys[:-1]: cur = cur.setdefault(k, {})
        if d["after"] is None and keys[-1] in cur: del cur[keys[-1]]
        else: cur[keys[-1]] = d["after"]
    return s


def main():
    a = sys.argv[1:]
    arg = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    pkg, repo, beacon_p = arg("--pkg"), arg("--repo"), arg("--beacon")
    audit_k = int(arg("--audit-k", "6")); jout = arg("--json")
    checks = {}
    def rec(name, bad, note=""):
        checks[name] = {"status": "FAIL" if bad else "PASS", "problems": bad[:30], "note": note}

    # V1 freeze: preregistration and source identity
    bad = []
    try:
        F = json.load(open(os.path.join(pkg, "FROZEN.json")))
        if sha(os.path.join(pkg, "PREREGISTRATION.md")) != F["prereg_sha256"]: bad.append("PREREGISTRATION.md differs from the frozen hash")
        for p in SRC:
            if sha(os.path.join(repo, p)) != F["source_sha256"].get(p): bad.append(f"{p} differs from the frozen source hash")
        if set(F["source_sha256"]) != set(SRC): bad.append("frozen source list differs from the verifier's list")
    except Exception as e:
        F = None; bad.append(f"FROZEN.json missing or unreadable ({type(e).__name__})")
    rec("V1 freeze and source identity", bad)
    if F is None: return finish(checks, jout)

    # V2 seeds: lineage ids from the auditor's beacon (never from the package)
    bad = []
    try:
        B = json.load(open(beacon_p))
        if int(B["round"]) != int(F["drand_round"]): bad.append(f"beacon round {B['round']} != frozen round {F['drand_round']}")
        if str(B.get("chain_hash", "")).lower() != F["drand_chain_hash"].lower(): bad.append("beacon chain differs from the frozen chain")
        if B.get("signature") and hashlib.sha256(bytes.fromhex(B["signature"])).hexdigest() != B["randomness"]: bad.append("randomness != sha256(signature)")
        pb = os.path.join(pkg, "BEACON.json")
        if os.path.isfile(pb) and json.load(open(pb)).get("randomness") != B["randomness"]: bad.append("the package's BEACON.json differs from the auditor's beacon")
        ids = lineage_ids(B["randomness"], int(F["n_lineages"]))
        listed = [l.strip() for l in open(os.path.join(pkg, "LINEAGE_IDS.txt")) if l.strip()]
        if listed != ids: bad.append("LINEAGE_IDS.txt is not the list derived from the beacon")
        if len(set(ids)) != len(ids): bad.append("duplicate derived lineage ids")
    except Exception as e:
        B, ids = None, []; bad.append(f"beacon or LINEAGE_IDS.txt unusable ({type(e).__name__}: {e})")
    rec("V2 seed provenance (drand)", bad, f"{len(ids)} lineages derived")

    # V3 raw integrity and completeness
    bad, recs = [], {}
    try:
        lock = json.load(open(os.path.join(pkg, "RAW_LOCK.json")))
        rawd = os.path.join(pkg, "RAW")
        present = sorted(f for f in os.listdir(rawd) if f.endswith(".json"))
        if sorted(lock) != present: bad.append(f"RAW_LOCK lists {len(lock)} files, RAW/ holds {len(present)}")
        for f in present:
            if lock.get(f) != sha(os.path.join(rawd, f)): bad.append(f"RAW/{f} differs from RAW_LOCK")
            r = json.load(open(os.path.join(rawd, f)))
            if f != f"{r['lineage']}.json": bad.append(f"RAW/{f} holds lineage {r['lineage']}")
            if r["lineage"] in recs: bad.append(f"duplicate lineage {r['lineage']}")
            recs[r["lineage"]] = r
        if ids and set(recs) != set(ids): bad.append(f"raw lineages differ from the derived plan: missing {sorted(set(ids) - set(recs))[:5]}, extra {sorted(set(recs) - set(ids))[:5]}")
    except Exception as e:
        bad.append(f"raw data unusable ({type(e).__name__}: {e})")
    rec("V3 raw integrity and completeness", bad, f"{len(recs)} lineage files")

    # V4 lineage replay and gate recomputation; V5 cell structure and task-pool separation
    bad4, bad5 = [], []
    for L, r in sorted(recs.items()):
        snaps = r.get("snapshots", {})
        for h, s in snaps.items():
            if ghash(s) != h: bad4.append(f"{L}: snapshot {h} does not hash to its id")
        g0 = F["g0_hash"]
        if g0 not in snaps: bad4.append(f"{L}: frozen G0 improver {g0} missing from snapshots")
        if r.get("delta_G") != F["delta_G"] or r.get("gate_reps") != F["gate_reps"] or r.get("cfg") != F["cfg"]: bad4.append(f"{L}: configuration differs from the freeze")
        finals = {}
        for arm in ("RAND", "HYP_FROZEN", "HYP_LEARN"):
            gens = r["generations"].get(arm, [])
            if len(gens) != F["gens"]: bad4.append(f"{L} {arm}: {len(gens)} generations, frozen {F['gens']}")
            cur = g0
            for g in gens:
                t = f"{L} {arm} G{g['gen']}"
                if g["improver_before"] != cur: bad4.append(f"{t}: parent {g['improver_before']} is not the last promoted improver {cur}")
                if g["candidate"] not in snaps or g["improver_before"] not in snaps: bad4.append(f"{t}: snapshot missing"); continue
                if canon(apply_diff(snaps[g["improver_before"]], g["improver_diff"])) != canon(snaps[g["candidate"]]): bad4.append(f"{t}: parent + diff != candidate")
                gt = g["gate"]
                P, Cd = snaps[g["improver_before"]], snaps[g["candidate"]]
                same = bhash(P) == bhash(Cd)
                if same:
                    want = "NO_CHANGE"
                    if gt.get("y_candidate") or gt.get("accept"): bad4.append(f"{t}: behaviourally identical candidate has gate numbers or acceptance")
                else:
                    if len(gt["y_candidate"]) != F["gate_reps"] or len(gt["y_parent"]) != F["gate_reps"]: bad4.append(f"{t}: gate replicate count"); continue
                    d = sum(gt["y_candidate"]) / len(gt["y_candidate"]) - sum(gt["y_parent"]) / len(gt["y_parent"])
                    if gt["mean_diff"] is None or abs(d - gt["mean_diff"]) > 1e-6: bad4.append(f"{t}: gate mean_diff not recomputable")
                    want = "ACCEPTED" if d >= F["delta_G"] - 1e-12 else "REJECTED"
                if g["decision"] != want: bad4.append(f"{t}: decision {g['decision']} does not follow from the gate numbers ({want})")
                if gt.get("delta_G") != F["delta_G"]: bad4.append(f"{t}: gate used delta_G {gt.get('delta_G')}, frozen {F['delta_G']}")
                exp_next = Cd if g["decision"] == "ACCEPTED" else ({**P, "H": Cd["H"]} if "H" in Cd else P)
                if g["improver_after"] != ghash(exp_next) or g["improver_after"] not in snaps: bad4.append(f"{t}: improver_after is not the parent (with carried meta-state H) or the promoted candidate")
                cur = g["improver_after"]; finals[f"{arm}_G{g['gen']}"] = cur
        expect = {"G0": g0, "RAND_G3": finals.get("RAND_G3"), "HYP_FROZEN_G3": finals.get("HYP_FROZEN_G3"), "HYP_LEARN_G1": finals.get("HYP_LEARN_G1"),
                  "HYP_LEARN_G2": finals.get("HYP_LEARN_G2"), "HYP_LEARN_G3": finals.get("HYP_LEARN_G3"), "EXTRA_SEARCH": g0}
        cells = r.get("cells", [])
        ids_c = [c["cell_id"] for c in cells]
        if len(set(ids_c)) != len(ids_c): bad5.append(f"{L}: duplicate cell ids")
        want_cells = {f"{L}:{a}:{p}:{k}" for a in FINAL_ARMS for p in ("IN", "OUT") for k in range(F["final_reps"])} | {f"{L}:EXTRA_SEARCH:IN:{k}" for k in range(F["final_reps"])} | {f"{L}:FROZEN_S0:{p}:0" for p in ("IN", "OUT")}
        if set(ids_c) != want_cells: bad5.append(f"{L}: cell set differs from the protocol (missing {sorted(want_cells - set(ids_c))[:3]}, extra {sorted(set(ids_c) - want_cells)[:3]})")
        for c in cells:
            if c["arm"] in expect and c.get("improver_hash") != expect[c["arm"]]: bad4.append(f"{c['cell_id']}: evaluated improver {c.get('improver_hash')} is not the lineage's {c['arm']} ({expect[c['arm']]})")
            x = c["outcome"] * F["n_eval"]
            if not (0 <= c["outcome"] <= 1) or abs(x - round(x)) > 1e-9: bad5.append(f"{c['cell_id']}: outcome {c['outcome']} impossible for {F['n_eval']} evaluation instances")
            if c["pool"] not in ("IN", "OUT"): bad5.append(f"{c['cell_id']}: unknown pool")
            inp = r["cell_inputs"].get(c["cell_id"])
            if c["arm"] != "FROZEN_S0":
                if inp is None or ghash(inp["improver"]) != c.get("improver_hash") or inp["pool"] != c["pool"] or inp["lineage"] != L: bad5.append(f"{c['cell_id']}: cell input missing or inconsistent")
        if r.get("extra_rounds", 0) < 1: bad5.append(f"{L}: EXTRA_SEARCH rounds missing")
    rec("V4 lineage replay and gate recomputation", bad4)
    rec("V5 cell completeness and pool separation", bad5)

    # V6 statistics recomputed from raw; V7 published statuses equal recomputed ones
    bad6, bad7 = [], []
    try:
        with tempfile.TemporaryDirectory() as td:
            out = os.path.join(td, "r.json"); idf = os.path.join(td, "ids.txt"); open(idf, "w").write("\n".join(ids) + "\n")
            p = subprocess.run([sys.executable, "-I", "-B", os.path.join(repo, "studies/ps1/analyze.py"), os.path.join(pkg, "RAW"), out, idf], capture_output=True, text=True, timeout=3600)
            if p.returncode: bad6.append("analysis failed: " + (p.stderr or p.stdout)[-300:])
            else:
                mine, pub = json.load(open(out)), json.load(open(os.path.join(pkg, "RESULTS.json")))
                if canon(mine) != canon(pub): bad6.append("RESULTS.json differs from the analysis recomputed from RAW/")
                summ = json.load(open(os.path.join(pkg, "STATUS.json")))
                for k, v in mine["levels"].items():
                    if summ.get(k) != v["status"]: bad7.append(f"{k}: published status {summ.get(k)!r}, recomputed {v['status']!r}")
                if set(summ) - set(mine["levels"]) - {"AGI", "RSI", "SECOND_ORDER_RSI", "COMPOUNDING", "INDEPENDENT_REPLICATIONS", "SCOPE"}: bad7.append("STATUS.json has unknown keys")
                if summ.get("AGI") != "NOT ESTABLISHED" or summ.get("INDEPENDENT_REPLICATIONS") != 0: bad7.append("STATUS.json global status altered")
    except Exception as e:
        bad6.append(f"statistics unverifiable ({type(e).__name__}: {e})")
    rec("V6 statistics recomputed from raw", bad6); rec("V7 published status equals recomputed", bad7)

    # V8 audit: re-execute k cells chosen by the auditor's beacon and the raw lock
    bad, picked = [], []
    try:
        if B is None or not recs: raise ValueError("no beacon or raw data")
        seed = hashlib.sha256(bytes.fromhex(B["randomness"]) + sha(os.path.join(pkg, "RAW_LOCK.json")).encode()).digest()
        pool = sorted(cid for r in recs.values() for cid in r["cell_inputs"])
        picked = sorted(pool, key=lambda c: hashlib.sha256(seed + c.encode()).hexdigest())[:audit_k]
        for cid in picked:
            L = cid.split(":")[0]; r = recs[L]; inp = r["cell_inputs"][cid]
            c = next(x for x in r["cells"] if x["cell_id"] == cid)
            p = subprocess.run([sys.executable, "-I", "-B", os.path.join(repo, "studies/ps1/exp1.py"), "cell"], input=json.dumps(inp), capture_output=True, text=True, timeout=7200)
            got = json.loads(p.stdout.strip().splitlines()[-1])
            for f in ("program", "outcome", "ops"):
                if canon(got[f]) != canon(c[f]): bad.append(f"{cid}: re-executed {f} {got[f]} != recorded {c[f]}")
    except Exception as e:
        bad.append(f"audit could not run ({type(e).__name__}: {e})")
    rec("V8 re-execution audit", bad, f"{len(picked)} cells re-executed: {picked}")
    return finish(checks, jout)


def finish(checks, jout):
    ok = all(c["status"] == "PASS" for c in checks.values()) and len(checks) == 8
    for n, c in checks.items():
        print(f"{c['status']:5} {n}  {c['note']}")
        for x in c["problems"][:10]: print("      -", x)
    print(f"PS1-EXP1 VERIFY: {'PASS' if ok else 'FAIL'} (integrity, provenance, recomputation and sampled re-execution; not a test of the hypotheses)")
    if jout: json.dump({"overall": "PASS" if ok else "FAIL", "checks": checks}, open(jout, "w"), indent=1)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
