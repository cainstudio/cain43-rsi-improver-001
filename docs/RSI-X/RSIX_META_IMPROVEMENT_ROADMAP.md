# Meta-improvement roadmap (capability 4)

**Goal:** the improver discovers that its promotion strategy causes harmful inheritance, generates alternatives,
tests them on dev data, freezes one, and shows on held-out data, at matched compute, that it is better.

**What exists:** ARX-1 META, which per generation runs every strategy in a menu, scores each outcome on a dev
meta-probe, and adopts the best. The strategies are HUMAN_DESIGNED, and only the choice is automated.

**What the dev pilots taught us (development, not confirmatory):**
1. **Meta-search cost dominates.** Trying 5 strategies per generation costs ≈20× LIB-1's improvement compute. Charged
   honestly, matched plain search then gets ~30× the per-task budget and wins easily.
2. **Proxy mismatch.** META's inner objective (meta-probe solves at a fixed budget, half familiar tasks) is not the
   confirmatory estimand (unfamiliar solves at matched compute). It mostly picked the LIB-1 strategy. PS1's calibration
   shows a related symptom one level up: its inner judge's approvals did not predict the outer gate (0/11), for reasons
   still being separated (small-sample winner's curse vs setting mismatch; [83f9d06](https://github.com/cainstudio/cain43-rsi-improver-001/tree/83f9d06/studies/ps1/calibration)).
3. **The regression trigger did not save compute**: it fired in 75–100% of generations.

**Next steps, in order:**
- (a) Score strategies on the confirmatory estimand: unfamiliar-like probe solves minus the matched-compute
  opportunity cost.
- (b) Make strategy evaluation cheap: successive halving, or evaluate on a small probe and escalate only the leaders.
- (c) Let the improver generate strategy parameters (gate margin, f, retirement threshold) rather than choose from a
  fixed menu, and label what it generated.
- (d) Only then test whether the improved strategy discovers capabilities that the original strategy does not.
