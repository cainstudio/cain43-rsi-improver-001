# LA RSI-X: next-generation architecture (b731b1, 18 Dec 2026). PROPOSAL, not built

The loop the mission describes (experience → diagnosis → hypothesis → mechanism → experiment → verification → promotion → inheritance) maps onto improver2 as follows. **Built** = exists in public code at 0a6b375. **Private** = depends on `meta_v3`/`run_iti1` (not on LA). **Missing** = not built.

| Stage | In RSI-X today | Status |
|---|---|---|
| Experience | experiment log `hist`, generation register, snapshots | Built |
| Diagnosis | D: rules over (frac_solved, frac_budget, frac_exhausted, budget_use) → edit-type boosts | Built (human-authored features) |
| Hypothesis | none explicit: proposals are sampled edits | **Missing** |
| Mechanism invention | `macro_candidates` / `operator_invention`: compositions of existing edits | Private (meta_v3). Recombination only |
| Experiment | improve2 + X (extra paired instances near the margin) | Built |
| Independent verification | split gate on Miami's sealed batches; verifier v2.2, v2.3 on LA branch | Built. Scorer independence lost (551d6e4) |
| Promotion | §6 gate (four conditions after A4) | Built |
| Inheritance | genome carries M, D, X, F, SM | Built. Usefulness untested |
| Meta-improvement | improve_meta2 over the SM space (params or params+structure) | Built |

## Proposed additions, in order of expected information per compute
1. **Explicit hypothesis records.** Before each self-mod candidate is judged, the improver writes a machine-readable prediction (which feature should move, in which direction, by how much). Afterwards, score prediction accuracy. This makes "better hypothesis generation" a measurable quantity: prediction calibration per generation. Cheap. Never touches sealed data.
2. **Archive of improvers** (population, not chain) with parent selection by yield and novelty. Matched against EXTRA_SEARCH at equal ops.
3. **Per-mechanism causal ledger.** For each promoted change, record its leave-one-out ΔY at promotion time and again one generation later. This gives a direct measure of "helps now, harms later" (inheritance report).
4. **Predictive pre-screen** (LSD B6) for self-mod candidates, counted in compute. Report it as efficiency, separately from improvement.

## Constraints that do not change
No sealed data off Miami. Every primitive in D/X/F/SM is HUMAN_AUTHORED, so anything found is AI_DISCOVERED_RECOMBINATION at most. Every addition is a preregistered amendment approved by the owner, with its own control arm, before it touches a confirmatory run.
