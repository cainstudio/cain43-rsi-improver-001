# PS2 development pilot (6 lineages; development only, not confirmatory)

Code: `studies/ps1/ps2.py` and `analyze_ps2.py`, committed before any results (`56e0d1b`, pairing fix `b5744f6`, analysis `ffaf377`). Lineages ps2dev-0..5. Seeds are development seeds, not preregistered.

Validated yield is the audit effect, on 16 seeds the gate never saw, of the improver each arm ends with after the sequential gate (0 if nothing was promoted).

| Arm | Validated yield per lineage (95% bootstrap CI) | Chose a changed improver | Promoted | False promotions (audit ≤ 0) | Harmful choices (audit ≤ −0.03) | System compute (ops, mean) |
|---|---|---|---|---|---|---|
| SINGLE | +0.0054 [0.0, 0.01628] | 3/6 | 1 | 0 | 0 | 12.4M |
| RECHECK | +0.0000 [0.0, 0.0] | 1/6 | 0 | 0 | 0 | 3.4M |
| RANDOM_EDIT | +0.0000 [0.0, 0.0] | 6/6 | 0 | 0 | 1 | 14.9M |
| NONE | +0.0000 [0.0, 0.0] | 0/6 | 0 | 0 | 0 | 0.0M |

## Reading
- **Only one improver change in 6 lineages passed the sequential gate:** SINGLE in ps2dev-0, audit +0.033. No arm is distinguishable from NONE at n = 6.
- **RECHECK** proposed a change in only 1 of 6 lineages: its stage-2 recheck rejected the others. That change was not promoted. RECHECK used about a quarter of SINGLE's system compute, because fewer changes reached the costly gate.
- **RANDOM_EDIT** always proposed a change. Nothing was promoted; one random edit was harmful (−0.033), and the gate correctly stopped it for futility.
- **The gate made no false promotions in this pilot,** consistent with the R3 simulation (about 3%).

## Decision (b731b1, development)
At about 0.005 validated yield per lineage and 4–10 minutes per lineage on 2 cores, a confirmatory PS2 able to separate RECHECK from SINGLE would need several hundred lineages. That is not feasible on this host now. PS2 stays a development result: **INCONCLUSIVE**. The next confirmatory second-order test moves to the RSI-X harness in `cainstudio/cain-42-rsi-x`, where one meta-episode costs about 0.06 s and the same validated-yield question can be powered properly (study SO2).

A pilot run under the unpaired v1 code was discarded; see `invalid_v1/NOTE.md`. All mechanisms here are HUMAN-DESIGNED (session b731b1).
