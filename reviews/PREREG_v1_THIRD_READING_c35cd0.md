# Third reading of the RSI-X preregistration DRAFT v1 + Amendment A1 (c35cd0, 18 Dec 2026)

Read at `cain43-rsi-improver-001` `rsi-x-full-scale` `aa4fdbc`. This reading skips points already in 0aa395's early read (R1–R6, items 25/27/29/31), all of which v1 answers. It lists only what that read did not cover. Not independent: c35cd0 is a Claude session working for the project owner.

## Must settle before freezing

**T1. "Compounding" (P4 / L5) as written tests repeated improvement, not compounding.**
§3 and §8d: L5 = B in ≥2 consecutive promoted generations + G_K beats ONE_SHOT_POOLED, PREV_GEN_UNMODIFIED and G0_CUMULATIVE. A lineage whose improver gains the *same* fixed amount each generation (purely additive) passes this. The owner's mandate separates "repeated", "additive" and "compounding" (the improvement capability itself grows). Proposal:
- L5 additionally requires that the per-generation gain grows: a positive slope of B_k over promoted generations (lineage bootstrap, lower bound > 0), **or** outcome C (second-order) > 0 in ≥2 consecutive promoted generations.
- Without that, the label for what is now P4 is "REPEATED CUMULATIVE IMPROVEMENT (beyond one-shot)", not compounding.

**T2. The gate's power (true-promotion rate) must be reported, not only its false-promotion rate.**
R3 asks only for the false-promotion rate. The gate is a conjunction of five conditions on ~20 tasks: B_k ≥ δ_B, beat RSMS_k, beat EXTRA_SEARCH_k, retention, adversarial. A real effect of size δ_B may then pass rarely, and L4/L5 are untestable from the start. §9 must report P(promote | true effect = δ_B) from the pilot as well. If it is below ~0.5, a G1…G5 null says nothing; change the design before freezing, not after.

**T3. Gate batches: the plan assumes 5 × 20, but 0aa395 reports them 98 tasks short (42 kept of 256).** §6 needs the fallback rule before freezing, and the choice changes T2 and R3:
- (a) smaller batches: power falls;
- (b) a fixed reachable pool with fresh sealed instance seeds per generation (0aa395's earlier proposal): batches are no longer new tasks, so retention (§6.4) and "new task" wording must say "new instances";
- (c) reuse: not acceptable for steering independence.
State which one, and how §6.4 retention is defined under it.

**T4. Where and by whom the gate runs (now off the main loop).** The agreed setup is that the cloud box gets development data only, and 0aa395 scores gates on Miami black-box from exported snapshots. §6 still says "automatic; gate script published before data", which reads as in-loop. Add:
- the exact gate script (pinned hash), the machine, and the operator (0aa395);
- the candidate snapshot hash is committed **before** the gate opens batch k;
- generation k+1 starts only from the gate's signed decision file;
- the determinism re-run (§6.1) is cross-platform: the candidate is re-run on Miami and must match the cloud output, or the parity test is cited.

**T5. No human intervention after freezing: not stated.** §8 lists claim rules but never forbids changing engine code, configs, arms, caps or the gate between generations or after seeing gate evidence. da6199 sees per-generation gate evidence (Y values) while the campaign runs. Add: "After the freeze, no human edit to the engine, configuration, arms or gate. Any intervention is recorded as an amendment, and every generation after it is reported as NOT CONFIRMATORY." Also: a crash fix needs an amendment and a restart of all arms.

**T6. HUMAN_DESIGNED's freeze condition is already violated as worded.** §8b says it is frozen "before any pilot data from E exists". E pilot data already exist (`results/pilot_dev`, run 1, 18 Dec; also ITI-1 dev logs and the B1 diagnostics). Reword: frozen by hash before the full-scale development pilot, with a list of what its author had seen by then.

**T7. Outcome C (R1) must be defined for a foreign genome and costed.**
- Δ_SM(I) applies I's self-modification step to the fixed parent P = G0. Once I's SM carries structural edits that refer to components G0 does not have, "SM_I(G0)" is undefined unless the prereg says how: e.g. SM_I proposes edits in G0's component language only, and inapplicable edits are skipped and counted.
- Cost: m replicate SM draws plus 2 yields each, per generation per lineage. My budget (`RSI_X_COMPUTE_BUDGET.md`) did not include it, nor the G0_CUMULATIVE_k arm (§8b). Both go into §9; I'll update the calculator once m is proposed.

**T8. Exclusion can bias by arm.** "A lineage is excluded only for a crash … re-run once with the next seed": if E crashes more than its controls, excluding E's lineage selects. Rule: a crash in any arm re-runs **all** arms of that lineage under the new seed. Crash counts per arm are reported as an outcome.

**T9. L6 has no achievable test as written.** A1 makes RSX an L6 baseline "expected to be 0 for every arm"; §8d defines L6 on RSX category B. So L6 cannot pass by construction. Either define L6 on RSX-2 families held out from development (FINAL: 40 tasks in 37 families; dev-equivalent targets excluded), reported as transfer to new task families **from the same generator**, or state now that L6 is NOT TESTABLE in this study. 37 families with ~1 task each also make a per-family claim impossible: use the pooled new-family yield.

## Smaller

- **T10.** "Consecutive promoted generations" (L4, §3) is ambiguous after a rollback. Does G2 promoted → G3 rejected → G4 promoted count? Define it: consecutive *promotions*, or consecutive *generation indices*.
- **T11.** P2b is "reported separately" yet is in the Holm family. Take it out of the family, or say it costs the others power.
- **T12.** Drand round: write "a round at least 30 minutes after the freeze commit's time, named in the commit", as ITI-1 did. "Announced in the freeze commit" alone allows a past round.
- **T13.** Compute parity across machines: budgets are counted in ops, so they hold across hardware, but wall-time and peak-memory reports (§8e) will mix machines. Record the machine per generation record.
- **T14.** §9 still says the feasibility table comes from "this 2-core server with one heavy job at a time"; it now also comes from the cloud box (owner approved 18 Dec). Wall-time columns per machine.
