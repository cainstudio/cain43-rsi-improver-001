# ARX meta-improver: proxy and overhead audit (dev worlds 2201, 2202; development evidence, not confirmatory)

Directive §8 asked: where does META's ~20× compute come from (the algorithm, redundant evaluations, or the experimental
architecture), does META_LITE keep the useful part, and does ARX share PS1's proxy problem?
Reproduce: `python3 -I -B code/profile_meta.py ../../code code 2201 > profile_2201.json` (and 2202).
The profiler wraps `batch_score` and attributes every op to a strategy and a phase. It counts an evaluation as
duplicate when the same (task batch, library, budget, f) was already evaluated in the same world.

## Findings
1. **META's selection carries no information: the best meta-probe score was tied in 8 of 8 generations.** The
   meta-probe has 12 tasks, and strategies solved 0–5 of them. All five strategies usually solve the same tasks, so
   `max()` returns the first entry, S0_LIB1, every time. META is therefore LIB-1 plus ~17× extra compute. This is the
   proxy problem in its most basic form: the inner judge cannot resolve differences, so it cannot predict the
   confirmatory estimand (unfamiliar solves at matched compute). It parallels PS1's 0/11 judge-to-gate agreement, but
   the cause here is resolution, not reward hacking.
2. **Where the compute goes** (META total 4.93M ops over 2 worlds × 4 generations):
   - Leave-one-out retirement strategies S2 and S4: 65%. Each retirement step re-scores dev2 + probe once per active capability.
   - Cost-gate strategy S1: 14%.
   - LIB-1-gate strategies S0 and S3: 12%.
   - Meta-probe scoring: 10%.
   The algorithm (exhaustive evaluation of every strategy, each with per-candidate and per-capability re-scoring) is
   the main cost; it is not an artefact of the experimental harness.
3. **Redundancy: 32–51% of META's ops are exact duplicate evaluations** (cumulative share per generation, falling as
   generations add distinct libraries). For example, S1 and S2 run identical gate phases, and S0 and S3 differ only in f.
   Caching would cut cost by up to about half, but not by the ~20× needed to compete at matched compute.
4. **META_LITE does not keep the useful part, because there is no useful part to keep:** its trigger fired in 75–100%
   of generations (dev pilot 2), and the strategy it then chooses is the same tie-break default.

## Consequences for the next design (ARX-2, not yet frozen)
- Use a meta-evaluation signal with resolving power and aligned with the estimand: per-task ops-to-solve (capped at the
  budget) on unfamiliar-like probes, plus the strategy's own improvement cost converted to matched-compute
  opportunity cost. Do not use coarse solve counts on 12 tasks.
- Ties must default to the cheapest strategy, not to the first in a list.
- Cache evaluations, and use successive halving instead of exhaustive evaluation of every strategy.
- Let the improver generate strategy parameters (mutation from the parent strategy) rather than choose from a fixed
  menu, and record provenance as MACHINE_GENERATED_PARAMETERS (not mechanism invention).
