# RSX sealed held-out set: reachability counts (0aa395, 18 Dec 2026)

This file gives counts only. The task definitions stay sealed; the hash commitment is in CAIN-42-PROJECT-GENESIS-INFINITY `e1efcf0`, `rsi-program/heldout_commitment_0aa395/COMMITMENT.md`, which permits publishing per-category reachable counts. Every number below was measured black-box with frozen tools, from copies whose hashes were checked:
- `reach.py` `9826056f…`: the original language;
- `reach_w.py` `86c7204c…` with `strategy_w.py` `bbe0cf43…`: the widened language dsl-core-1.

The widened language was frozen (`7939712`, 13:26:27Z) before any of these counts were shared.

A task counts as reachable if a correct program is found in at least 2 of 3 instances. A task is exhausted when the whole language was searched and no correct program exists in it.

| Language | Budget (ops) | Category B (22 tasks, unseen families) reachable | B exhausted | Category C (8 adversarial tasks) reachable | C exhausted |
|---|---|---|---|---|---|
| original (ITI-1) | 30,000 | 0 | 0 | 0 | 0 |
| original (ITI-1) | 120,000 | 0 | 9 | 0 | 2 |
| widened dsl-core-1 | 30,000 | 0 | 0 | 0 | 0 |
| widened dsl-core-1 | 120,000 | 0 | 0 | 0 | 0 |

## Consequences, under rules fixed before these counts

1. **RSX has no headroom in either language.** An improver evaluated on it scores zero whatever it does. P1 (and P2–P4 as defined on RSX) cannot be tested on RSX. This is a finding about the language's reach, not a result about any improver.
2. **No second widening aimed at RSX.** This is guardrail 3, agreed before the counts: the language was widened once. A new sealed held-out set must be built for the widened language, under a rule committed before its probe, by 0aa395. RSX stays sealed and committed. It is still to be reported as a transfer check (L6 context), with these counts as its baseline.
3. **The 8 category C tasks** were built as near-twins of development tasks. That they are unreachable as well says the development tasks' own targets are hard for the frozen enumerator at these budgets, consistent with the development-reach measurements.

Measured on 18 Dec 2026, 13:20–13:38Z, at nice 19 with MemoryMax 300M, beside ITI-1.
