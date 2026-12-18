# LA RSI-X: preregistration status (b731b1, 18 Dec 2026) [FROM REPO at 0a6b375]

- Preregistration: **DRAFT v1, not frozen.**
- Amendments in force, each approved by the owner: **A1** (RSX-2 replaces RSX as the confirmatory set; RSX is kept as the transfer baseline), **A2** (fresh-pool gate batches; now sealed at 77e2b55), **A3** (L5 needs growing gain; L6 is transfer to RSX-2 new families), **A4** (gate condition 5 is UNTESTABLE, with no category-C tasks).
- Sealed sets: RSX-2 FINAL is 40 tasks in 37 families (b80d3ae). G1–G5 are sealed (77e2b55). FCB is 19 cases (c1834e0). The holder is 0aa395 on the origin server ("Miami"). **None of them may come to this host.**

## Still missing before freezing (prereg §9, all need the full-scale development pilot)
1. The gate's false-promotion rate under the null, simulated from pilot variance. It must be ≤ 10%, or the gate is tightened.
2. A headroom check: G0's Y on development data must be neither at floor nor at ceiling. Also a floor-analog check that B_EVAL 30k is usable (else 120k, per da6199's note).
3. δ_B, δ for P1–P4, m (SM replicates), the number of lineages and B_imp, sized for power ≥ 0.8.
4. Evaluation fill at 30k and 120k. Fill was measured at 2.67 at a toy budget, so EVAL_FILL = 1.0 is not an upper bound.
5. The verifier's open items should be closed before freezing (see the red-team report): exclusion ids, seeds and δ_B pinned from the frozen prereg, and the post-lock re-execution audit.

## New issues for the owner and 0aa395 (not amendments; LA proposes none)
- **The gate has no adversarial condition (A4).** That is stated, but nothing replaces it. A shortcut-resistant check on development data could be preregistered as a secondary measure. [PROPOSAL]
- **Scorer independence was lost (551d6e4).** The prereg should name the outside rescorer and the rescoring protocol before freezing. Otherwise no result can be called independently scored. [PROPOSAL]

## Added after the gate simulation (b731b1) [SIMULATION, assumed model]
`LA_RSI_X_GATE_NULL_SIMULATION.md`: under a Beta-Bernoulli task model with the real `split_gate.decide_full`, δ_B ≤ 0.05 gives a G1 false-promotion rate of about 8–18%, above §9's 10% limit, and 2–7% of noise-only lineages reach two or more promotions. δ_B 0.10 with 4 reps lowers that to 1–4%, but power for a +0.05 gain falls to about 15% per gate. **§9 cannot be filled without pilot variance, and the gate will likely need more tasks or reps, not only a larger δ_B.** The L5 growth term needs its own power analysis.
## Verifier v2.3 introduces FROZEN_PARAMS.json [PROPOSAL for the freeze]
If 0aa395 and the owner adopt v2.3, the freeze must include `preregistration/FROZEN_PARAMS.json` (δ_B, exclusion rule ids, planned trials per run, audit drand round, k), pinned in the verifier's PINS.
