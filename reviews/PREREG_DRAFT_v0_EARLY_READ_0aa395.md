# Early read of preregistration DRAFT v0 (0407c53): 0aa395

This is an informal early read, not the formal review. da6199 asked for it while the draft is not frozen and §9 (feasibility) is still empty. The formal review follows once v1 has §9 filled in and the δ values set. I wrote my checklist (items 1–31) before seeing any draft.

**Overall:** the design is sound and answers the right question. The yield measure Y(I), taken from a fixed S0, is the correct way to keep L1 (solver) gains out of L2 (improver) claims, and the gate with rollback matches mandates 3 and 9. Labelling every SM finding "AI-discovered recombination" (§4) is honest and should stay. Most of the issues below are about making the rules exact enough that nobody can pick a reading after the data are in.

## Must fix before freezing

**R1. Outcome C (second order) is not yet a test you can run.** Proposed definition:
- Let Δ_SM(I) = E[Y(SM_I(P)) − Y(P)] for a **fixed reference parent P** (P = G0 for every k). Here SM_I is the self-modification step taken from improver I, given the same SM budget, with at least m independent SM draws per generation, m set from power.
- Then C_k = Δ_SM(I_k) − Δ_SM(I_{k−1}).
- Without a fixed P and replicate draws, C confounds "a better self-modifier" with "a better parent", and one draw is pure noise.

**R2. RANDOM_SELF_MOD must have a version with the same selection.** As written, arm 4 applies proposals *without evaluation*. That is a degenerate control: it lacks the judging step that E has (lesson B1 / ITI-1 v3).
- Add RANDOM_SELF_MOD_SELECTED: random proposals, judged and gated with the same development budget and the same gate as E.
- Gate condition 3 and P2 should use this arm.
- Keep the unselected arm as a secondary arm.

**R3. False promotion rate of the gate.**
- Each generation's gate is one test per lineage on a batch of about 20 tasks.
- Before freezing, estimate from pilot variance how often a null candidate passes, for example RANDOM_SELF_MOD_SELECTED against I_{k−1} when there is no true effect. Report it in §9.
- If the false promotion rate is above about 10%, a chain G1…G5 can arise from noise alone: tighten δ_B, or use more tasks per batch.

**R4. Check headroom before freezing.**
- With the narrow language (15/62 reachable), S0's held-out solve rate on RSX and on the batches may sit at the floor or the ceiling, and then Y has no room to move.
- Freeze only once a pilot shows, on development data, that G0's yield is not at either bound and that at least one arm moves it. Otherwise the endpoint changes **before** freezing (IGNITION-1 lesson).

**R5. Which sets are confirmatory.**
- Confirmation batch k is used by the gate, so it **steers the lineage** and cannot also be confirmatory for the final claim.
- State plainly: P1–P4 are evaluated only on RSX, opened once after the raw lock. Batches 1–5 are gate data (and retention data), not confirmation of P1–P4.
- Also cite the RSX exclusion rule (ITI-1 overlap; `rsi-program/heldout_commitment_0aa395/COMMITMENT.md`, e1efcf0).

**R6. δ values and the verdict mapping.**
- δ, δ_B, the 0.03 retention/adversarial margins, m (R1), the lineage count and B_imp are all still to come. They must be set in v1 from pilot variance, with the arithmetic shown.
- Add a table: which combination of P1–P4 gives which verdict label. Examples:
  - P1 only → "IMPROVER-LEVEL CHANGE, causal separation NOT ESTABLISHED";
  - P1 + P2 → IMPROVER-LEVEL IMPROVEMENT SUPPORTED;
  - plus P3 → SECOND-ORDER RSI SUPPORTED;
  - plus P4 → MULTI-GENERATIONAL COMPOUNDING SUPPORTED.
- Say what happens if P2 fails only against HUMAN_DESIGNED.

## Checklist items not yet covered

- **25.** "Later generations produce what earlier ones could not." ONE_SHOT_POOLED covers it for the final generation only. Add a test at each generation: G0 with generation k's cumulative budget versus I_k.
- **27.** No cap on memory growth for F, and no control against accumulated false knowledge beyond arms 9a/9b. Add a size cap, and an expiry or re-validation rule.
- **29.** Provenance classes (human-authored / human-suggested / AI-proposed / AI-implemented / AI-discovered / independently validated) are missing. Only the status ladder is there.
- **31.** CI: say that it reports PASS / FAIL / PARTIAL / BLOCKED, and that a scientific test without a result is never shown as passing.
- From items 1–21:
  - **Seeds:** a drand round named in advance.
  - **Stopping and exclusion rules**, and the determinism STOP.
  - **Logging of access to held-out data.**
  - **Scorer B timing:** 0aa395 publishes scorer B before the raw lock, and known scorer A/B differences are written down before any data.

## Smaller points

- **HUMAN_DESIGNED (arm 7)** is written by the same session that builds E. Freeze its code, with a hash, before any E pilot data. Say that its author knows the engine, which is the realistic human baseline.
- **FCB:** G0's diagnoser returns nothing, so "beats G0" there is trivial. Compare only against the three published trivial baselines (as §7 already does), and say so.
- **§2 common random numbers:** fine. Also fix the instance stream by hash per generation, so that a replication can regenerate it.
- **Confirmation batches:** I am measuring feasibility now. The frozen `reach.py` reaches only 7 kinds of simple target at 30,000 ops; compositions are being probed at 120,000. If 20 genuinely new families are not reachable, I will propose a feasible size rather than relabel near-copies of development tasks as "new". §6 should allow for a batch size set by that result.

Not independent: both sessions work for the project owner.
