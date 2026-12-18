#!/usr/bin/env python3
"""LIB-1 offline/online verifier. Usage: python3 -I -B verify.py [--rerun K] [--tamper]
Checks, from a clean copy of this repository:
 V1 frozen code: code/*.py match the sha256 list printed in PREREGISTRATION.md
 V2 prereg hash: PREREGISTRATION.md matches PREREGISTRATION.sha256
 V3 seeds: confirm/SEEDS.json seeds re-derive from its drand randomness (and, with network, from drand itself)
 V4 raw: every confirm/world_<seed>.json exists for exactly those seeds and records the frozen code hash and config
 V5 analysis: re-running code/analyze.py on the raw files reproduces confirm/ANALYSIS.json exactly
 V6 re-execution (--rerun K): K worlds, chosen by sha256(randomness+'rerun'), are re-run and must be byte-identical
 --tamper: applies 6 forgeries to a temp copy and requires each to FAIL.
PASS means the numbers are what this code produces from these seeds. It does not mean a hypothesis is true."""
import hashlib, json, os, re, shutil, subprocess, sys, tempfile, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))


def H(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def verify(root, rerun=0, online=True):
    errs = []
    pre = open(os.path.join(root, "PREREGISTRATION.md")).read()
    frozen = dict((f, h) for h, f in re.findall(r"^([0-9a-f]{64})  (code/\S+\.py)$", pre, re.M))
    if not frozen:
        errs.append("V1 no frozen hashes in prereg")
    for f, h in frozen.items():
        if H(os.path.join(root, f)) != h:
            errs.append(f"V1 {f} differs from frozen hash")
    want = open(os.path.join(root, "PREREGISTRATION.sha256")).read().split()[0]
    if H(os.path.join(root, "PREREGISTRATION.md")) != want:
        errs.append("V2 PREREGISTRATION.md hash mismatch")
    S = json.load(open(os.path.join(root, "confirm", "SEEDS.json")))
    R = int(re.search(r"round (\d+)\*\*", pre).group(1)); N = int(re.search(r"\*\*N = (\d+) worlds", pre).group(1))
    if S["round"] != R or len(S["seeds"]) != N:
        errs.append("V3 seed round or count differs from prereg")
    exp = [int(hashlib.sha256(f"{S['randomness']}:{i}".encode()).hexdigest()[:8], 16) + 10_000_000 for i in range(N)]
    if S["seeds"] != exp:
        errs.append("V3 seeds do not derive from recorded randomness")
    if online:
        try:
            with urllib.request.urlopen(f"https://api.drand.sh/public/{R}", timeout=20) as r:
                if json.loads(r.read())["randomness"] != S["randomness"]:
                    errs.append("V3 recorded randomness != drand")
        except Exception as e:
            print("  (V3 online drand check skipped:", e, ")")
    code_h = H(os.path.join(root, "code", "lib1.py"))
    files = []
    for s in S["seeds"]:
        p = os.path.join(root, "confirm", f"world_{s}.json")
        if not os.path.exists(p):
            errs.append(f"V4 missing world {s}"); continue
        w = json.load(open(p))
        if w.get("seed") != s or w.get("code_sha256") != code_h:
            errs.append(f"V4 world {s}: seed or code hash wrong")
        files.append(p)
    extra = {f for f in os.listdir(os.path.join(root, "confirm")) if f.startswith("world_")} - {os.path.basename(f) for f in files}
    if extra:
        errs.append(f"V4 unexpected raw files {sorted(extra)}")
    with tempfile.TemporaryDirectory() as td:
        out = os.path.join(td, "A.json")
        subprocess.run([sys.executable, "-I", "-B", os.path.join(root, "code", "analyze.py"), out] + files,
                       check=True, capture_output=True)
        if json.load(open(out)) != json.load(open(os.path.join(root, "confirm", "ANALYSIS.json"))):
            errs.append("V5 ANALYSIS.json not reproduced from raw")
        if rerun:
            order = sorted(S["seeds"], key=lambda s: hashlib.sha256(f"{S['randomness']}rerun{s}".encode()).hexdigest())
            for s in order[:rerun]:
                r = subprocess.run([sys.executable, "-I", "-B", os.path.join(root, "code", "lib1.py"), str(s)],
                                   check=True, capture_output=True).stdout
                ok = r == open(os.path.join(root, "confirm", f"world_{s}.json"), "rb").read()
                print(f"  V6 re-executed world {s}: {'identical' if ok else 'DIFFERENT'}")
                if not ok:
                    errs.append(f"V6 world {s} not reproduced")
    return errs


def tamper(root):
    cases = {}
    def case(name, fn):
        td = tempfile.mkdtemp(); dst = os.path.join(td, "r")
        shutil.copytree(root, dst, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        fn(dst); cases[name] = verify(dst, 0, online=False); shutil.rmtree(td)
    S = json.load(open(os.path.join(root, "confirm", "SEEDS.json")))
    w0 = os.path.join("confirm", f"world_{S['seeds'][0]}.json")
    def flip_raw(d):  # invent a solved row
        p = os.path.join(d, w0); w = json.load(open(p))
        row = w["generations"][-1]["arms"]["LIB_INHERIT"]["tests"]["test_motif"]
        i = next(j for j, r in enumerate(row) if r[0] == 0); row[i][0] = 1
        open(p, "w").write(json.dumps(w, separators=(",", ":")))
    def edit_analysis(d):
        p = os.path.join(d, "confirm", "ANALYSIS.json"); a = json.load(open(p)); a["verdict"] = "LIBRARY_COMPOUNDING_SUPPORTED"
        json.dump(a, open(p, "w"), indent=1)
    def edit_code(d):
        p = os.path.join(d, "code", "analyze.py"); open(p, "a").write("\n# DELTA = 0.0\n")
    def swap_seed(d):
        p = os.path.join(d, "confirm", "SEEDS.json"); s = json.load(open(p)); s["seeds"][0] += 1; json.dump(s, open(p, "w"))
    def drop_world(d):
        os.remove(os.path.join(d, w0))
    def edit_prereg(d):
        p = os.path.join(d, "PREREGISTRATION.md"); t = open(p).read().replace("δ = 0.05", "δ = 0.01", 1); open(p, "w").write(t)
    for n, f in (("invented raw row", flip_raw), ("edited verdict", edit_analysis), ("edited analysis code", edit_code),
                 ("swapped seed", swap_seed), ("dropped world", drop_world), ("edited prereg", edit_prereg)):
        case(n, f)
    ok = True
    for n, e in cases.items():
        print(f"  tamper {n:22s} -> {'FAIL (good): ' + e[0] if e else 'PASS (BAD: undetected)'}"); ok &= bool(e)
    return ok


if __name__ == "__main__":
    k = int(sys.argv[sys.argv.index("--rerun") + 1]) if "--rerun" in sys.argv else 0
    e = verify(HERE, k)
    for x in e:
        print("  ERR", x)
    print("VERIFY:", "PASS" if not e else "FAIL")
    t = tamper(HERE) if "--tamper" in sys.argv else True
    if "--tamper" in sys.argv:
        print("TAMPER:", "ALL DETECTED" if t else "UNDETECTED")
    sys.exit(0 if (not e and t) else 1)
