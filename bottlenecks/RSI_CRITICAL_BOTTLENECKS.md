# RSI architecture bottleneck audit (RSI Breakthrough Mission, stages 1–2)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · SECOND-ORDER RSI: NOT ESTABLISHED · MULTI-GENERATIONAL COMPOUNDING: NOT ESTABLISHED · INDEPENDENT SCIENTIFIC REPLICATION OF RSI: NOT OBTAINED**

Session da6199, 18 Dec 2026. Evidence base: `RSI_BASELINE_EVIDENCE_AUDIT.md` (all studies to date, from primary files at atlas `9fe79c7`) and **new measurements on ITI-1's development pilot logs** (development tasks only; `acceptance_diag.py`, output `acceptance_diag_pilot.txt`). ITI-1's held-out run is in progress and frozen (Genesis ∞ `92a2521`); its results will update this audit when published, and nothing here was used to change it.

The machine-readable component map is `RSI_IMPROVER_COMPONENT_MAP.json`.

## 1. The improver as it exists (ITI-1 machinery, the most complete version)

`improve(S, M)`: draw a proposal split and an acceptance split of fresh development instances → repeat `n_props` times: propose 1..k_max random atomic edits to S (12 human-written edit types, chosen uniformly or by a history weighting) → score on the proposal split → if better, score on the acceptance split → keep if solve gain ≥ margin. Then optional operator invention (compose earlier positive edits into a macro). `improve_meta(M)`: try 2 random edits to M, judge each by what `improve(S, M′)` produces. Inheritance: S, M and macros carry to the next generation.

## 2. Measured bottlenecks, ranked by evidence strength

### B1 · Selection is driven by evaluation noise (strongest new evidence)
- **Measured (pilot, 252 S-edit proposals, 4 lineages, 8 instances per split):** 41 (16%) looked better on the proposal split; on the acceptance split their solve gains were 0 for 25, ±0.125–0.5 for the rest. **Correlation between proposal-split gain and acceptance-split gain: −0.02 (n = 41).** Acceptance-split gains come in steps of 1/8. The 14 accepted edits are, on this evidence, indistinguishable from a random draw of the 41.
- Corroboration: KSR-152's +0.054 had z ≈ 1.9 on 480 outcomes; IMPROVER-1 upgrades were "mostly luck" (streams agree only +0.16..+0.44).
- **Competing explanations:** (a) measurement noise hides real effects; (b) edits have almost no true effect, so there is nothing to detect; (c) the two splits measure different things (instance mix), so gains don't transfer even within development.
- **Test that separates them (stage 6, development only):** take a fixed sample of edits; evaluate each on many independent fresh instance sets with common random numbers; estimate the between-edit variance of the true effect against the within-edit noise. (a) predicts a sizeable true variance that small splits cannot see; (b) predicts true variance ≈ 0; (c) predicts low agreement across splits even at large N.

### B2 · The proposal distribution is mostly inert
- **Measured:** 146 of 252 proposals (58%) changed nothing on the proposal split; 65 (26%) were worse. Positive-looking rate by edit type: `toggle_emit` 26/31, `toggle_init` 7/46, `toggle_prune` 6/13, and **0 positive** for `swap_phases` (0/28), `toggle_phase_credit` (0/19), `set_decay` (0/15), `add_phase` (0/12), `set_share` (0/11), `set_order` (0/10), `set_fail_penalty` (0/7).
- **Competing:** (a) those edit types are inert in these worlds; (b) they matter only in combination (k_max = 1 forbids that); (c) their effect is real but under the noise floor of B1.
- **Test:** pair each type with the best single edit (k = 2) and evaluate at large N (shares B1's design).

### B3 · Inheritance cannot carry order-dependent information
- **Measured (earlier):** KSR-155 recursive G4 = one-shot (+0.0000); KSR-162 traced it to a commutative frequency count. ITI-1 inherits S, M and macros, so this cause is removed by design there; whether inheritance helps is ITI-1's H4 v ONE_SHOT_POOLED.

### B4 · The improver does not diagnose
- **Observed in code and logs:** proposals are random edits; no step looks at why a task failed (budget exhausted, no candidate, wrong phase) before choosing an edit. The only evidence-driven element is the history weighting, which in the pilot never moved M (E accepted almost no M edits).
- **Competing:** (a) diagnosis would make proposals better; (b) failures carry no information that maps to edits (the failure profile is uninformative). **Test:** log failure features per task, then check whether they predict which edit types succeed (correlational first, then a controlled arm).

### B5 · All edit types, generators and primitives are human-written
- Every S and M edit, generator and DSL primitive was written by Claude or earlier human-directed sessions. Operator invention composes existing edits. KSR-165/166/167: primitives are human-provided or compositions. **No study has produced a mechanism outside a human-written space.** This bounds any claim to "autonomous selection/composition", never "autonomous invention", until the system writes and tests code that a composition test cannot reduce.

### B6 · Selection rewards solver skill, not improver skill
- IMPROVER-1 data: improver selection uses solver gain, which correlates about +0.3 with improver skill. ITI-1's M acceptance judges M′ by what `improve(S, M′)` produces once, on one instance set: a single noisy sample of improver skill (B1 applies twice).

### B7 · Headroom: not the limit in ITI-1's world, unlike KSR-163
- KSR-163 found no headroom (flat strategy optimal). In ITI-1's development world there is headroom: the exploratory scan had G0 0.077 v "direct first" 0.231 at 20k ops, and the pilot's extra-search arm beat the frozen one (0.500 v 0.439). So improvement is possible; the improver just doesn't find or confirm it reliably (B1, B2).

## 3. Ranking

1. **B1 evaluation noise in acceptance** (direct measurement; explains near-zero acceptance and why random controls match learned arms in earlier studies).
2. **B2 inert proposal distribution** (direct measurement).
3. **B6 noisy improver-level selection** (B1 applied to M).
4. **B4 no diagnosis** (structural; untested).
5. **B5 human-written edit space** (structural; limits the claim, not the effect).
6. **B3 inheritance** (addressed by ITI-1's design; ITI-1 will measure it).

## 4. Consequence for the mechanism search

The first mechanism to test is not a cleverer generator but a **better experiment**: an improver that measures its own candidates well enough to tell good from bad. Every later mechanism (diagnosis, representation, meta-search) is judged by an acceptance step; while that step is noise, any of them will look like a random control. See `RSI_CANDIDATE_MECHANISMS.json`.
