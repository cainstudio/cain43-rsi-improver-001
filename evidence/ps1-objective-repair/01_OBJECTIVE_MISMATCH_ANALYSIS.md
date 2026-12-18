# 01 · Why the inner judge and the outer gate disagreed (experiment R1)

**Question:** 11 candidate improver edits won the meta-improver's inner judge, and none passed the outer gate. Were the judge's wins (a) noise, a winner's curse on a small sample; (b) caused by different settings in judge and gate; or (c) real gains the gate failed to detect?

**Method (R1, development, lineage ids `rj-*`):** `studies/ps1/rejudge.py`
- Rebuilt every judged incumbent → winner pair from the logged edits. A replay self-check reproduces each recorded candidate's behaviour hash.
- Collapsed the 11 records to **4 distinct pairs**.
- Measured each pair on **32 fresh paired seeds** under two settings:
  - **J:** judge settings (1 round at a 250k cap, 12 fresh instances).
  - **G:** gate settings (`exp1.Y`, 1 round at a 400k cap, 48 fresh instances).
- Nothing reads HELDOUT families.

| Distinct change (all on G0) | Times the judge picked it | J: C − P solve, 95% CI | **G: C − P solve, 95% CI** | Gate's acceptance rate at its 2 seeds (δ 0.03) | Reading |
|---|---|---|---|---|---|
| `margin → 0` | 7 | +0.044 [−0.003, +0.092] | **+0.043 [+0.006, +0.080]** | **0.47** | real gain, **false rejection** by an underpowered gate → (c) |
| add rule `frac_budget > 0.5 → mode` | 1 | −0.021 [−0.072, +0.030] | +0.007 [−0.021, +0.036] | 0.26 | judge win was noise → (a) |
| `set_band 0.05, set_extra 20` | 1 | −0.010 [−0.035, +0.015] | +0.005 [−0.025, +0.035] | 0.33 | judge win was noise → (a) |
| `proposer → history` | 1 | −0.031 [−0.055, −0.007] | **−0.059 [−0.088, −0.031]** | 0.06 | **harmful**; judge wrong, gate right → (a) |

Additional measurements:
- Pooled per-seed SD of the gate-setting difference: **0.086**.
- Compute ratio, candidate over parent: 0.98–1.02. None of these changes buys its effect with more compute.

## Conclusions (development; 4 pairs; not confirmatory)
1. **The dominant failure is gate power, not a gameable proxy.** The gate decides on 2 seeds. With SD 0.086, a true effect of +0.043 is accepted about half the time, and the calibration's 4 tests all rejected it. About **25 paired seeds** are needed for 80% power at +0.043 (one-sided α 0.05; n ≈ ((1.645+0.842)·0.086/0.043)²).
2. **The judge is also weak:** 3 of its 4 distinct picks were noise or harmful. Selecting the best of several candidates on 12 instances and one seed produces winner's-curse wins.
3. **The settings mismatch is not the main problem.** J and G agree in sign wherever either is clear.
4. **Multiple-testing caveat:** 4 pairs were tested. The margin→0 interval excludes 0 only narrowly (a Holm-style correction over 4 would not), so it is a **lead to confirm, not a result**.

**Implication for the repair:** do not "fix the objective" (it was already a downstream objective). Fix **evidence quality at both levels**. That means a powered, sequential outer gate whose operating characteristic is measured on known-effect controls (02), and a meta-judge that spends compute on more seeds per candidate rather than more candidates per seed (03/04).
