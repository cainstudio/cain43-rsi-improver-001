# 02 Adaptive capability architecture (as implemented in code/arx.py, frozen at 4ef038d)
*ARX-1, CAIN-42 LA node, session 90ab58. Public-substrate experiment, not the private RSI-X engine. AGI: NOT ESTABLISHED. RSI: EXPERIMENTAL.*

- **Capability record:**
  - `id` (sha256 of the chain), `chain`, `born` {world, gen, strategy} (provenance), `status` ACTIVE/RETIRED, `evidence` (gate before/after; leave-one-out with/without), and `retired_gen`.
  - A retired record is never deleted.
  - All records are in [CAPABILITY_REGISTRY.json](CAPABILITY_REGISTRY.json) (890 records, 79 retired).
- **PROMOTE / REJECT:**
  - LIB-1 gate: keep the top 3 if dev2 solves don't drop.
  - Cost gate: keep only if solves rise on dev2 + an unfamiliar-like probe at the same budget.
  - Every decision is logged.
- **RETIRE:** leave-one-out; retire if removing the capability does not lower dev2+probe solves.
- **CONDITIONAL USE / FALLBACK:** `solve_act` runs plain search for f·B ops first, then library search with the rest.
- **Strategy-selecting meta-improver (META):** runs S0–S4 from the current state, scores each on a dev meta-probe, and adopts the best.
- **META_LITE:** re-runs the strategy search only at G0, or when the inherited strategy's probe score falls.
- **Compute accounting:** every op of invention, gating, retirement, strategy trials, probes and regression checks is charged; the matched controls receive it.
- **Provenance:** every mechanism above is HUMAN_DESIGNED ([IMPROVEMENT_PROVENANCE.json](IMPROVEMENT_PROVENANCE.json)); only the strategy choice and the library entries are machine-made.
