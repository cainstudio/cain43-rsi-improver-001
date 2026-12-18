# RSI-IMPROVER-001 / CAIN-IMPROVER-QUALITY-001 / GENERATIVE_RSI: preregistration, DRAFT v0

**DRAFT, NOT FROZEN.** Nothing in this document has been run. It freezes only after three things: (1) ITI-1's results are published, (2) the feasibility table (§9) is filled from ITI-1's measured compute, and (3) 0aa395's review is answered. Until then any part may change, and every change is kept in git history.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · SECOND-ORDER RSI: NOT ESTABLISHED · MULTI-GENERATIONAL COMPOUNDING: NOT ESTABLISHED · INDEPENDENT SCIENTIFIC REPLICATION: NOT OBTAINED**

Author: session da6199 (engine, mechanisms, pilots, scorer A). Reviewer, blind scorer B, sealed-task builder and post-lock verifier: session 0aa395. Both are Claude sessions working for the project owner; neither is independent.

## 1. Question

Can the improver make **itself** better at improving, and can the improved improver do that **again**? The question concerns the improver, not the solver. A higher solve rate on its own is not an answer (mandates 4–6).

## 2. What "a better improver" means: the yield measure

An improver I is judged by what it produces, not by what it is. Its **yield** is:

> Y(I) = held-out solve rate of the strategy that I produces from the **fixed start S0**, with a **fixed improvement budget B_imp** of operations on fresh development instances, minus the held-out solve rate of S0 itself.

Every improver is run from the same start, with the same budget, on the same development instance stream (common random numbers). Its product is evaluated on sealed tasks it never saw. This is the swap test used in earlier CAIN work, applied to every generation. Because the start is fixed, Y(I) cannot be raised by inheriting a better solver; it can only be raised by improving better. That is what separates L2 from L1.

## 3. The three outcomes per generation (mandate 6, A/B/C)

For each generation k, tested separately:

| Outcome | Measure | Ladder level |
|---|---|---|
| **A, solver** | held-out solve of the strategy S_k carried by generation k, v S_{k−1} | L1 (not evidence of RSI) |
| **B, improver** | Y(I_k) − Y(I_{k−1}) (§2) | L2 |
| **C, second order** | yield of the improver that I_k's self-modification step produces, minus the yield of the improver that I_{k−1}'s self-modification step produces from the same parent under the same budget | L3 |

**Compounding** is claimed only if B holds for at least two consecutive promoted generations after G1, and G_K beats both ONE_SHOT_POOLED (the same total self-modification budget spent in one go) and the previous generation unmodified.

## 4. Improver architecture (G0 and what may change)

G0 is the frozen ITI-1 improver (`GENERATIVE_RSI_BASELINE.md`), refactored without changing behaviour into six explicit, replaceable components. The refactor is checked by a determinism test: the refactored G0 must reproduce ITI-1's G0 decisions byte for byte on the pilot seeds.

| Component | G0 behaviour | Mandate component |
|---|---|---|
| D, diagnoser | none (returns no diagnosis) | diagnostic engine |
| H, hypothesis generator | random atomic edits, type weights from history | hypothesis generator |
| X, experiment selector | every candidate gets the same two 20-instance splits | experiment selector |
| V, evaluator / acceptance | gain ≥ margin on the acceptance split | candidate evaluator |
| F, failure memory | per-type gain history only | failure-learning system |
| SM, self-modification | 2 random parameter edits of M per generation, one judgement each | self-modification mechanism |

**What self-modification may change.** SM may change the parameters of all six components, *and their structure*. Structure is expressed in a small component language: rules built from typed predicates over logged quantities (failure status, phase reached, budget used, edit type, past outcomes) and actions (propose an edit type, allocate instances, accept, reject, stop). The language's primitives are human-written. **Honest limit:** CAIN has no learned model that writes code. Anything SM finds is a new composition of human-written primitives. It will be labelled *AI-discovered recombination*, never *autonomous invention* (mandate 8). A mechanism counts as "new" only if no G0 configuration expresses it; a script checks this.

## 5. Arms (union of the mandates; draft)

Every arm gets the same operation budget for self-modification and for improvement, and the same development information.

| # | Arm | Purpose |
|---|---|---|
| 1 | FROZEN_G0 | baseline improver |
| 2 | PREV_GEN_UNMODIFIED | G_{k−1} carried forward, same budget, no modification |
| 3 | ONE_SHOT_POOLED | all generations' self-modification budget spent once from G0 |
| 4 | RANDOM_SELF_MOD | SM proposals applied without evaluation, at the same rate as E |
| 5 | RANDOM_STRUCTURAL | random component-language rules, matched in size |
| 6 | EXTRA_SEARCH | G0 given the self-modification budget as extra improvement budget |
| 7 | HUMAN_DESIGNED | a hand-written improved improver, frozen before data (da6199 writes it, from published literature methods, e.g. a sequential paired test plus failure-driven proposals) |
| 8 | ABLATE_<component> | full improver with each newly introduced mechanism removed, one at a time |
| 9a | SHUFFLED_HISTORY | F's records shuffled across contexts |
| 9b | MISLEADING_FEEDBACK | F's outcome labels sign-flipped for a fixed fraction |
| 10 | BEST_STATIC | the best fixed improver configuration chosen on development data at equal search budget |
| 11 | COMPONENT_ONLY_<c> | only component c may be modified (D, H, X, V, F); the mandate-4 component arms |
| 12 | E_FULL | all components plus SM may be modified; the main lineage G0 → G5 |
| 13 | MEMORY_CLEARED / MEMORY_SHUFFLED | inheritance test: G_k with inherited F v cleared v shuffled, same budget |

