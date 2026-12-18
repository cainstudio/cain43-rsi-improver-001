# LA RSI-X: generational inheritance report (b731b1, 18 Dec 2026)

**No generation of RSI-X has run, so there is no inheritance data.** No G1–G5 promotion, rejection or rollback exists outside `engine/demo/`, which is a labelled demo at toy budgets. Every statement below is either a description of the current machinery [FROM REPO] or a proposal [PROPOSAL].

## What every generation already records [FROM REPO: engine/campaign.py export_run; verifier G1]
Parent and child ids (sha256 of canonical JSON), the decision (ACCEPTED / REJECTED / NO_CHANGE / ROLLED_BACK), the exact diff, the provenance class, ops, and snapshots of every candidate, rejected ones included. The gate numbers go in `gates/G<k>.json`. The verifier replays parent + diff = child and recomputes each gate. Since v2.3 on the LA branch, it recomputes them against the frozen δ_B.

The mission's list (parent, child, source changes, accepted and rejected candidates, provenance, costs, capability, transfer, regression, verifier results) is covered, **except**:
- **Transfer per generation:** RSX-2 FINAL is evaluated once per arm at the end, not per generation. That is by design (sealed-set exposure), and should stay.
- **Regression:** only through retention (condition 4) on earlier gate batches.
- **Inherited knowledge:** the failure memory F, diagnoser rules D and macros M are inherited inside the genome. No measure yet tests whether inheriting them helps the next generation.

## Inheritance questions, and how to test them [PROPOSAL]
| Question | Test (development data only) | Arm already in prereg §5? |
|---|---|---|
| Does inherited F/D/M raise next-generation yield, not just stored content? | G_k with inherited memory vs G_k with memory cleared, same budget | MEMORY_CLEARED (yes) |
| Is the order of history causal? | Shuffled history vs true history | SHUFFLED_HISTORY (yes) |
| Negative transfer | Per-generation yield on the earliest batch family vs G0 | Retention covers gate batches only. Add a per-generation development-family regression panel |
| Obsolescence | Ablate each inherited rule at G_k (leave one out) and measure ΔY; flag rules with ΔY ≤ 0 for two generations | ABLATION exists for mechanisms, not for inherited rules. Add it |
| Helps now, harms later | Promoted at k, then delta in G_{k+1}'s improvement yield with vs without the mechanism | Not in the prereg. Candidate for a secondary endpoint |

**Lesson carried over from LSD B2:** `memory_boost` transferred harmfully to new tasks. Any inherited-memory mechanism needs the MEMORY_CLEARED comparison on held-out families before it counts as an improvement.
