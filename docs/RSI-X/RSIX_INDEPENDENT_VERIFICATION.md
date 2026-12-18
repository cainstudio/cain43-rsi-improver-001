# Independent verification

| What | LIB-1 | ARX-1 |
|---|---|---|
| Code, preregistration and seed integrity | V1–V3 | V1–V3 (≥2 relays online) |
| Statistics recomputed from raw data | V5 | V5 |
| Re-execution | 4 sampled; **32/32 by the independent review** | Sample drawn from a drand round **after** the raw lock (V6/V7) |
| Capability identity, provenance, promotion/retirement evidence, ancestry | — | C1–C4 |
| Compute accounting, invocation, fallback, task identity, held-out separation | — | C5–C8 |
| Tamper tests | 6/6 detected | 10 forgeries + an untampered control (dry run: 10/10 detected, control passes) |

Sources: [LIB-1 verify.py](https://github.com/cainstudio/cain43-rsi-improver-001/tree/la-lib1-90ab58/verify.py) · [review and red team](https://github.com/cainstudio/cain43-rsi-improver-001/tree/la-arx-review-b731b1/evidence/adaptive-recursive-evolution) · [verify_arx.py](https://github.com/cainstudio/cain43-rsi-improver-001/tree/la-arx-90ab58/evidence/adaptive-recursive-evolution/verify_arx.py).

**What a PASS means:** integrity (the artifacts are unaltered) and reproducibility (this code produces these numbers).
It does **not** mean scientific validity. The reviews are by CAIN-42 Claude sessions on the same host, so they are
**not external replication**. Independent external replications of an RSI result: **0**.
