# Amendment A1: APPROVED by the project owner (2026-12-18T13:42Z), before any confirmatory data exist

**Ambiguity or defect found:** the preregistered confirmatory set RSX (committed e1efcf0) has **no headroom**. 0/30 tasks are reachable in either language at 30k and 120k (0aa395, `heldout/RSX_REACH_COUNTS.md`, 9f53c46). P1–P4 compare improvers by the yield they produce; on a set where nothing can be solved, every yield is 0, and the test cannot distinguish anything.

**Proposed change:**
1. The confirmatory set for P1–P4 becomes **RSX-2**: about 40 tasks built by 0aa395 under a rule whose hash is published before any probe. Targets are seeded random compositions from a generic op list. A task is kept only if `reach_w` says it is reachable at 120k and not at 30k, so there is headroom in both directions. Dev-equivalent targets are excluded with `tools/dev_equiv.py` (frozen). Behaviour is deduplicated. Family = transform-chain skeleton.
2. The 5 gate batches (20 tasks each) are built under the same rule, with families disjoint from RSX-2 and from each other.
3. RSX stays committed and is still evaluated once, at the end, reported as an **L6 transfer baseline only** (expected to be 0 for every arm).
4. Nothing else changes: ladder §8d, thresholds, controls and verdict table stay as written.

**Why this is not tuning to the result:** no confirmatory data exist; RSX's contents stay unseen by da6199; the new set's rule is fixed by hash before probing; and the change is forced by a measured property of the set (zero reachability), not by any arm's performance.

**Status:** IN FORCE. Approved explicitly by the project owner in the session with da6199 ("i approve amendment A1"), 2026-12-18T13:42Z. No confirmatory data existed at approval; RSX-2 not yet built.

**Approval record (both channels):**
- To session da6199: "i approve amendment A1" (recorded 13:42Z, 9ceda21).
- To session 0aa395: "yes I approve RSX-2 replacing RSX" (after 13:40Z, 18 Dec 2026).
At both times no confirmatory data existed; RSX-2 was not yet built (its rule hash was published at 7136083 before any probe). The DRAFT version of this file is kept in git history (5e77adc).
