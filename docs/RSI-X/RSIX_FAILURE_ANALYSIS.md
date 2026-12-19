# Why inherited shortcuts hurt (failure analysis)

**Question:** LIB-1's shortcuts are genuinely useful (they beat a random library), so why does the system get worse
on unfamiliar tasks?

| Suspected mechanism | Test | Finding | Source |
|---|---|---|---|
| Search overhead: every entry widens every BFS level | Controlled, 8 dev worlds: same tasks, library swapped | Unfamiliar solve: no library 0.312; inherited 0.278; **random library of equal size 0.287**; first 1 / 2 / 4 entries 0.303 / 0.294 / 0.300. **Supported**: the harm tracks library **size** more than content | ARX dev [diag/](https://github.com/cainstudio/cain43-rsi-improver-001/tree/4ef038d/evidence/adaptive-recursive-evolution/dev/diag) |
| Budget exhaustion on unfamiliar tasks | Every unfamiliar task LIB loses vs BASE | 190/190 structural and 105/105 unseen losses are budget exhaustion. In dev worlds every lost task has a depth-3 plain solution that the widened search no longer reaches. **Supported** | [review](https://github.com/cainstudio/cain43-rsi-improver-001/tree/47bf21c/evidence/adaptive-recursive-evolution) · [diag](https://github.com/cainstudio/cain43-rsi-improver-001/tree/4ef038d/evidence/adaptive-recursive-evolution/dev/diag) |
| Permissive promotion gate | Gate log | 9 of 210 candidates rejected; 118 of 201 promotions (59%) had zero dev gain. **Supported** | [review](https://github.com/cainstudio/cain43-rsi-improver-001/tree/47bf21c/evidence/adaptive-recursive-evolution) |
| Task-distribution mismatch in the gate | Gate data | dev2 contains only training-motif tasks, so nothing unfamiliar ever enters a promotion decision. **Supported** | [review](https://github.com/cainstudio/cain43-rsi-improver-001/tree/47bf21c/evidence/adaptive-recursive-evolution) |
| Redundant shortcuts | Behaviour of 63 entries on 30 random inputs | 0 equal to a primitive, 0 duplicates. **Not supported** | [diag](https://github.com/cainstudio/cain43-rsi-improver-001/tree/4ef038d/evidence/adaptive-recursive-evolution/dev/diag) |
| Discovery starvation across generations | Candidates and promotions per generation | Dev solve rate falls 0.650 → 0.389 → 0.319 → 0.206 over G0–G3 in the 32 confirmatory LIB-1 worlds (0.65 → 0.33 in 8 ARX dev worlds); promotions fall. **Supported (descriptive)** | [diag](https://github.com/cainstudio/cain43-rsi-improver-001/tree/4ef038d/evidence/adaptive-recursive-evolution/dev/diag) |
| Interference, loss of diversity, per-entry selection errors | — | Not measured | — |

**Conclusion:** the main cost is the branching overhead that every inherited entry adds to every search. The gate
never sees this cost, because it judges at a fixed budget on familiar tasks. The dev-diagnostics row is a dev-pilot
measurement (8 worlds), not a confirmatory result.
