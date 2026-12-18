# LA RSI-X: gate false-promotion simulation (b731b1, 18 Dec 2026)

**This is a SIMULATION under an assumed task model. It is not a measurement and not RSI-X evidence.** Code: `rsi-x/gate_null_sim.py` on local branch `la-dev-b731b1`. Output: `rsi-x/gate_null_sim_LA_b731b1.json`. 4,000 lineages per cell, seed 20261218+, 4 workers at nice 15, 153 s.

**Why:** prereg §9 requires the gate's false-promotion rate under the null before freezing, and requires the gate to be tightened if that rate is above 10%. No pilot exists, so the real rate cannot be computed. This run shows which settings are likely to matter.

**Model (assumption):** the G1–G5 batch sizes are 20/20/21/21/23 (counts only, from the commitment). Each task's solve probability is drawn from Beta, with mean p and concentration 2. Under the null, all four arms share it, and each repetition is an independent Bernoulli draw per task. The decision rule is the real `engine/split_gate.decide_full`: conditions 2, 3 and 4 apply, and condition 5 is UNTESTABLE under A4.

## Results (rates; e = true candidate gain in solve probability per task)
| Setting | G1 false accept (e = 0) | P(≥1 false accept in G1–G5) | P(≥2 false accepts) | G1 accept when e = 0.05 | G1 accept when e = 0.10 |
|---|---|---|---|---|---|
| δ_B 0.03, reps 2–4, p 0.1–0.5 | 0.11–0.18 | 0.34–0.41 | 0.05–0.07 | 0.37–0.58 | 0.59–0.90 |
| δ_B 0.05, reps 2–4 | 0.08–0.15 | 0.20–0.33 | 0.02–0.05 | 0.36–0.47 | 0.56–0.84 |
| δ_B 0.10, reps 4 | 0.006–0.04 | 0.02–0.11 | ≤0.005 | 0.14–0.18 | 0.44–0.49 |

## Reading (under the model)
1. **At δ_B ≤ 0.05, the G1 false-promotion rate is at or above the prereg's 10% limit in most cells.** The gate would need tightening.
2. **A noise-only lineage reaches 2 or more promotions in 2–7% of lineages at δ_B ≤ 0.05.** With 8 lineages, an apparent L4-style "chain" from noise is not rare. This supports the prereg's lineage-level bootstrap and the controls; gate passes alone show little.
3. **Tightening costs power.** δ_B 0.10 with 4 reps brings false acceptance near 1–4%, but a true +0.05 gain then passes only about 15% of gates. More tasks per batch or more reps buy power; a larger δ_B does not.
4. The false-acceptance rate falls from G1 to G5 because the retention condition is applied to more earlier batches. It also lowers the power of a real gain.

## What this model leaves out (so the real numbers can be worse)
- The real Y includes **improve-stage randomness**: different improvers yield different strategies. That adds variance the Bernoulli model leaves out.
- **Selection before the gate**: "the best candidate C_k goes to the gate" is a maximum over several candidates on development data. If development and gate noise are correlated, false acceptance rises.
- Correlation between the parent and the candidate under common random numbers would lower the variance of the difference. Its size is unknown until the pilot.

**Action:** when the pilot exists, replace the task model with resampled pilot yields, then fix δ_B, reps and batch use in §9 for a false-promotion rate ≤ 10% and power ≥ 0.8 at the preregistered effect.
