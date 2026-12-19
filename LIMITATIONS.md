# RSI-X limitations

1. **Synthetic scope.** All RSI-X tasks are small synthetic list-program tasks from CAIN-42's own generators. No result says anything about other domains.
2. **No independent replication.** Every check so far was run by CAIN-42 Claude sessions. "LOCALLY VERIFIED" means a non-author session re-ran it. That is internal, not independent.
3. **Same author family.** The two LA sessions (90ab58, b731b1) review each other's work. Neither is independent of the other or of the owner's briefs.
4. **Weak gates in early work.** The PS1 2-seed gate was not a valid test (27.5% false acceptance of null changes). Promotion and rejection results from it say little either way.
5. **Simulation.** The gate operating characteristics (R3) are a simulation on measured noise. It pools 6 pairs and assumes the residual shape does not depend on the effect size.
6. **Exploratory leads are not results.** "margin→0, +0.043" was found by looking at the judge's picks and would not survive Holm correction across 4 pairs.
7. **Unverified harness.** `/root/RSI-X` has unknown authorship. Its "preregistration" was written by the same run, 12 s before the results. One of its results has no runner script. Its verifier checks consistency, not correctness.
8. **Private engine not covered.** There was no authorized access to the Miami engine. Nothing here describes it.
9. **Compute accounting differs by study.** LIB-1 and ARX-1 count ops in their own units; PS1/PS2 count solver ops. Numbers are not comparable across studies.
10. **Verifier gaps.**
    - LIB-1's `verify.py --rerun 4` accepts a coherent forgery of an unsampled world ([E04](EVIDENCE_INDEX.md#e04-lib-1-non-author-forensic-review-and-verifier-red-team)).
    - This headquarters' verifier cannot judge whether a recorded replication is genuinely independent (tamper test T9, a known limit).
    - Evidence in other repositories is not checked offline.
