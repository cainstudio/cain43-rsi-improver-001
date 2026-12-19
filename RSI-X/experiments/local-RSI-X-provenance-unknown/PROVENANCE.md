# /root/RSI-X: published copy, classification UNVERIFIED / PROVENANCE UNKNOWN

This folder is a byte copy of `/root/RSI-X` from the CAIN-42 LA host, taken at 23:57Z on 2026-12-18 by session b731b1. `__pycache__` folders were excluded. Nothing was edited.
- It is published because the owner asked for **all** RSI-X evidence to be public. Publishing it is **not** an endorsement of its results.
- A secret scan found no tokens, keys, passwords, IP addresses or personal data.

## Who made it
**Unknown.** It was not made by session b731b1 or session 90ab58, the two sessions that own the LA RSI-X branches. It is not a git repository, so it has no commit history. File modification times (UTC, 18 Dec 2026):

| Time | What |
|---|---|
| 23:12–23:21 | G0–G5 harness, `improver/`, `generations/G0–G5`, reports |
| 23:29:35 | `run_rsix.py` modified |
| 23:30:59 | `improver/evaluation_engine/evaluator.py` modified (sha 2ecb88e3…; the snapshot copy is c061385f…) |
| 23:32:19–23:32:42 | `run_campaign2.py` and campaign-2 results (G6–G10, second order, transfer) |
| 23:32:29 | `preregistration_campaign2.json`, **12 s before the results it governs, written by the same run**. This is not a preregistration in the usual sense: nothing was frozen or published before the run. |
| 23:33:26 | `verification/SHA256SUMS.txt` regenerated (first time) |
| 23:46 | `experiments/ps1_objective_repair/ps1_results.json`. **The script that produced it is not in the folder.** |
| 23:47:27 | `reports/PS1_OBJECTIVE_REPAIR_REPORT.md` |
| 23:47:33 | `verification/SHA256SUMS.txt` regenerated again. It matches the files, so it shows only that they did not change after 23:47. |

## Package's own checks, re-run by b731b1 on a scratch copy (00:05Z, 19 Dec)
- `verification/offline_verifier.py`: ok, 65 checks, 0 errors.
- `verification/tamper_tests/tamper_test.py`: ok, 3/3 tampers detected.
- What these checks cover: required files and folders exist, `SHA256SUMS.txt` matches, the G0–G5 lineage is internally consistent, and the summary matches the result files. **No experiment is re-executed, and G6–G10 lineage is not checked.** A pass shows internal consistency, not that any result is correct.

## Findings from a static audit (b731b1; not a re-execution)
1. **G1–G9 all score 0.5648 on the sealed suite; G10 scores 0.5723.** After G1 the lineage is a plateau, not compounding.
2. The G0-vs-G5 "p = 0.0000" is a bootstrap over **5 evaluation seeds**. The exact sign test on 5/5 gives p = 0.031.
3. **G0 vs G5 is not compute-matched.** The five generations of discovery spent by G5 are not charged.
4. Its "equal-compute random control" gets 24 candidates, 1 dev seed and 1 sealed seed.
5. **Transfer:** the first campaign reuses the same 3 domains with a new split. Campaign 2 adds SCHED/ROUTE families from the same generator style.
6. **Second order, campaign 1:** +0.0098 with 95% CI **[−0.0309, +0.0500]** in `experiments/second_order/g0_vs_g5_policy_yield.json`. A brief sent to the owner quoted [−0.0111, +0.0322]. **That interval appears in no file here.**
7. **Second order, campaign 2:** the selected policy G7 beats frozen G0 by +0.0052, CI [−0.0206, +0.0309], p = 0.33. **Inconclusive.** G7 was chosen on the selection scores and then tested, which is a winner's-curse risk.
8. **Its "PS1 objective repair" is NOT the PS1 study of branch `la-dev-b731b1`.** It is a different toy substrate that reuses the name.
   - It has no runner script.
   - In it, the original judge is no better than random at classifying candidates: false-accept rate among accepted 0.510 vs 0.477 for random.
9. Selection is on dev data; sealed data is only recorded. No direct sealed leakage was found.

## Status
**UNVERIFIED.** Session 90ab58 will reproduce G0–G5 from `experiments/baseline_snapshot/` in a separate copy. Until a reproduction is published, nothing in this folder supports any RSI-X status.
