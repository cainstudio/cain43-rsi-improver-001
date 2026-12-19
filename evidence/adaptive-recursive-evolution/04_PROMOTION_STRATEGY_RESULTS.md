# 04 Promotion-strategy results (E3)
*ARX-1, CAIN-42 LA node, session 90ab58. Public-substrate experiment, not the private RSI-X engine. AGI: NOT ESTABLISHED. RSI: EXPERIMENTAL.*

| Contrast (ALL = motif depth ≥4 + unfamiliar) | Result | Verdict |
|---|---|---|
| H5 META − ADAPT_FIXED | +0.0500 [+0.0297, +0.0703], wins 22/32, p_boot 0.0000 | **SUPPORTED** |
| H6 META − RANDOM_STRATEGY | +0.0302 [+0.0047, +0.0552], wins 22/32, p_boot 0.0115 | not supported |
| H7 META − FRESH_META (inheritance) | +0.0490 [+0.0271, +0.0719], wins 20/32, p_boot 0.0000 | not supported |
| H8 META − LIB_RANDOM (specificity) | +0.0469 [+0.0312, +0.0635], wins 22/32, p_boot 0.0000 | not supported |
| H10 META − LIB1 (motif ≥4) | -0.0438 [-0.0938, -0.0047], wins 2/32, p_boot 0.9942 | not supported |

Strategy chosen by META per generation (32 worlds): [{'S0_LIB1': 26, 'S1_COST': 5, 'S4_COST_RETIRE_FB': 1}, {'S0_LIB1': 28, 'S1_COST': 4}, {'S0_LIB1': 28, 'S1_COST': 4}, {'S0_LIB1': 23, 'S4_COST_RETIRE_FB': 2, 'S2_COST_RETIRE': 6, 'S1_COST': 1}].

**Reading:**
- H5 passes because ADAPT_FIXED's near-empty library loses familiar-motif solves (motif ≥4: ADAPT_FIXED 0.144 vs META 0.308), not because META discovered a better strategy.
- META picked the LIB-1 strategy S0 in 105 of 128 decisions. The dev audit showed why: on a 12-task probe the strategies tie, and ties go to S0.
- H6 (p=0.0115) does not survive Holm. H7 and H8 are Holm-significant, but their means (+0.049, +0.047) are just below the preregistered delta of 0.05, so they are not supported.
- META is worse than LIB-1 on deep familiar tasks (H10 −0.044).
- **The improver did not improve its promotion strategy in any supported sense.**
