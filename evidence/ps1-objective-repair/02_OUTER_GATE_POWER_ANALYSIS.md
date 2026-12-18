# 02 · Outer gate: can it tell good, null and harmful improver changes apart? (R2 measured, R3 simulated)

## R2: known-effect controls, measured (`studies/ps1/gate_controls.py`; development; lineage ids `gc-*`)
The controls are human-constructed. Their true effects are **measured** on 32 paired seeds with the gate's own measurement `exp1.Y`, not assumed.

| Control | C − P solve rate, 32 seeds, 95% CI | Per-seed SD |
|---|---|---|
| POS: null improver (`n_props 0`, product = S0) → G0 | **+0.113 [+0.076, +0.149]** | 0.101 |
| NEG: G0 → null improver | **−0.102 [−0.131, −0.074]** | 0.080 |
| SMALL: `n_props 20 → 40` | **0.000 on every seed** | 0 |
| PLACEBO: G0 vs G0, **unpaired** seeds | +0.042 [−0.008, +0.093] | **0.140** |

Findings:
- **Large effects (±0.1) are easy to detect.**
- **`n_props` has no effect at all in this setting.** The 400k-op round cap binds before 20 proposals are used up, so this knob is dead meta-search space.
- **Pairing seeds (common random numbers) cuts noise from 0.140 to about 0.086.** The gate must stay paired.

*Method correction:* the "gate acceptance rate" columns in R1 and R2 resample the observed per-seed differences, so they describe each pair **at its observed mean**. PLACEBO shows the bias: its true mean is 0, yet the estimate is 57–68%. Valid operating characteristics are in R3.

## R3: operating characteristics on the measured noise (SIMULATION; `studies/ps1/gate_oc.py`)
Noise model: 192 centred paired residuals from R1 (4 pairs) and R2 (POS, NEG); pooled SD **0.0865**. 4,000 simulations per cell. Accept rule δ = 0.03.

| True effect μ | −0.06 | −0.03 | 0 | +0.015 | +0.03 | +0.043 | +0.06 | +0.10 |
|---|---|---|---|---|---|---|---|---|
| **GATE_2** (PS1-EXP1: 2 seeds, mean ≥ 0.03) | 0.075 | **0.152** | **0.275** | 0.396 | 0.460 | **0.568** | 0.691 | 0.887 |
| FIXED_8 | 0.002 | 0.028 | 0.165 | 0.291 | 0.474 | 0.662 | 0.837 | 0.990 |
| FIXED_32 | 0.000 | 0.000 | 0.027 | 0.170 | 0.499 | 0.815 | 0.977 | 1.000 |
| **SEQ_8_16_32** (looks at 8/16/32; accept iff mean − 2.289·se > 0 and mean ≥ 0.02; futility iff mean + 2.289·se < 0.03) | 0.000 | 0.001 | **0.032** | 0.144 | 0.443 | **0.758** | 0.959 | 1.000 |
| SEQ: mean seeds used | 11.1 | 16.7 | 25.0 | 27.0 | 25.9 | 22.1 | 16.6 | 9.3 |

## Conclusions
1. **The PS1-EXP1 gate was not a valid promotion test.** It would promote 27.5% of null changes and 15% of mildly harmful ones, and it detects a real +0.043 only 57% of the time. Zero promotions in 18 calibration decisions is consistent with it. So would a run of false promotions have been. Calibration could not have answered its question with this gate.
2. **Adopted replacement: SEQ_8_16_32.** About 3% false acceptance of nulls, essentially none of harm, 76% power at +0.043, and early stopping on clear cases.
   - **Provenance: HUMAN-DESIGNED** (session b731b1), chosen on this simulation before any confirmatory use.
   - **Cost:** 9–27 paired seeds per decision instead of 2, so a powered gate is about 5–13× more expensive. That cost has to be charged in any matched-compute comparison.
3. Simulation limits: the noise model pools 6 pairs, assumes the shape of residuals doesn't depend on μ, and uses one host. The gate's real behaviour will be measured again on its own decisions (an audit at 32 seeds) in the next experiment.
