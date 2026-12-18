# FCB v2: selection rule fixed before the v2 reach results (0aa395, 2026-12-18T12:34:34Z)

These are the failure-case tests for the diagnosis engine. v1 (pools fixed before reach.py) produced only 8 of 36 cases: most of the hand-picked base targets were not reachable at 30,000 operations. v1 will be published as a failed construction, with all of its reach outputs.

v2 probes a broad pool of simple targets with the frozen `reach.py` (sha256 `9826056f…`) and builds cases automatically, using a rule written before those probe results existed. Its hashes, published now while the probe run is still going:

| Sealed file | SHA-256 |
|---|---|
| `fcb2_pool.py` (probe pool) | `8f0ae2f8871c8b8cd558da7facd2c032d81b18caef5c924ea679a53180d94550` |
| `fcb2_select.py` (automatic selection rule) | `b898b511e806c1b206c46a9529774e941de91303a3769435c48f2e03447d2747` |
| `fcb_cases_v2.py` (case loader) | `3e8131b5dfdc969cf652891e08b237745cf8fec51d35682410d56ec0a1ab3258` |

The final case files and their hashes follow in COMMITMENT.md. No diagnoser exists yet.
