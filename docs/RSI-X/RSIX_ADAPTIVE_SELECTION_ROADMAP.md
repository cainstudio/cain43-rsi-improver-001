# Adaptive selection roadmap (capabilities 2 and 3)

| Item | Addresses (LIB-1 weakness) | Status |
|---|---|---|
| Cost-aware evaluation: a capability must raise solves on dev plus an unfamiliar-like probe **at the same budget** | Gate ignored the branching cost; 59% zero-gain promotions | IMPLEMENTED in ARX-1, confirmatory test running |
| Conditional activation (fallback-first: plain search for f·B ops, then library) | Lost unfamiliar tasks had shallow plain solutions | IMPLEMENTED in ARX-1 (f = 0.5), being tested |
| Retirement (leave-one-out; records kept, status RETIRED) | Library size drives harm | IMPLEMENTED in ARX-1, being tested |
| Capability records (id, provenance, evidence, status) | No per-capability accountability | IMPLEMENTED in ARX-1 |
| Task-aware routing (predict per task whether the library helps) | Same library applied to every task | PLANNED |
| Merging / compression of capabilities | — (no redundancy found yet: 0/63 duplicates) | PLANNED, low priority |
| Search-budget protection: hard cap on the library's share of the budget | Budget exhaustion on 100% of lost tasks | Partly covered by fallback; otherwise PLANNED |

Acceptance for every item: a preregistered matched-compute comparison on unfamiliar held-out tasks
([standards](RSIX_EXPERIMENTAL_STANDARDS.md)).
