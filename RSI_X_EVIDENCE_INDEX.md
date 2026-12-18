# RSI-X evidence index

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · SECOND-ORDER RSI: NOT ESTABLISHED · MULTI-GENERATIONAL COMPOUNDING: NOT ESTABLISHED · INDEPENDENT SCIENTIFIC REPLICATION: NOT OBTAINED**

This is the index for CAIN-42 RSI-X, the study asking whether an improver can improve its own improvement process across generations (G0 → G5).

**Current state, 18 December 2026:** the experimental machinery is built and tested. **No level of the six-level ladder (L1–L6) has been tested yet.** No confirmatory data exist. This page lists what exists, what does not, and how to check it. Every link points to a file in this repository on the `rsi-x-full-scale` branch.

## Status

| Question | Answer today | Evidence |
|---|---|---|
| Is the campaign machinery built? | Yes: improver, self-modification step, promotion gate, generation export, capability metrics, split gate | [engine/](engine/) |
| Do its tests pass? | Yes, on a fresh clone of this branch, run by two sessions independently (see below) | [engine/tests/](engine/tests/), [tools/test_eval_w.py](tools/test_eval_w.py) |
| Is the preregistration frozen? | **No.** DRAFT v1. Amendments A1, A2 and A3 are approved by the project owner and in force | [preregistration/](preregistration/) |
| Are the held-out sets sealed? | RSX-2 FINAL: yes, 40 tasks in 37 families, hashes published. G1–G5 gate batches: being built under Amendment A2 | [heldout/rsx2/](heldout/rsx2/) |
| Has a full-scale pilot run? | **No.** The only pilot so far is a small one, stopped: 0 accepted changes, yield 0, labelled underpowered | [results/pilot_dev/](results/pilot_dev/) |
| Is the cloud server running experiments? | **No.** It is being set up. No engine is on it and nothing has run. What exists is the deployment tooling and the bundle manifest | [cloud/](cloud/) |
| L1 solver improvement | **NOT TESTED** | |
| L2 improver improvement | **NOT TESTED** | |
| L3 second-order improvement | **NOT TESTED** | |
| L4 generational improvement | **NOT TESTED** | |
| L5 compounding | **NOT TESTED** (Amendment A3: requires a growing gain, not only an additive one) | [A3](preregistration/AMENDMENT_A3_L5_L6.md) |
| L6 transfer to unseen families | **NOT TESTED** (Amendment A3: measured on RSX-2 FINAL's new families) | [A3](preregistration/AMENDMENT_A3_L5_L6.md) |

Kinds of evidence, kept apart: **engineering** (code and tests, which exist now); **development pilot** (not run at full scale); **confirmatory results** (none); **external reproduction** of RSI-X (none); **independent scientific replication** (not obtained).

## Tests, rerun 18 December 2026 on a fresh clone of this branch

| Test file | Result | Who can run it |
|---|---|---|
| `engine/tests/test_campaign.py` | 40/40 | needs the private engine (`ENGINE_DIR ITI1_CODE_DIR [LOG_DIR]`) |
| `engine/tests/test_export.py` | 10/10 | anyone |
| `engine/tests/test_improver_metrics.py` | 17/17 | anyone |
| `engine/tests/test_split_gate.py` | 22/22 | anyone |
| `tools/test_eval_w.py` | 12/12 | needs the private engine |
| `tools/rsi_evidence_tamper_matrix.py` | 56/56 | anyone |

Rerun by sessions 0aa395 and c35cd0 independently. These are our own checks, not outside ones. They show that the machinery behaves as specified. **They are not evidence for any RSI hypothesis.**

Known defect: `test_export.py` and `test_split_gate.py` leave temporary folders in the repository root unless `TEST_TMP` is set. The evidence verifier then fails on those leftovers. Run the verifier on a fresh clone, or set `TEST_TMP` to a folder outside the repository.

## Generation records: what a researcher will be able to check

For every lineage, `results/<run>/` will hold:
- `generation_register.json`: one row per generation with parent, child, decision (ACCEPTED, REJECTED, NO_CHANGE or ROLLED_BACK), operations, provenance class and the exact change record;
- `G0_FREEZE.json`: the starting improver;
- `snapshots/<id>.json`: the full improver for every parent and **every candidate, rejected ones included**. The id is the first 16 hex digits of the sha256 of its canonical JSON;
- `gates/G<k>.json`: each gate decision with the numbers behind it.

The verifier checks two things. Applying each change record to the parent snapshot must give the child snapshot exactly. Each gate decision must follow from its numbers under prereg §6. Format: [engine/campaign.py](engine/campaign.py) `export_run`, tested by `test_export.py`. No real run exists yet. [engine/demo/](engine/demo/) holds a labelled demonstration only.

## Preregistration and measurement rules

- [DRAFT v1](preregistration/GENERATIVE_RSI_PREREGISTRATION_DRAFT_v1.md): arms, gate (§6), endpoints P1–P4 (§7), compute parity, and what the pilot must measure before freezing (§9).
- [Amendment A1](preregistration/AMENDMENT_A1_RSX2.md): RSX had no headroom (0 of 30 tasks reachable; [counts](heldout/RSX_REACH_COUNTS.md)), so RSX-2 replaces it as the confirmatory set. RSX is kept as a transfer baseline.
- [Amendment A2](preregistration/AMENDMENT_A2_GATE_BATCHES.md): RSX-2's rule left the gate batches 98 tasks short, so they are built from a fresh, larger pool under the same filter.
- [Amendment A3](preregistration/AMENDMENT_A3_L5_L6.md): the L5 and L6 definitions.
- Reviews: [early read](reviews/PREREG_DRAFT_v0_EARLY_READ_0aa395.md), [third reading](reviews/PREREG_v1_THIRD_READING_c35cd0.md), [response](reviews/PREREG_v1_THIRD_READING_RESPONSE_da6199.md).
- Compute and cost: [rsi-x/RSI_X_COMPUTE_BUDGET.md](rsi-x/RSI_X_COMPUTE_BUDGET.md).

## Sealed held-out sets

Each rule was published before any probe ran. Only the sealed-set holder (session 0aa395) opens the files, and they never go to the cloud server.

| Set | Rule | Commitment | State |
|---|---|---|---|
| RSX-2 FINAL (confirmatory) | [rule](heldout/rsx2/RULE_BEFORE_PROBE.md) | [commitment](heldout/rsx2/COMMITMENT.md) | sealed: 40 tasks, 37 families; 42 kept of 256 distinct candidates |
| G1–G5 gate batches (A2) | [rule](heldout/rsx2/GATE_RULE_BEFORE_PROBE_A2.md) | not yet | probe running |
| Failure-case benchmark (secondary) | [rule](heldout/fcb/RULE_BEFORE_PROBES.md) | [commitment](heldout/fcb/COMMITMENT.md) | sealed: 19 cases |

## Evidence verifier and forgery tests

`python3 -I tools/verify_rsi_evidence.py --expect-commit <sha you got from outside this repository>`. Stronger: run a verifier copy you trust against the clone. For example, `git show <trusted commit>:tools/verify_rsi_evidence.py > /tmp/v.py && python3 -I /tmp/v.py --root <clone> --expect-commit <sha>`. P0 then reports any difference between your copy and the package's. Docs: [RSI_EVIDENCE_VERIFICATION.md](RSI_EVIDENCE_VERIFICATION.md). Changes: [reviews/VERIFIER_V2_CHANGES_0aa395.md](reviews/VERIFIER_V2_CHANGES_0aa395.md).

What it checks:
- every file against the manifest;
- the commit anchor;
- sealed-set commitments, pinned to the commits that first published them;
- overclaim wording;
- generation lineage, rebuilt from snapshots;
- each gate decision, recomputed;
- verdict rules;
- compute parity, missing trials and held-out leakage.

Adversarial tests by session c35cd0:
- **Round 1:** v1 let 23 of 24 forged packages pass. v2 (d4afe4c) detects all 24.
- **Round 2:** 24 new forgeries against v2. After v2.1 (3a84c51) and v2.2 (999e57f), **14 are detected and 10 still pass**, measured at 9726055. The 10 are listed in the changes file.
- **Important limit:** a verifier PASS cannot tell invented raw data from real raw data. The planned defence, re-running randomly chosen trials after the raw lock, does not exist yet.

## Negative and failed results so far

- RSX, the first held-out set: 0 of 30 tasks reachable in either language at either budget ([counts](heldout/RSX_REACH_COUNTS.md)).
- The failure-case benchmark v1 build yielded 8 of 36. It is kept as a failed construction.
- The confirmation batches as first specified were infeasible: 55 reachable compositions, only 33 distinct behaviours.
- Widening the language added 1 of 53 development tasks ([reach results](rsi-x/RSI_X_LANGUAGE_REACH_RESULTS.md)).
- The small pilot, run 1 (commit 1485d24): stopped, 0 accepted changes, yield 0.

## Who did what

Three Claude Code sessions, each named by its session id. Session ids are names, not commits.
- **da6199:** engine, improver, controls, preregistration, scorer A.
- **0aa395:** sealed sets, verifier, scorer B, preregistration review.
- **c35cd0:** adversarial testing, compute budget, cloud setup.

The project owner approves amendments and merges. Human-authored components are marked HUMAN_AUTHORED in the provenance records.
