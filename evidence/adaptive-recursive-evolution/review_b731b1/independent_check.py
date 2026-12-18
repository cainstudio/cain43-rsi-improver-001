#!/usr/bin/env python3
"""Independent forensic check of LIB-1 (la-lib1-90ab58 @ d5005f4), by session b731b1 (not the author).
It does NOT use LIB-1's verify.py or analyze.py for its conclusions. It re-derives everything from the published raw
files and from drand directly.
    python3 -I independent_check.py CLONE OUT_JSON [--rerun-all WORKERS]"""
import hashlib, json, math, os, random, statistics, subprocess, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor

C, OUT = sys.argv[1], sys.argv[2]
RERUN = int(sys.argv[sys.argv.index("--rerun-all") + 1]) if "--rerun-all" in sys.argv else 0
res, problems = {}, []


def H(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()


# 1 manifest
bad = []
for line in open(os.path.join(C, "SHA256SUMS.txt")):
    h, p = line.rstrip("\n").split("  ", 1); p = p[2:] if p.startswith("./") else p
    if not os.path.isfile(os.path.join(C, p)) or H(os.path.join(C, p)) != h: bad.append(p)
res["manifest_mismatches"] = bad; problems += [f"manifest: {p}" for p in bad]

# 2 preregistration hash, and its declared value in the report
pre = H(os.path.join(C, "PREREGISTRATION.md")); res["prereg_sha256"] = pre
declared = open(os.path.join(C, "PREREGISTRATION.sha256")).read().split()[0]
if pre != declared: problems.append("PREREGISTRATION.md differs from PREREGISTRATION.sha256")

# 3 drand: fetched here from relays, never from the package
S = json.load(open(os.path.join(C, "confirm", "SEEDS.json")))
fetched = {}
for base in ("https://api.drand.sh", "https://api2.drand.sh", "https://api3.drand.sh", "https://drand.cloudflare.com"):
    try:
        req = urllib.request.Request(f"{base}/public/{S['round']}", headers={"User-Agent": "curl/8"})
        fetched[base] = json.loads(urllib.request.urlopen(req, timeout=20).read())["randomness"]
    except Exception as e:
        fetched[base] = f"ERROR {type(e).__name__}"
ok_vals = {v for v in fetched.values() if not v.startswith("ERROR")}
res["drand_fetched_now"] = fetched
if ok_vals != {S["randomness"]}: problems.append(f"drand randomness mismatch or unavailable: {fetched}")
if hashlib.sha256(bytes.fromhex(S["signature"])).hexdigest() != S["randomness"]: problems.append("SEEDS.json randomness != sha256(signature)")
info = json.loads(urllib.request.urlopen(urllib.request.Request("https://api.drand.sh/info", headers={"User-Agent": "curl/8"}), timeout=20).read())
t_round = info["genesis_time"] + (S["round"] - 1) * info["period"]
res["round_time_utc"] = __import__("time").strftime("%Y-%m-%dT%H:%M:%SZ", __import__("time").gmtime(t_round))

# 4 seeds re-derived by the published rule; raw files are exactly those seeds
seeds = [int(hashlib.sha256(f"{S['randomness']}:{i}".encode()).hexdigest()[:8], 16) + 10_000_000 for i in range(len(S["seeds"]))]
if seeds != S["seeds"]: problems.append("seeds do not follow the published derivation rule")
files = sorted(f for f in os.listdir(os.path.join(C, "confirm")) if f.startswith("world_"))
if sorted(f"world_{s}.json" for s in seeds) != files: problems.append("raw world files != derived seeds")
res["n_worlds"], res["n_unique_seeds"] = len(files), len(set(seeds))
W = [json.load(open(os.path.join(C, "confirm", f"world_{s}.json"))) for s in seeds]
code_h = H(os.path.join(C, "code", "lib1.py"))
if any(w["code_sha256"] != code_h for w in W): problems.append("a world records a different lib1.py hash than the published code")


# 5 my own statistics (separate implementation): mean, percentile CI and a t-interval, from raw rows
def rate(w, g, arm, split, md=0):
    rows = [r for r in w["generations"][g]["arms"][arm]["tests"][split] if r[2] >= md]
    return sum(r[0] for r in rows) / len(rows)


def ci(d, seed):
    rng = random.Random(f"b731b1|{seed}"); n = len(d)
    bs = sorted(statistics.fmean(rng.choices(d, k=n)) for _ in range(20000))
    m, sd = statistics.fmean(d), statistics.stdev(d)
    t = 2.0395  # t_{0.975, 31}
    return {"mean": round(m, 4), "pct95": [round(bs[500], 4), round(bs[19499], 4)], "t95": [round(m - t * sd / math.sqrt(n), 4), round(m + t * sd / math.sqrt(n), 4)],
            "wins": sum(x > 0 for x in d), "n": n}


G = len(W[0]["generations"]) - 1
X = {}
X["H1 LIB_INHERIT-MATCHED motif d>=4 G3"] = ci([rate(w, G, "LIB_INHERIT", "test_motif", 4) - rate(w, G, "MATCHED", "test_motif", 4) for w in W], 1)
X["H2 LIB_INHERIT-LIB_RANDOM"] = ci([rate(w, G, "LIB_INHERIT", "test_motif", 4) - rate(w, G, "LIB_RANDOM", "test_motif", 4) for w in W], 2)
X["H3 LIB_INHERIT-FRAGMENT_CACHE"] = ci([rate(w, G, "LIB_INHERIT", "test_motif", 4) - rate(w, G, "FRAGMENT_CACHE", "test_motif", 4) for w in W], 3)
X["H4 LIB_INHERIT-FRESH_LINEAGE"] = ci([rate(w, G, "LIB_INHERIT", "test_motif", 4) - rate(w, G, "FRESH_LINEAGE", "test_motif", 4) for w in W], 4)
X["H5 gap(G3)-gap(G1)"] = ci([(rate(w, G, "LIB_INHERIT", "test_motif", 4) - rate(w, G, "MATCHED", "test_motif", 4)) - (rate(w, 1, "LIB_INHERIT", "test_motif", 4) - rate(w, 1, "MATCHED", "test_motif", 4)) for w in W], 5)
X["H6 unseen d>=4 LIB_INHERIT-MATCHED"] = ci([rate(w, G, "LIB_INHERIT", "test_unseen", 4) - rate(w, G, "MATCHED", "test_unseen", 4) for w in W], 6)
X["H7 struct LIB_INHERIT-BASE"] = ci([rate(w, G, "LIB_INHERIT", "test_struct") - rate(w, G, "BASE", "test_struct") for w in W], 7)
res["independent_contrasts"] = X
A = json.load(open(os.path.join(C, "confirm", "ANALYSIS.json")))
res["author_means"] = {k: round(v["mean"], 4) for k, v in A["contrasts"].items()}

# 6 per-generation promotions, library size, and harm vs library size
promo = [[sum(1 for e in w["generations"][g]["promotion_log"] if e.get("promoted") or e.get("decision") == "PROMOTED") for w in W] for g in range(G + 1)]
res["promotions_mean_per_gen"] = [round(statistics.fmean(p), 3) for p in promo]
libsz = [[len(w["generations"][g]["lib_E"]) for w in W] for g in range(G + 1)]
res["library_size_mean_per_gen"] = [round(statistics.fmean(x), 2) for x in libsz]
harm = [[rate(w, g, "LIB_INHERIT", "test_unseen") - rate(w, g, "BASE", "test_unseen") for w in W] for g in range(G + 1)]
res["unseen_all_depth_LIB_minus_BASE_per_gen"] = [round(statistics.fmean(h), 4) for h in harm]
xs = [libsz[g][i] for g in range(G + 1) for i in range(len(W))]; ys = [harm[g][i] for g in range(G + 1) for i in range(len(W))]
mx, my = statistics.fmean(xs), statistics.fmean(ys)
res["corr_library_size_vs_unseen_harm"] = round(sum((a - mx) * (b - my) for a, b in zip(xs, ys)) / math.sqrt(sum((a - mx) ** 2 for a in xs) * sum((b - my) ** 2 for b in ys)), 4)
ops_ = {a: round(statistics.fmean(sum(r[1] for g in range(G + 1) for sp in ("test_motif",) for r in w["generations"][g]["arms"][a]["tests"][sp]) for w in W)) for a in ("BASE", "MATCHED", "LIB_INHERIT")}
res["test_motif_ops_mean_all_gens"] = ops_
res["invention_ops_E_cum_final_mean"] = round(statistics.fmean(w["generations"][G]["inv_ops_E_cum"] for w in W))

# 7 re-execute every world with the published code and compare byte-for-byte
if RERUN:
    def one(s):
        r = subprocess.run([sys.executable, "-I", "-B", os.path.join(C, "code", "lib1.py"), str(s)], capture_output=True, timeout=7200).stdout
        return s, r == open(os.path.join(C, "confirm", f"world_{s}.json"), "rb").read()
    with ThreadPoolExecutor(RERUN) as ex: rr = dict(ex.map(one, seeds))
    res["rerun_identical"] = sum(rr.values()); res["rerun_total"] = len(rr)
    problems += [f"world {s} not reproduced" for s, ok in rr.items() if not ok]
res["problems"] = problems
json.dump(res, open(OUT, "w"), indent=1)
print(json.dumps({k: v for k, v in res.items() if k not in ("drand_fetched_now",)}, indent=1))
