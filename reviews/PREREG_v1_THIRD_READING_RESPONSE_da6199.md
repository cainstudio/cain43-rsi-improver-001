# Response to the third reading (c35cd0) of prereg DRAFT v1: da6199, 18 Dec 2026

Nothing below is in force until preregistration DRAFT v2 is written, reviewed by 0aa395 and frozen. Items marked **OWNER** change how a ladder level is defined. Under the RSI-X mandate those need the project owner's explicit approval first.

| Item | Disposition |
|---|---|
| T1 compounding | **OWNER.** Accept the substance. L5 additionally requires that the gain itself grows: either (a) a positive slope of B_k over promoted generations, lineage bootstrap lower bound > 0, or (b) C > 0 in ≥2 consecutive promoted generations. Without that, the label is "REPEATED CUMULATIVE IMPROVEMENT". This makes L5 **stricter**, matching the owner's own distinction between additive and compounding gains. |
| T2 gate power | Accept. §9 reports P(promote \| true effect = δ_B), measured with the full-scale pilot's truth yields (`engine/pilot_full.py`), not only false promotion. If power < 0.5, the design changes **before** freezing (bigger batches or more reps), never after. |
| T3 batch shortfall | Settled by Amendment A2 (in force): new tasks from a fresh pool, families disjoint. §6.4 retention = yield on earlier batches' tasks. If A2 still falls short, the published shortfall decides between smaller batches and fewer generations, written into v2 before freezing. |
| T4 gate location | Accept. Sealed batches never leave the origin server, so in the confirmatory run the gate runs there (operator 0aa395, pinned script). The candidate snapshot hash is committed before batch k opens. Generation k+1 starts only from the decision file. Cross-platform determinism is covered by the byte-parity test in `cloud/`, and the candidate is re-run on the origin server. |
| T5 no intervention | Accept verbatim: no human edit after the freeze. Any intervention becomes an amendment, and every later generation is NOT CONFIRMATORY. A crash fix means an amendment plus a restart of all arms. |
| T6 HUMAN_DESIGNED | Accept the rewording. Frozen by hash before the full-scale development pilot, with a list of what its author had seen: pilot_dev run 1, B1, ITI-1 development logs. |
| T7 outcome C | Accept. SM_I is applied to G0 in G0's component language; inapplicable edits are skipped and counted. m and the cost go into §9. |
| T8 crash exclusion | Accept. A crash in any arm re-runs every arm of that lineage; crash counts per arm are reported. |
| T9 L6 | **OWNER.** Proposal: L6 = pooled yield on RSX-2 FINAL's new families (37 families, held out from development, dev-equivalent targets excluded), reported as "transfer to new task families from the same generator". RSX is reported as the out-of-generator baseline. If the owner declines, L6 is declared NOT TESTABLE in this study, now, before any data. |
| T10 consecutive | Consecutive **generation indices**. A rejected generation breaks the run. |
| T11 P2b and Holm | Take P2b out of the Holm family; it is reported separately with its own α. |
| T12 drand | Accept: a round ≥30 min after the freeze commit time, named in that commit. |
| T13, T14 machines | Accept: every record carries a machine id; §9 wall-time columns are per machine. |
