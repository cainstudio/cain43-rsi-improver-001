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

## Diagnosis (corrected 18 Dec 2026, same day)
*An earlier version of this section, in commit `978e648`, said the inner judge rewards an improver for "accepting more edits". **That was wrong.** Reading `engine/improver3.py` shows the judge does measure the product solver, just on a different, much smaller sample.*

| | Inner judge (`improve_meta3`, same as `improve_meta2(crn=True)`) | Outer gate (`exp1.gate`) |
|---|---|---|
| Improvement round | 1 round from S0, cap **250k** ops (`META_ROUND_CAP`), **one fixed seed** shared by all candidates | 1 round from S0, cap **400k** ops (`ROUND_CAP`), a fresh seed for each of **2** replicates |
| Evaluation | **12** judge instances; score = solves + 0.25 × (1 − ops share) | **48** fresh IN instances; solve rate only |
| Selection | best of 4 or more candidates, strict `>` | one candidate vs its parent; accept iff mean difference ≥ 0.03 |

Observed: 11 candidates won on the judge, with gains of about +1 to +4 solved judge instances out of 12. None of them gained on the gate (mean differences −0.167 to 0.0).

Two explanations fit and **this calibration cannot separate them**:
- **(a) Selection on a small single-seed sample (winner's curse).** The best of several noisy 12-instance scores regresses to zero on fresh instances and seeds.
- **(b) Setting mismatch.** A change that helps under a 250k cap and the efficiency term need not help under a 400k cap scored on solves only.

Both say the same thing about design: **the meta-improver's acceptance test is not a reliable predictor of the gate's estimand.** This matches the LIB-1 lesson one level up: a weak acceptance test lets changes through that do not survive an independent evaluation.

## Decision and what it implies
- **Confirmatory campaign not run.** With 0 promotions in 18 gated attempts, every final arm would equal G0, and the preregistered L2/L3 contrasts would be degenerate nulls. Spending confirmatory seeds on a design that calibration shows cannot answer its question would add no information. This is a pre-freeze design decision, not an excluded result: nothing was frozen and no confirmatory seed was drawn.
- **Next design change (proposal, not run):** make the meta-judge estimate the gate's own estimand: the same round cap, solve rate only, several seeds, and more instances. Then test (a) against (b) directly by re-judging the 11 judge winners under gate settings with fresh seeds. Raise gate power: with δ_G 0.03, 2 replicates and 48 instances, the per-replicate SD of about 0.05–0.10 makes real gains of about 0.03 nearly undetectable (see `rsi-x/gate_null_sim_LA_b731b1.json` for the gate's operating characteristics).

**Status:** L2 improver improvement NOT ESTABLISHED · L3 second-order NOT ESTABLISHED · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.
