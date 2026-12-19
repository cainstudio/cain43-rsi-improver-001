# 15 Verifier red team
**Author-side tamper suite** (verify_arx.py --tamper; results in [TAMPER_OUTPUT.txt](TAMPER_OUTPUT.txt) and [TAMPER_RESULTS.json](TAMPER_RESULTS.json)):
T1 fabricated capability · T2 false provenance · T3 edited promotion · T4 omitted cost · T5 false fallback · T6 swapped task ·
T7 forged parent · T8 modified raw · T9 changed prereg · T10 capability worse than its baseline, plus T0 untampered control (must pass).

**Non-author red team:** session b731b1, the reviewer of record (see its branch `la-arx-review-b731b1`). Its LIB-1 red team found the
re-run-sample gap that V7 closes.

**Known residual weakness:**
- A forger who edits raw data, regenerates ANALYSIS.json and RAW_LOCK.json before committing the lock is caught only if the forged world lands in the V6 audit sample, which is drawn after the lock.
- Detection is therefore probabilistic unless all worlds are re-run.
- Re-locking (committing RAW_LOCK twice) is flagged.

A PASS means consistency and reproducibility, not scientific validity.

## Verifier history (disclosed, nothing hidden)
**v1.0 (as committed at 4ef038d) FAILED on the real data.** The output is kept as [VERIFY_OUTPUT_v1.0_FAIL.txt](VERIFY_OUTPUT_v1.0_FAIL.txt), and the
v1.0 code as [dev/verify_arx_v1.0_as_frozen.py](dev/verify_arx_v1.0_as_frozen.py). There were two defects, both in the verifier, not the data:
1. **V3:** the round regex matched only the dry-run wording "drand round N", while the preregistration writes "round **N**". As a result the seeds "did not re-derive" and the online check queried no round.
2. **C4:** v1.0 assumed a capability id appears only once. In 5 lineage-arms a RETIRED chain was later re-discovered and re-promoted
   as a **new record** with the same id (each with its own promote decision). v1.0 read this as "returned to ACTIVE".
   This is a real **mechanism finding**: retirement has no memory, so the gate can re-admit what it retired. That is a
   provenance-and-trust weakness to fix in the next design.

**v1.1:** accepts both round wordings and keys records by (id, born gen). It still forbids a record from vanishing or a RETIRED
record from turning ACTIVE. A variable-shadowing bug in the first v1.1 draft crashed the control run, so that tamper run was discarded and re-run.
The verifier is not covered by the preregistration's frozen hashes (only code/*.py are), so this change is a disclosed post-hoc verifier fix,
not a change to the experiment or the analysis.

**v1.1 results:** [VERIFY_OUTPUT.txt](VERIFY_OUTPUT.txt) **PASS**.
- V1–V5 and V7 passed, and C1–C8 passed on all 32 worlds.
- V6: audit round 6740223 (published after the raw-lock commit) selected worlds 1003008537 and 2555217120; both re-executed byte-identically.
- Tamper suite: [TAMPER_OUTPUT.txt](TAMPER_OUTPUT.txt) **10/10 forgeries detected, untampered control passes**.
