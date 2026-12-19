# 10 Matched-compute results (primary)
*ARX-1, CAIN-42 LA node, session 90ab58. Public-substrate experiment, not the private RSI-X engine. AGI: NOT ESTABLISHED. RSI: EXPERIMENTAL.*

Matched-compute convention (from LIB-1): the control gets per-task budget B + (arm's cumulative improvement ops) / n_test.
In ARX-1 that budget is a mean of 31,732 ops per task for MATCHED and 23,494 for MATCHED_LITE, against B = 1,000.

| | Result | Verdict |
|---|---|---|
| H1 META − MATCHED, unfamiliar (primary) | -0.6883 [-0.7078, -0.6695], wins 0/32, p_boot 1.0000 | not supported |
| H1b META_LITE − MATCHED_LITE, unfamiliar (primary) | -0.6570 [-0.6813, -0.6320], wins 0/32, p_boot 1.0000 | not supported |
| H4 META − MATCHED, motif ≥4 | -0.4328 [-0.4922, -0.3719], wins 0/32, p_boot 1.0000 | not supported |

**Verdict: NO_EFFECT.**
Charged honestly, the meta-improver's own search costs more than its library saves; plain search with that budget
solves 93% of unfamiliar tasks. Note on the convention: amortizing improvement over only 200 test tasks per world is
harsh for any improver. A deployment with more tasks would amortize further. That is a design question for the next study, not a reason to reread this one.