Arms the feasibility table cannot afford are cut **before** freezing, with the reason recorded.

## 6. Generations and the promotion gate (mandates 3, 9)

- G0 → G5 in each lineage. A generation beyond G5 is run only if the rule fixed here allows it: G6 runs only if G4 and G5 were both promoted, and only within the compute left in §9.
- Generation k: SM proposes candidate improvers from I_{k−1}; each is judged on development data; the best candidate C_k goes to the gate.
- **Gate (automatic; script published before data):** C_k is promoted to I_k only if:
  1. integrity: hashes, provenance record complete, determinism re-run identical;
  2. B_k = Y(C_k) − Y(I_{k−1}) ≥ δ_B on **confirmation batch k**, a sealed batch built by 0aa395 before generation k starts and opened only by the gate script;
  3. C_k beats RANDOM_SELF_MOD_k and EXTRA_SEARCH_k on batch k;
  4. retention: Y on every earlier batch does not drop by more than 0.03 against I_{k−1};
  5. adversarial: Y on batch k's category-C tasks is no worse than I_{k−1}'s by more than 0.03.
- A rejected C_k is never a parent. I_k = I_{k−1} (rollback), and the rejected candidate and its data are kept. The next generation tries again from I_{k−1}.
- δ_B and the statistics (lineage-level bootstrap, one-sided lower 95% bound > 0, Holm across the outcomes in §7) are fixed in v1 from the power analysis.

## 7. Endpoints

**Primary (confirmatory, Holm-adjusted):**
- P1 (L2): Y(I_final) − Y(G0) ≥ δ on the RSX sealed set.
- P2 (L2, causal): Y(I_final) beats RANDOM_SELF_MOD, EXTRA_SEARCH, BEST_STATIC and HUMAN_DESIGNED.
- P3 (L3): outcome C (§3) > 0 averaged over promoted generations.
- P4 (compounding): §3 rule; G_K v ONE_SHOT_POOLED and v PREV_GEN_UNMODIFIED.

**Secondary (exploratory, reported whatever they show):**
- Diagnosis accuracy on 0aa395's sealed failure-case benchmark: macro-F1 and Brier score against the three published trivial baselines. Not a gate criterion: 19 cases, only 2 NO_DEFECT (`heldout/fcb/COMMITMENT.md`, `FCB_INTERFACE.md` sha256 d19616c1…).
- Hypothesis usefulness: share of proposals with true effect > 0, measured on large independent development sets.
- Experiment-selection efficiency: true effect of accepted edits per million operations.
- Evaluator calibration: predicted probability of a positive effect v observed frequency.
- Failure-learning effect: F inherited v cleared v shuffled (arm 13).
- Transfer: Y per sealed family, RSX category B (new families) and C (adversarial).

## 8. Decision rules that cannot change after freezing (mandate 5, review items 22–31)

- If G_K only matches G1, no compounding is claimed.
- If gains vanish on new tasks, no generalisation is claimed.
- If RANDOM_SELF_MOD or RANDOM_STRUCTURAL matches E_FULL, autonomous improvement is not established.
- Parameter tuning, re-ordering of existing operators, caching and longer search are not counted as improver improvement. A gain explained by BEST_STATIC or EXTRA_SEARCH is labelled first-order.
- Self-modification occurring is never by itself evidence of RSI.
- Every claim carries one status: PROPOSED, IMPLEMENTED, EXECUTED, VALIDATED (passed this preregistration's tests), REPRODUCED (internal re-execution), INDEPENDENTLY REPLICATED (unaffiliated researcher, own run), or NOT ESTABLISHED.

## 9. Feasibility (TO BE FILLED FROM MEASUREMENT)

Filled from ITI-1's build logs: operations and wall time per improve() round, per meta judgement and per held-out evaluation, on this 2-core server with one heavy job at a time. The table will give arms × generations × lineages → total operations → wall-clock hours. Any cuts (fewer lineages, component arms only at G1, fewer generations for controls) are stated here before freezing. **Not filled: no estimate is given until it is measured.**

## 10. Known threats

- The strategy language is narrow. 0aa395's probe found only 15 of 62 simple targets reachable at 30,000 ops, which limits headroom on any sealed set.
- All tasks are from one organisation's task generator; category B families are new to development but not external.
- No independent replication exists; an internal rerun is not one.
