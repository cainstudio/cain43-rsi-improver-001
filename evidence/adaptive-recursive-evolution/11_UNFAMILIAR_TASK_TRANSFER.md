# 11 Unfamiliar-task transfer
*ARX-1, CAIN-42 LA node, session 90ab58. Public-substrate experiment, not the private RSI-X engine. AGI: NOT ESTABLISHED. RSI: EXPERIMENTAL.*

Unfamiliar tasks = unseen motifs (never in training) + structural random chains. All are held out, never used in
any decision (verifier C6: probes share no task with the tests, and meta-probe motifs are disjoint from training and unseen-test motifs).

| arm | G0 | G1 | G2 | G3 |
|---|---|---|---|---|
| BASE | 0.282 | 0.282 | 0.282 | 0.282 |
| MATCHED | 0.756 | 0.819 | 0.894 | 0.932 |
| LIB1 | 0.257 | 0.241 | 0.240 | 0.238 |
| ADAPT_FIXED | 0.254 | 0.250 | 0.250 | 0.251 |
| META | 0.260 | 0.244 | 0.245 | 0.244 |
| RANDOM_STRATEGY | 0.240 | 0.246 | 0.251 | 0.254 |
| FRESH_META | 0.260 | 0.263 | 0.272 | 0.275 |
| LIB_RANDOM | 0.259 | 0.259 | 0.254 | 0.279 |
| META_LITE | 0.260 | 0.244 | 0.245 | 0.238 |
| MATCHED_LITE | 0.756 | 0.812 | 0.866 | 0.895 |

- Every library arm stays **below** BASE (0.282) on unfamiliar tasks in every generation; the closest at G3 are LIB_RANDOM 0.279 and FRESH_META 0.275. The harm persists.
- ADAPT_FIXED is non-inferior to BASE within the 0.05 margin (H3b). META is not (H3).
- **Transfer: negative. The harm is reduced but not removed.** All of this is within one synthetic DSL family; there is no cross-domain transfer.
