# RSI-IMPROVER-SELF-001: control matrix

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · SECOND-ORDER RSI: NOT ESTABLISHED · MULTI-GENERATIONAL COMPOUNDING: NOT ESTABLISHED · INDEPENDENT SCIENTIFIC REPLICATION OF RSI: NOT OBTAINED**

Study 001 of the series is **ITI-1**, whose preregistration (`iti1/PLAN.md`, Genesis ∞ repository) fixes the arms. This table maps the ten arms the mandate requires to ITI-1's arms. Where ITI-1 has no fair equivalent, the gap is stated here **before any held-out result exists**, and a replacement is proposed for study 002. Nothing here changes ITI-1's frozen hypotheses.

All ITI-1 arms share the same development pool, the same sealed held-out set (25 tasks, 6 families), the same 4 evaluation seeds, the same B_EVAL = 30,000 ops per cell (except G_EXTRA_SEARCH, by design), and the same scorers. Each lineage builds every arm, so cells pair on (lineage, seed, task).

| # | Mandate arm | ITI-1 arm | Match | Notes |
|---|---|---|---|---|
| 1 | FROZEN_IMPROVER | `A_FROZEN` | exact | S0 unchanged. Determinism check: `E_FULL_G0` must equal it cell for cell. |
| 2 | SELF_MODIFYING_IMPROVER | `E_FULL_G1` … `E_FULL_G4` | exact | Edits both S (strategy) and M (its own proposal, acceptance and operator-invention rules). |
| 3 | RANDOM_MODIFICATION | `C_RANDOM_MOD` | partial | As many random atomic edits as E accepted, no selection. **If E accepts nothing, this arm equals A_FROZEN** and is uninformative (likely, from the pilot). |
| 4 | RANDOM_EDIT (matched edit opportunities) | `ABL_SHUFFLED_MOD` | partial | E's accepted edit *types* with contents redrawn. Matched to accepted edits, not to proposal opportunities. Same caveat as 3. |
| 5 | EXTRA_SEARCH | `G_EXTRA_SEARCH` | exact | S0 given E's whole meta-op spend as extra held-out search budget, spread over the 100 cells. |
| 6 | BEST_STATIC (selected on training data only) | none | **gap** | ITI-1 has no arm that picks the best fixed strategy from a static catalogue on development data. Closest: `B_PRIOR_ONLY` (S0 plus a learned prior at equal ops). Proposed for 002: enumerate all single-edit strategies, choose the best on the development acceptance split at E's op budget. |
| 7 | SHUFFLED_HISTORY | none (`ABL_NO_HISTORY_G4` is a removal, not a shuffle) | **gap** | ITI-1 resets the history-weighted proposer to uniform; it does not feed shuffled history. Proposed for 002: permute the (edit type → measured gain) table before each meta round. |
| 8 | ABLATED_SELF_DIAGNOSIS | `ABL_NO_HISTORY_G4` (closest) | partial | ITI-1 has no separate diagnosis module. Its only evidence-driven element is the history-weighted proposer, which this arm disables. |
| 9 | ABLATED_SELF_MODIFICATION | `D_SELF_S_G1`, `D_SELF_S_G4` | exact | S is edited, M stays at M0: the improver never changes itself. `E_FULL_G4 − D_SELF_S_G4` is the secondary contrast for self-modification. |
| 10 | HUMAN_DESIGNED_CONTROL | `F_HAND` | exact | Written by Claude from the exploratory scan, frozen in `run_iti1.py`; disclosed as human-designed (AI-written) infrastructure. |
| — | ONE_SHOT per generation (mandate §8) | `SWAP_M0` v `SWAP_M_E_G1` v `SWAP_M_E_final` | partial | The swap test runs `improve(S0, M)` once with each M at the same cap and instances: it tests whether a later M is a better improver from the same start (H3, second order). A one-shot arm given G4's total budget in a single round is **not** in ITI-1. Proposed for 002. |
| — | Equivalent-edit control (mandate §8) | none | **gap** | The original improver handed the self-modified improver's edits (KSR-154 arm C) is not in ITI-1. Proposed for 002. |

## Primary contrasts (frozen in ITI-1 §6)

| ID | Contrast | Level | Pass mark |
|---|---|---|---|
| H1 | `E_FULL_G4 − A_FROZEN` | first-order improver improvement | mean ≥ 0.04, Holm p ≤ 0.05 |
| H2 | `E_FULL_G4 −` each of `G_EXTRA_SEARCH`, `C_RANDOM_MOD`, `ABL_SHUFFLED_MOD`, `B_PRIOR_ONLY` | not explained by controls | all four means > 0, Holm p (max of four) ≤ 0.05 |
| H3 | `SWAP_M_E_final − SWAP_M0` | second order: the self-modified M improves S0 better than M0 | mean ≥ 0.04, Holm p ≤ 0.05 |
| H4 | each of `E_FULL_G1−G0`, `G2−G1`, `G3−G2`, `G4−G3` | compounding | all four means > 0 and p ≤ 0.05 |

Mandate status labels these map to: H1 + H2 + H3 → "FIRST-ORDER IMPROVER IMPROVEMENT SUPPORTED" plus "SECOND-ORDER RSI PARTIALLY SUPPORTED"; adding H4 → "MULTI-GENERATIONAL COMPOUNDING SUPPORTED" is still **withheld** unless the missing one-shot and equivalent-edit controls (above) are also beaten, and unless the effect transfers to unfamiliar families (the sealed set's families were not used in development, but they are one held-out pool, so a family-level breakdown is secondary). "INDEPENDENT SCIENTIFIC REPLICATION OBTAINED" requires an unaffiliated researcher; no session on this server qualifies.
