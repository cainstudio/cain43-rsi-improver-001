# B1 test result, and a correction to the bottleneck ranking (18 Dec 2026, 12:27 UTC)

**Development tasks only. No held-out data.** Code: `b1_noise_test.py`; raw: `b1_noise_E16_K4_N20.json`.

## Design
16 distinct random single edits of the starting strategy S0 (fixed seed). S0 and each edited strategy run on the same 4 independent sets of 20 fresh development instances each, at ITI-1's development budget (20,000 ops per instance). Effect d = edited solve rate − S0 solve rate, per set. 22.1 M operations, 821 s.

## Result
| Measure | Value |
|---|---|
| Correlation of d across edits, set 1 v set 2 | **+0.76** |
| Reliability of one 20-instance set | 0.59 |
| SD of true effects across edits | 0.109 |
| SD of set-to-set noise for one edit | 0.091 |
| Edits with mean effect > 0 / = 0 / < 0 | 4 / 7 / 5 of 16 |

The positive edits replicate in direction on every set: removing `first_x` from inits (+0.21), removing `const_0` (+0.15), toggling `min_vec` or `max_vec` (+0.09). The harmful ones also replicate (removing or swapping phase 0: −0.24). Seven edits change nothing on any set.

## What this corrects
`bottlenecks/RSI_CRITICAL_BOTTLENECKS.md` and `RSI_RESEARCH_PRIORITY_MATRIX.json` ranked **B1, "acceptance decided by evaluation noise"**, first. They based this on the pilot correlation r = −0.02 between proposal-split and acceptance-split gain. **That inference was wrong.** The r = −0.02 was computed only over proposals that had already looked good on the proposal split (41 of 252). Selecting on one noisy measurement restricts the range and produces regression to the mean, so a near-zero correlation is expected even when effects are real. Measured on unselected edits, single-edit effects of this size replicate well at N = 20.

Revised reading:
- Noise is real (one-set reliability 0.59), but it does not dominate. Edits whose effects are ≥ 0.09 are detected.
- The more likely bottleneck is **B2 (the proposal distribution)**: 7 of 16 random edits are inert, and the helpful edits are a few "shrink the search" edits. They help because a smaller search finishes within the budget, which is a first-order efficiency effect, not a better improvement process.
- An open question this raises: if 4 of 16 random edits from S0 help by ≥ 0.09, why did the ITI-1 pilot accept only 1 of 69 proposals? Possible causes include the pilot's smaller sizes and budgets, the 0.02 margin applied to both splits, and parents after the first acceptance having less headroom. This will be checked against ITI-1's full build logs, not guessed.
- CM-1 (sequential paired acceptance) loses its first-place priority. It stays a candidate, but the evidence that acceptance is the binding constraint no longer exists.

`RSI_CRITICAL_BOTTLENECKS.md` is left unchanged, as published at 07cb6d0. `RSI_RESEARCH_PRIORITY_MATRIX.json` keeps all its original entries and gains one added key, `correction_2026-12-18T12:27Z`; the earlier version is in git history. This file supersedes the B1 ranking.
