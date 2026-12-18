# Amendment A4: gate condition 5 is recorded as UNTESTABLE on the RSX-2 batches (IN FORCE)

**Approval.** The project owner approved this amendment in session 0aa395, in these words: "yes i approve proceed" (18 Dec 2026, about 19:00 UTC). No confirmatory data and no gate decision on a sealed batch existed at the time.

**Defect found.** Gate condition 5 (prereg §6, "adversarial: Y on batch k's category-C tasks is no worse than I_{k−1}'s by more than 0.03") needs category-C tasks: tasks where a shortcut that fits the training inputs fails on longer test inputs. The recorded-only shortcut test found **zero** category-C tasks in RSX-2 FINAL (`heldout/rsx2/COMMITMENT.md`) and in every A2 gate batch G1–G5 (`heldout/rsx2/GATE_COMMITMENT_A2.md`). The condition therefore has nothing to measure.

**Change.**
1. On a batch with no category-C tasks, gate condition 5 is recorded as `UNTESTABLE (Amendment A4: batch has no category-C tasks)` in the gate record (`catC_status`), with no category-C values. It does not block promotion.
2. An empty or missing condition 5 **without** that record is an error, never a silent pass. `engine/split_gate.py` raises, and the verifier's gate recompute fails.
3. Every report that cites a gate decision states that condition 5 was untestable on these batches. The gate on RSX-2 batches is therefore a four-condition gate, with no adversarial check. This is a stated limitation.
4. Nothing else changes: thresholds, conditions 1–4, the ladder, controls, endpoints, A1–A3.

**Implementation:** `engine/split_gate.py` (`CATC_UNTESTABLE`, `_cond5`, `evaluate_request(..., catC_untestable=True)`), `tools/verify_rsi_evidence.py` (`gate_recompute`), tests in `engine/tests/test_split_gate.py` (three A4 checks).
