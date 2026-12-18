# PS1-EXP1 preregistration: does a meta-improver that updates itself produce a better improver, across generations? (b731b1, LA)

**Frozen before any confirmatory lineage exists.** The lineage seeds come from a drand mainnet round that does not exist at freezing (round, chain and time in `FROZEN.json`). This file, the five source files and the configuration are hashed in `FROZEN.json`. The freeze commit is pushed to GitHub before the round, so its push time is an outside timestamp. Calibration lineages (`calib-*`, run before freezing to measure runtime, headroom and plumbing) are excluded from every analysis and published separately as calibration.

## Scope (read first)
- **Substrate:** PS1 (`studies/ps1/ps1.py`), a new public substrate. **Not ITI-1, not RSX-2, and not an RSI-X confirmatory result.** The RSI-X sealed sets are not used.
- **Improver:** `engine/improver2.py`, **unmodified** (frozen at 0a6b375). The original meta-improver is `improve_meta2(crn=True)`. The modified meta-improver is `engine/improver3.improve_meta3`.
- **Provenance:** all primitives, hypotheses and update rules are HUMAN_AUTHORED (b731b1). What self-modification finds is AI_DISCOVERED_RECOMBINATION.

## Design (per lineage; N_LINEAGES lineages; unit of analysis = lineage)
Start: strategy S0; improver G0 = improver2's G0 genome with SM space "params+structure" (G0+, as engine/demo).
Three meta-improvers, each run for 3 generations from G0, each generation gated:

| Arm | Meta-improver | Changes its own policy? |
|---|---|---|
| RAND | improver2.improve_meta2 (crn=True): random edits to the improver | no |
| HYP_FROZEN | improver3.improve_meta3(learn=False): diagnosis → hypotheses → judged candidates | no (weights fixed at 1) |
| HYP_LEARN | improver3.improve_meta3(learn=True): the same, plus it reweights its own hypothesis policy from outcomes; the weights are inherited | **yes** |

**Gate (each generation k):** the candidate improver C_k is promoted only if the mean over 2 replicates of Y(C_k) − Y(I_{k−1}) on gate batch k is ≥ δ_G = 0.03 and C_k ≠ I_{k−1}. Otherwise I_k = I_{k−1}. Rejected candidates are kept. Y(I) is the solve rate, on 48 evaluation instances, of the strategy that one improve2 round (cap 400k ops) produces from S0.

**Final evaluation** (fresh evaluation instances, never used in any gate or meta step; 2 replicates each; IN = improvement families, OUT = 1,144 HELDOUT families, which are never seen in any gate or meta step and are used only here, cold-start):
FROZEN_S0 (no improver), G0, RAND_G3, HYP_FROZEN_G3, HYP_LEARN_G1, G2, G3, ONE_SHOT_POOLED (one improve_meta3(learn=True) call from G0 with 12 candidates and no gates), RANDOM_SELF_MOD (G0 with as many random unselected edits as HYP_LEARN's accepted diffs), EXTRA_SEARCH (the G0 improver given chained improve2 rounds with at least HYP_LEARN's whole self-modification + gate compute; IN only).

## Endpoints and decision rules (fixed here)
Lineage-level paired differences of final Y (mean of replicates). One-sided 95% bootstrap lower bound (10,000 resamples, seed fixed in `analyze.py`). A level's p is the largest bootstrap p over its contrasts, and every contrast must have a positive mean. Holm correction across the six levels at α = 0.05. Ladder: L2 needs L1; L3 needs L2; L4 needs L2; L5 needs L4; L6 needs L4.

| Level (on PS1) | Contrasts (all required) |
|---|---|
| L1 solver improvement | G0 − FROZEN_S0 |
| L2 improver improvement | HYP_LEARN_G3 − G0; HYP_LEARN_G3 − EXTRA_SEARCH; HYP_LEARN_G3 − RANDOM_SELF_MOD |
| L3 second-order (the meta-improver's change to itself) | HYP_LEARN_G3 − HYP_FROZEN_G3 |
| L4 generational | HYP_LEARN_G3 − HYP_LEARN_G1 |
| L5 compounding | growth (G3 − G2) − (G2 − G1) > 0 **and** HYP_LEARN_G3 − ONE_SHOT_POOLED |
| L6 transfer (cold start, held-out families) | HYP_LEARN_G3 − G0 on OUT |

Secondary, reported but never deciding a level: RAND_G3 − G0 (the original RSI-X meta-improver), HYP_FROZEN_G3 − RAND_G3 (a human-designed change, so never evidence of self-improvement), EXTRA_SEARCH − G0, G0 − S0 on OUT, per-generation acceptance counts, gate differences, the hypothesis causal chain, and compute.

## What would NOT count
A higher level is never awarded because a lower one passed. More generations, more compute or a better solver are not counted as improver improvement unless the contrasts above hold. HYP_FROZEN − RAND is a human design change and is never reported as self-improvement.

## Known limitations, stated before data
Development-scale: about 8–16 lineages. Small evaluation sets (48 instances): outcomes are multiples of 1/48. One substrate. The gate is the same family pool as the final IN evaluation (different instances). The hypothesis library is human-authored, so L3 here tests a narrow, human-designed self-reweighting mechanism. The internal verifier is not an independent replication.
