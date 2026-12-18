#!/usr/bin/env python3
"""Confirmatory world seeds from a public drand round named in the preregistration.
Usage: derive_seeds.py ROUND N  -> prints JSON {round, randomness, signature, seeds, sources}
seed_i = int(sha256(randomness_hex + ":" + i)[:8], 16) + 10_000_000  (disjoint from pilot seeds 1001-1010)."""
import hashlib, json, sys, urllib.request
R, N = int(sys.argv[1]), int(sys.argv[2])
got = {}
for base in ("https://api.drand.sh", "https://drand.cloudflare.com"):
    try:
        with urllib.request.urlopen(f"{base}/public/{R}", timeout=20) as r:
            d = json.loads(r.read()); got[base] = d
    except Exception as e:
        got[base] = {"error": str(e)}
vals = {d["randomness"] for d in got.values() if "randomness" in d}
assert len(vals) == 1, f"drand sources disagree or unavailable: {got}"
rnd = vals.pop()
seeds = [int(hashlib.sha256(f"{rnd}:{i}".encode()).hexdigest()[:8], 16) + 10_000_000 for i in range(N)]
sig = next(d["signature"] for d in got.values() if "signature" in d)
print(json.dumps({"round": R, "randomness": rnd, "signature": sig, "seeds": seeds,
                  "sources": {k: ("ok" if "randomness" in v else v["error"]) for k, v in got.items()}}, indent=1))
