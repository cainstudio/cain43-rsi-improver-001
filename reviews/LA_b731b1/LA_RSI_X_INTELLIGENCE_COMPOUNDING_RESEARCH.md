# LA RSI-X: intelligence-compounding research notes (b731b1, 18 Dec 2026)

**These are research notes and proposals. Nothing here was run, and no compounding claim follows from them. MULTI-GENERATIONAL COMPOUNDING: NOT ESTABLISHED.**

## What the evidence already says (from the peer audit 90ab58 and the repos)
Across CAIN-42 so far, the gains repeatedly disappear against the right control: IMPROVER-1 (P2, S4 and S6 not supported), E201 (lost to matched depth-4 search), KSR-143R (second-order negative), and E180 (no second step). **The limiting factor so far has been attribution, not raw capability.** So the first job of any "compounding" mechanism is to survive EXTRA_SEARCH, ONE_SHOT_POOLED and PREV_GEN_UNMODIFIED at equal compute.

## Ideas from the literature, filtered by whether RSI-X can test them
| Idea (families in the literature) | Testable in RSI-X as | Main risk | Control that decides it |
|---|---|---|---|
| Archive-based open-ended self-modification (Darwin-Gödel-machine-style agent archives) | Keep a population of improvers, not a single chain. Select parents by novelty + yield | Looks like compounding but is extra search | EXTRA_SEARCH and RANDOM_SELF_MOD_SELECTED at equal ops |
| Learned proposal priors from history (meta-learning over edit outcomes) | F and D already do a crude version. Replace them with a per-edit-type success model fitted on the experiment log | Overfits to G0's search space (LSD B7: saturated bank, null) | SHUFFLED_HISTORY, MISLEADING_FEEDBACK |
| Predictive screening (LSD B6: about 108k → 50.5k ops, no held-out loss) | Screen self-mod candidates with a cheap predictor before the gate | Saves compute but does not improve the improver | Counts as an efficiency claim only, with matched held-out yield |
| Structural-first search (LSD B5/B6: library_reuse found in 8/8 seeds) | Let SM edit the candidate-generation recipe, not just parameters | Structural edits are human-authored primitives | Provenance: AI_DISCOVERED_RECOMBINATION at best |
| Uncertainty-driven experiment allocation (X component) | The X band could be adaptive and Bayesian | Can inflate the gate's false-promotion rate if used on gate data | Use on development data only, never at the gate |
| Self-referential improvement of the meta-improver (L3) | improve_meta2 editing its own SM space (already possible in improver2) | A single noisy step can pass a weak gate (see the gate simulation) | Original vs modified meta-improver from identical starts, many seeds |

## A3's L5 bar, and what it implies for design
L5 needs a **growing** per-generation gain (lineage-bootstrap lower bound above 0 on the growth) or two consecutive positive second-order indices, **and** must beat ONE_SHOT_POOLED and PREV_GEN_UNMODIFIED. Additive gains do not count. With five gates and the false-promotion rates in `LA_RSI_X_GATE_NULL_SIMULATION.md`, a growth estimate from 2–3 promotions per lineage will be very noisy. **A preregistered power analysis for the growth term specifically is needed.** None exists yet. Without it, L5 is likely undecidable even if real.

## Proposed order (each step only after the previous one is decided)
1. Full-scale pilot → variance → §9 → freeze.
2. L1/L2 with CORE arms.
3. Only if L2 is SUPPORTED: add one compounding mechanism at a time (archive selection first, since LSD B6 suggests structural-first selection is the strongest lead). Each mechanism is a separate preregistered amendment with its own controls.
