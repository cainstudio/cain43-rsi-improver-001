# RSI-X full-scale campaign: state audit (18 Dec 2026, 13:35 UTC)

Session da6199. Branch `rsi-x-full-scale`, from `main` at `1485d24`. Nothing at or before 1485d24 is changed by this branch.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · SECOND-ORDER RSI: NOT ESTABLISHED · MULTI-GENERATIONAL COMPOUNDING: NOT ESTABLISHED · INDEPENDENT SCIENTIFIC REPLICATION: NOT OBTAINED**

## 1. What is implemented and executable

| Item | Where | Status |
|---|---|---|
| Self-modifiable improver: M, diagnoser D, experiment selector X, failure memory F, self-modification SM | `engine/improver2.py` | IMPLEMENTED |
| G0 behaves exactly as ITI-1's improver | `engine/tests/test_g0_equivalence.py` | 18/18 PASS (re-run by 0aa395 from a fresh clone, 07b1fb8) |
| Self-modification paths (9 structural edit types, SM edits its own space, diagnosis, failure memory) | `engine/tests/test_components.py` | 8/8 PASS |
| Common-instance judging of candidate improvers (fixes a defect inherited from ITI-1) | `improve_meta2(crn=True)`, `engine/tests/test_crn_fix.py` | 3/3 PASS |
| Widened strategy language dsl-core-1 (HUMAN_AUTHORED, frozen) | `engine/strategy_w.py` sha256 bbe0cf43… (7939712) | IMPLEMENTED; smoke-checked |
| Blind reachability tools | `tools/reach.py`, `tools/reach_w.py` | FROZEN |
| Generational pilot runner | `engine/pilot_recursive.py` (published before it ran) | EXECUTED at small scale, then stopped |
| Evidence verifier and tamper matrix (0aa395) | `tools/verify_rsi_evidence.py` (b335f53) | 14/14 tamper cases caught; every science endpoint NOT TESTED |

## 2. Preregistration
`preregistration/GENERATIVE_RSI_PREREGISTRATION_DRAFT_v1.md` is a **draft, not frozen**. Its six-level ladder (§8d) and compute rule (§8e) will be frozen unchanged. §9 (feasibility, the false-promotion rate under the null, headroom, δ values, number of lineages) is still empty, by design: it is filled from measurements before the freeze. Any change after the freeze needs an explicit amendment approved by a human.

## 3. What the pilot established, and what it could not
- **Established:** at 3,000 ops per instance and 6 instances per split, the improvement round accepted 0 of 8 proposals and self-modification accepted 0 of 3 candidates; yield Y = 0.0 at G0+ and G1. The headroom check fails **at that scale**.
- **Not established:** anything about improvement, positive or negative. An underpowered null is not evidence of no effect. The pilot is kept, unedited, in `results/pilot_dev/`.

## 4. Development-task reach of the widened language
- First run: complete, but its output was lost after 10 of 53 tasks. My commit ran `git stash -u` in the repository while the job was writing there.
- From those 10: old language 2, widened 1, newly reachable 1 (`alg_sum_all`).
- Re-run in progress outside the repository (15 of 53 rows at 13:35). Results go to `RSI_X_LANGUAGE_REACH_RESULTS.md`.

## 5. Server and resources (13:35 UTC)
| Resource | State |
|---|---|
| CPU | 2 cores. ITI-1 (unit `iti1-full`, nice 15) uses both. |
| Heavy-job lock `/root/cain-work/heavy.lock` | **HELD by ITI-1** (since 12:44:35Z) |
| Memory | about 1.7 GB available; ITI-1 capped at 800 MB (using about 80 MB) |
| Disk | 19 GB free |
| ITI-1 progress | 2 of 8 lineages building; each is on its 3rd of about 9 machinery arms. Expected RAW_DONE about 01:00 UTC 19 Dec, to be checked, not assumed |

**Blocker:** the full-scale campaign needs the heavy slot, so it cannot start until ITI-1 finishes. ITI-1 will not be interrupted. Until then only light work runs: the reach re-run, documents, tests, and the budget calculation from ITI-1's measured costs.

## 6. What remains, in order
1. Dev reach results → `RSI_X_LANGUAGE_REACH_RESULTS.md`.
2. ITI-1 → raw lock → protected re-check (0aa395) → both scorers → open → publish.
3. Budget and power: per-arm costs measured from ITI-1's build logs, and variance from the full-scale development pilot (B_DEV 20,000, N_INST 20). This fills preregistration §9.
4. Preregistration frozen after 0aa395's formal review; confirmation seeds from a drand round named in the freeze.
5. Full-scale G0+ → G5 campaign under the gate, then RSX evaluation, both scorers, verdict on the six-level ladder.
