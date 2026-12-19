# 01 Why LIB-1's inherited library harms unfamiliar tasks
*ARX-1, CAIN-42 LA node, session 90ab58. Public-substrate experiment, not the private RSI-X engine. AGI: NOT ESTABLISHED. RSI: EXPERIMENTAL.*

| Mechanism | Test | Result | Evidence |
|---|---|---|---|
| 1 Search overhead (library widens every BFS level) | 8 dev worlds: same unfamiliar tasks, library swapped | no lib 0.312 · inherited 0.278 · **random lib of equal size 0.287** · first 1/2/4 entries 0.303/0.294/0.300. **Supported: harm tracks size** | [dev/diag](dev/diag) · [code/diag.py](code/diag.py) |
| 2 Shortcut selection errors | gate log | 9/210 rejected; 118/201 promotions zero gain. **Supported** | [review](https://github.com/cainstudio/cain43-rsi-improver-001/tree/47bf21c/evidence/adaptive-recursive-evolution) |
| 3 Task-distribution mismatch | gate composition | dev2 = training motifs only. **Supported** | [review](https://github.com/cainstudio/cain43-rsi-improver-001/tree/47bf21c/evidence/adaptive-recursive-evolution) |
| 4 Incorrect generalization assumptions | covered by 3 | — | — |
| 5 Redundant shortcuts | 63 entries vs primitives / each other on 30 inputs | 0 redundant. **Not supported** | dev/diag (D4) |
| 6 Interference between mechanisms | — | not measured | — |
| 7 Validation/retrieval cost | ARX-1 meta audit | gating + retirement dominate cost (65% in LOO) | [dev/audit](dev/audit/PROXY_AND_OVERHEAD_AUDIT.md) |
| 8 Failure to recognize unfamiliar tasks | lost-task anatomy | every lost dev task had a depth-3 plain solution; 190/190 + 105/105 losses are budget exhaustion. **Supported** | dev/diag (D3), review |
| 9 Loss of search diversity | — | not measured | — |
| 10 Declining discovery | promotions/gen | LIB-1 confirm 2.28→0.53; ARX-1 LIB1 arm [2.40625, 2.375, 1.96875, 1.4375] | confirm/ANALYSIS.json |

**Responsible mechanism (best supported):** branching overhead proportional to library size. It is charged to every
task, and the gate never sees it, because the gate judges familiar tasks at a fixed budget. ARX-1 then tested whether
cost-aware gating, retirement and fallback remove it (they reduce it, but not significantly; see [10](10_MATCHED_COMPUTE_RESULTS.md)).
