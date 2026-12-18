#!/usr/bin/env python3
"""ARX confirmatory world seeds from a future public drand round named in the preregistration.
Usage: derive_seeds_arx.py ROUND N -> JSON {round, randomness, signature, seeds, sources}
Requires >= 2 relays to answer and all answering relays to agree (LIB-1 lesson: one relay failed with the
default urllib User-Agent, so an explicit User-Agent is sent and four relays are queried).
seed_i = int(sha256(randomness_hex + ":arx:" + i)[:8], 16) + 20_000_000 (disjoint from dev seeds 2001-2999)."""
import hashlib, json, sys, urllib.request

RELAYS = ("https://api.drand.sh", "https://drand.cloudflare.com", "https://api2.drand.sh", "https://api3.drand.sh")
CHAIN = "8990e7a9aaed2ffed73dbd7092123d6f289930540d7651336225dc172e51b2ce"


def fetch(R):
    got = {}
    for base in RELAYS:
        try:
            req = urllib.request.Request(f"{base}/{CHAIN}/public/{R}", headers={"User-Agent": "arx-seed-derivation/1"})
            with urllib.request.urlopen(req, timeout=20) as r:
                got[base] = json.loads(r.read())
        except Exception as e:
            got[base] = {"error": str(e)[:200]}
    return got


def seeds_from(rnd, N):
    return [int(hashlib.sha256(f"{rnd}:arx:{i}".encode()).hexdigest()[:8], 16) + 20_000_000 for i in range(N)]


if __name__ == "__main__":
    R, N = int(sys.argv[1]), int(sys.argv[2])
    got = fetch(R)
    ok = {k: v for k, v in got.items() if "randomness" in v}
    vals = {v["randomness"] for v in ok.values()}
    assert len(ok) >= 2 and len(vals) == 1, f"need >=2 agreeing relays: {got}"
    rnd = vals.pop()
    print(json.dumps({"round": R, "randomness": rnd, "signature": next(iter(ok.values()))["signature"],
                      "seeds": seeds_from(rnd, N),
                      "sources": {k: ("ok" if k in ok else v["error"]) for k, v in got.items()}}, indent=1))
