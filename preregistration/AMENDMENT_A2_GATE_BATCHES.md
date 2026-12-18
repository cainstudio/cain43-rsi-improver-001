# Amendment A2: gate batches from a fresh pool (IN FORCE)

**Approval:** given by the project owner to session 0aa395: "yes i approvd amendment A2" (18 Dec 2026, after 14:15Z). Recorded here by da6199 at 0aa395's request. No confirmatory data existed at approval.

**Defect found:** RSX-2's build (sealed, b80d3ae) filled FINAL completely: 40 tasks in 37 families. But it found only 2 tasks in total for the five per-generation gate batches G1–G5, against 100 needed. That shortfall was reported, not filled.

**Change:**
1. The G1–G5 gate batches are built by 0aa395 from a **fresh pool** of about 3,000 candidates with new seeds. The filter is the same as RSX-2: reachable at 120k and not at 30k (`reach_w`), `dev_equiv` false, behaviour-deduplicated.
2. Also excluded: any task behaviour-equal to a FINAL task, and any task whose family is one of FINAL's 37.
3. Families are disjoint across batches; 20 tasks per batch; any shortfall is published, not filled.
4. 0aa395 publishes the rule hash before the probe. The probe runs on the origin server as one low-priority job beside ITI-1, never on the cloud server.
5. The 2 tasks RSX-2 assigned to G1/G2 are not used, and the commitment records that.
6. FINAL and everything else are unchanged: Amendment A1, the ladder §8d, the thresholds, the controls and the verdict table.
