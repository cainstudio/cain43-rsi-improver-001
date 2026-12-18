# PS1-EXP1 calibration: development result. Decision: do not run the confirmatory campaign as designed.

Kind: **calibration / development** (lineage ids `calib*`, which by design are never confirmatory). Public substrate on the LA node, not the private RSI-X engine. n is tiny (2 lineages after the fix, plus 1 before it); nothing here is a confirmatory result.

## What happened
| Measure | Value (2 post-fix lineages × 3 arms × 3 gated generations = 18 gate decisions) |
|---|---|
| Gate decisions | **0 ACCEPTED**: 12 REJECTED, 6 NO_CHANGE ([summary](CALIBRATION_SUMMARY.json)) |
| Meta-improver (improver3) inner decisions | 11 of 48 candidates accepted by its own CRN judge |
| Of those 11, how many passed the outer gate (solve rate on held-in instances, δ_G 0.03) | **0**. Gate mean differences for these candidates: −0.167 to 0.0 |
| Final arms (RAND_G3, HYP_FROZEN_G3, HYP_LEARN_G1..G3) | identical to G0 in both lineages |
| Compute controls | EXTRA_SEARCH and ONE_SHOT_POOLED beat G0 on IN in both lineages (for example 0.354 vs 0.271 and 0.271 vs 0.146): plain extra compute helps here, self-modification did not |
| Runtime | 530–740 CPU-s per lineage (1,320–1,660 s wall, partly paused for host load) |

The pre-fix lineage (`calib-1_PRE_FIX.json`) ran before two runner bugs were fixed (see README). It is kept for the record and is not comparable.

## Diagnosis (mechanism, observed)
The meta-improver's inner judge scores an improver by how much **that improver gains on its own improvement rounds**. The hypothesis it picks most often, `H1_margin_blocks_gains` (set the acceptance margin to 0), raises that inner score by up to about 2× (for example 4.1 → 8.1), because the improver then accepts more edits. The outer gate measures what actually matters, the **solve rate of the solver** the edited improver produces. On that measure the change is neutral or harmful.

**In short, the meta-level objective is a proxy that the meta-improver can raise without improving the thing the gate measures.** This is the same shape as LIB-1's permissive promotion gate, one level up: an evaluation signal that rewards accepting changes rather than useful changes.

## Decision and what it implies
- **Confirmatory campaign not run.** With 0 promotions in 18 gated attempts, every final arm would equal G0, and the preregistered L2/L3 contrasts would be degenerate nulls. Spending confirmatory seeds on a design that calibration shows cannot answer its question would add no information. This is a pre-freeze design decision, not an excluded result: nothing was frozen and no confirmatory seed was drawn.
- **Next design change (proposal, not run):** score meta-candidates with the gate's own estimand (the downstream solve rate of the improver's output on separate instances), not the improver's inner gain. Raise gate power: with δ_G 0.03, 2 replicates and 48 instances, the per-replicate SD of about 0.05–0.10 makes real gains of about 0.03 nearly undetectable (see `rsi-x/gate_null_sim_LA_b731b1.json` for the gate's operating characteristics).

**Status:** L2 improver improvement NOT ESTABLISHED · L3 second-order NOT ESTABLISHED · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.
