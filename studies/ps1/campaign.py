#!/usr/bin/env python3
"""PS1-EXP1 campaign driver (b731b1).
    campaign.py freeze PKG ROUND N_LINEAGES   -> PKG/FROZEN.json (PREREGISTRATION.md must already be in PKG)
    campaign.py beacon PKG                    -> PKG/BEACON.json  (fetched from two drand relays, which must agree)
    campaign.py run PKG [WORKERS]             -> PKG/LINEAGE_IDS.txt, PKG/RAW/*.json (resumable)
    campaign.py finish PKG                    -> PKG/RAW_LOCK.json, PKG/RESULTS.json, PKG/STATUS.json"""
import hashlib, json, os, subprocess, sys, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(ROOT, "engine")); sys.path.insert(0, HERE)
CHAIN = "8990e7a9aaed2ffed73dbd7092123d6f289930540d7651336225dc172e51b2ce"   # drand mainnet (default chain)
RELAYS = ("https://api.drand.sh", "https://drand.cloudflare.com")
SRC = ["studies/ps1/ps1.py", "studies/ps1/exp1.py", "studies/ps1/analyze.py", "engine/improver2.py", "engine/improver3.py"]


def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()


def freeze(pkg, rnd, n):
    import exp1, improver2 as I2, ps1
    info = json.loads(urllib.request.urlopen(f"{RELAYS[0]}/{CHAIN}/info", timeout=20).read())
    latest = json.loads(urllib.request.urlopen(f"{RELAYS[0]}/{CHAIN}/public/latest", timeout=20).read())["round"]
    if int(rnd) <= latest: raise SystemExit(f"round {rnd} already exists (latest {latest}); choose a future round")
    F = {"study": "PS1-EXP1", "prereg_sha256": sha(os.path.join(pkg, "PREREGISTRATION.md")),
         "source_sha256": {p: sha(os.path.join(ROOT, p)) for p in SRC}, "drand_chain_hash": CHAIN, "drand_round": int(rnd),
         "drand_genesis": info["genesis_time"], "drand_period": info["period"],
         "drand_round_time_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(info["genesis_time"] + (int(rnd) - 1) * info["period"])),
         "latest_round_at_freeze": latest, "n_lineages": int(n), "cfg": exp1.CFG, "M0": ps1.M0, "gens": exp1.GENS, "gate_reps": exp1.GATE_REPS,
         "delta_G": exp1.DELTA_G, "final_reps": exp1.FINAL_REPS, "n_eval": exp1.N_EVAL, "g0_hash": exp1.ghash(exp1.G0P()),
         "lineage_id_rule": "sha256(f'{randomness}|ps1-exp1|{i}').hexdigest()[:12], i = 0..n_lineages-1"}
    json.dump(F, open(os.path.join(pkg, "FROZEN.json"), "w"), indent=1, sort_keys=True); print(json.dumps(F, indent=1)[:600])


def beacon(pkg):
    F = json.load(open(os.path.join(pkg, "FROZEN.json")))
    got = [json.loads(urllib.request.urlopen(f"{r}/{CHAIN}/public/{F['drand_round']}", timeout=30).read()) for r in RELAYS]
    if got[0]["randomness"] != got[1]["randomness"]: raise SystemExit("relays disagree")
    b = {"round": got[0]["round"], "randomness": got[0]["randomness"], "signature": got[0]["signature"], "chain_hash": CHAIN, "relays": list(RELAYS)}
    if hashlib.sha256(bytes.fromhex(b["signature"])).hexdigest() != b["randomness"]: raise SystemExit("randomness != sha256(signature)")
    json.dump(b, open(os.path.join(pkg, "BEACON.json"), "w"), indent=1); print(b["round"], b["randomness"])


def run(pkg, workers=4):
    F, B = json.load(open(os.path.join(pkg, "FROZEN.json"))), json.load(open(os.path.join(pkg, "BEACON.json")))
    for p in SRC:
        if sha(os.path.join(ROOT, p)) != F["source_sha256"][p]: raise SystemExit(f"{p} changed since the freeze")
    ids = [hashlib.sha256(f"{B['randomness']}|ps1-exp1|{i}".encode()).hexdigest()[:12] for i in range(F["n_lineages"])]
    open(os.path.join(pkg, "LINEAGE_IDS.txt"), "w").write("\n".join(ids) + "\n")
    raw = os.path.join(pkg, "RAW"); os.makedirs(raw, exist_ok=True)
    todo, running = [L for L in ids if not os.path.exists(os.path.join(raw, f"{L}.json"))], []
    t0 = time.time()
    while todo or running:
        while todo and len(running) < workers:
            L = todo.pop(0)
            running.append((L, subprocess.Popen(["nice", "-n", "15", sys.executable, "-I", "-B", os.path.join(HERE, "exp1.py"), "run", raw, L],
                                                stdout=open(os.path.join(pkg, f"log_{L}.txt"), "w"), stderr=subprocess.STDOUT)))
        time.sleep(5)
        for L, p in list(running):
            if p.poll() is not None:
                running.remove((L, p)); print(f"{time.strftime('%H:%M:%S')} {L} rc={p.returncode} done={len(ids) - len(todo) - len(running)}/{len(ids)} t={int(time.time() - t0)}s", flush=True)
                if p.returncode: raise SystemExit(f"lineage {L} failed; see log_{L}.txt (rerun resumes)")


def finish(pkg):
    raw = os.path.join(pkg, "RAW")
    json.dump({f: sha(os.path.join(raw, f)) for f in sorted(os.listdir(raw)) if f.endswith(".json")}, open(os.path.join(pkg, "RAW_LOCK.json"), "w"), indent=1, sort_keys=True)
    subprocess.run([sys.executable, "-I", "-B", os.path.join(HERE, "analyze.py"), raw, os.path.join(pkg, "RESULTS.json"), os.path.join(pkg, "LINEAGE_IDS.txt")], check=True)
    R = json.load(open(os.path.join(pkg, "RESULTS.json")))
    st = {k: v["status"] for k, v in R["levels"].items()}
    st.update({"AGI": "NOT ESTABLISHED", "RSI": "EXPERIMENTAL", "SECOND_ORDER_RSI": "see L3 (PS1 substrate only)", "COMPOUNDING": "see L5 (PS1 substrate only)",
               "INDEPENDENT_REPLICATIONS": 0, "SCOPE": "PS1 public substrate, development-scale; not ITI-1; not RSI-X confirmatory (sealed RSX-2 sets not used)"})
    json.dump(st, open(os.path.join(pkg, "STATUS.json"), "w"), indent=1, sort_keys=True); print(json.dumps(st, indent=1))


if __name__ == "__main__":
    c, pkg = sys.argv[1], sys.argv[2]
    if c == "freeze": freeze(pkg, sys.argv[3], sys.argv[4])
    elif c == "beacon": beacon(pkg)
    elif c == "run": run(pkg, int(sys.argv[3]) if len(sys.argv) > 3 else 4)
    elif c == "finish": finish(pkg)
