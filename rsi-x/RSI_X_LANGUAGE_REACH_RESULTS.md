# RSI-X: reach of the widened language on the development pool

**Development tasks only.** Code: `engine/reach_dev_w.py`. Raw data: `engine/reach_dev/dev_reach_30000.jsonl`. Re-run completed 13:4x UTC, 18 Dec 2026; the first run's output was lost, see the state audit. Budget 30,000 ops per instance; 3 instances per task; reachable means solved on at least 2 of 3. Same fail-closed gates as the engine.

| Family | Tasks | Old language (ITI-1, all generators) | New generator `dsl` alone | Either |
|---|---|---|---|---|
| alg | 10 | 2 | 1 | 3 |
| dyn | 10 | 5 | 0 | 5 |
| inf | 11 | 1 | 0 | 1 |
| nb | 12 | 1 | 0 | 1 |
| seq | 10 | 4 | 2 | 4 |
| **Total** | **53** | **13** | **3** | **14** |

- **Newly reachable: 1 task** (`alg_sum_all`, a sum of all elements).
- **Responsible change:** `engine/strategy_w.py` (dsl-core-1, sha256 bbe0cf43…). HUMAN_AUTHORED primitives; not AI-authored, not recombination by the improver.
- **Reached by neither: 39 tasks** (full list in the raw file). They include windowed, drawdown, run-length, regime and latch targets.
- **Why so little:** the dsl generator ran out of budget on 149 of its 159 instance attempts. At 30,000 ops its breadth-first search does not get deep enough. Most targets need more than one transform plus a reducer, or a state machine, which the core does not express.
- **Held-out counterpart (0aa395, `heldout/RSX_REACH_COUNTS.md`, 9f53c46):** 0 of 30 RSX tasks reachable in either language at 30k and 120k.

## What this means
- Expanded solver reach is **not** evidence that the improver improved itself. In any case the reach barely expanded.
- The representation bottleneck is real and was not solved by this widening. Under guardrail 3 (widen once) the language is not widened again for RSX. A new sealed set (RSX-2) is built from targets that are reachable with headroom (reachable at 120k, not at 30k), so that improvement can be measured at all.
- Next limitation for the improver to face: making search reach deeper programs within budget (ordering, pruning, phase budget shares). Those are exactly the levers its strategy edits act on. Whether it learns to use them better is what the generational campaign measures.
