#!/usr/bin/env python3
"""Write confirm/RAW_LOCK.json: sha256 of every raw world file + ANALYSIS.json, and an audit_round = the drand round
that will be published 4 rounds (2 minutes) from now. Commit the lock immediately; the verifier's re-execution sample
is derived from that future round, so it cannot be known while the raw data can still be changed."""
import hashlib, json, os, sys, time
d = sys.argv[1]
files = sorted(f for f in os.listdir(d) if f.startswith("world_")) + ["ANALYSIS.json"]
cur = int((time.time() - 1595431050) // 30) + 1
lock = {"sha256": {f: hashlib.sha256(open(os.path.join(d, f), "rb").read()).hexdigest() for f in files},
        "audit_round": cur + 4, "locked_at_unix": int(time.time()),
        "note": "audit_round did not exist at lock time; commit this file once, immediately"}
json.dump(lock, open(os.path.join(d, "RAW_LOCK.json"), "w"), indent=1)
print("RAW_LOCK", len(files), "files, audit_round", cur + 4)
