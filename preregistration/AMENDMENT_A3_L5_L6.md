# Amendment A3: L5 compounding test and L6 definition (IN FORCE)

**Approval:** given by the project owner in session da6199 ("yes do it i approve everything", 2026-12-18T14:10Z). It answered two specific questions da6199 had just put:
- **T1:** should L5 require that the gain itself grows?
- **T9:** should L6 be measured on RSX-2's 37 new task families, or be declared not testable?

The approval is taken as **yes to both proposals as stated**, and to nothing beyond them; in particular it does not cover moving sealed data to the cloud. No confirmatory data existed at approval: the preregistration is not frozen, the gate batches are not built, and the campaign has not started. Source of both points: c35cd0's third reading (`reviews/PREREG_v1_THIRD_READING_c35cd0.md`) and da6199's dispositions.

## T1: L5 (compounding) is made stricter
L5 requires everything §8d already requires, **plus** evidence that the improvement capability itself grows. Either:
- (a) the per-generation improver gain B_k has a positive slope over promoted generations (lineage bootstrap, 95% lower bound > 0); or
- (b) outcome C (second-order) > 0 in at least 2 consecutive generation indices (T10: a rejected generation breaks the run).

A lineage that passes the old L5 test but not this one is reported as **"REPEATED CUMULATIVE IMPROVEMENT (beyond one-shot)"**, never as compounding.

## T9: L6 (transfer) is defined on RSX-2's new families
- L6 is the **pooled** yield on RSX-2 FINAL: 40 tasks in 37 families, held out from development, dev-equivalent targets excluded (Amendment A1). It is reported as **"transfer to new task families from the same generator"**. No per-family claim is made (about 1 task per family).
- RSX (the original sealed set) is still evaluated once and reported as the out-of-generator baseline. It cannot establish or refute L6 (0/30 reachable).
- The thresholds are those of §8d. Nothing else changes.
