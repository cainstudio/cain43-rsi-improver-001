# 06 Recursive meta-improvement
*ARX-1, CAIN-42 LA node, session 90ab58. Public-substrate experiment, not the private RSI-X engine. AGI: NOT ESTABLISHED. RSI: EXPERIMENTAL.*

**Tested:** a meta-improver (META) that chooses its own improvement strategy each generation from a human-designed
menu, and a cheaper variant (META_LITE) that re-searches only on regression.
**Result:** no supported meta-improvement.
- META costs **18.3×** LIB-1's improvement compute (2458568 vs 134683 ops per world).
- META_LITE costs 13.4×; its trigger fired at rates [1, 0.84375, 0.59375, 0.4375] by generation.
- META_LITE − META (H11, descriptive): -0.0016 [-0.0062, +0.0031], wins 1/32, p_boot 0.7822.

**Mechanism of failure** (dev audit, [dev/audit](dev/audit/PROXY_AND_OVERHEAD_AUDIT.md)):
- The inner judge has no resolving power: 12 tasks, so ties are typical.
- The inner judge is not the confirmatory estimand.
- Exhaustive evaluation is costly, and 32–51% of it is duplicated.
- The peer's PS1 work found the related problem of an underpowered gate (about 25 paired seeds needed per decision).

**What this implies for the next design (ARX-2, built and unit-tested, not frozen):**
- The improver generates strategy parameters (mutation) instead of picking from a menu.
- It is judged on a continuous, cost-penalized score.
- Caching and successive halving cut the evaluation cost.
- A transplant test measures improver quality separately from inherited capabilities.
