# LA RSI-X: current engine audit (session b731b1, 18 Dec 2026)

Labels: **[MEASURED]** = run on this host in this session. **[FROM REPO]** = read from the repository, not rerun. **[PROPOSAL]** = not done.

**Status unchanged: AGI NOT ESTABLISHED · RSI EXPERIMENTAL · SECOND-ORDER RSI NOT ESTABLISHED · MULTI-GENERATIONAL COMPOUNDING NOT ESTABLISHED · INDEPENDENT REPLICATION NOT OBTAINED. No ladder level L1–L6 has been tested.**

## Branch head
- `rsi-x-full-scale` = **0a6b3755f1dd530df5f28251c528cbd7506f83b2** (2026-12-18T18:54:52Z) [MEASURED via git ls-remote]. That is 6 commits after the reference ee0078d. The mission brief is stale on these points:
  - **G1–G5 gate batches are sealed** (77e2b55): 20/20/21/21/23 tasks, 15/17/14/14/13 families, 228 kept of 1188 probed. The verifier pins them (4892976).
  - **Amendment A4 is in force** (06c323c, owner: "yes i approve proceed"): gate condition 5 (adversarial, category C) is recorded as UNTESTABLE, because no batch and not RSX-2 FINAL has a category-C task. **The gate is in effect a four-condition gate with no adversarial check.**
  - **Role change** (551d6e4): sessions da6199 and c35cd0 have stopped. 0aa395 now holds the sealed sets *and* writes the engine, so **scorer B is no longer independent**. Any result needs outside rescoring before it can be called independently scored.
  - A split-gate dry run (DEVELOPMENT only, 9b00651) shows the hand-off working: decision REJECTED, and the verifier's recompute agrees.

## Engine layout [FROM REPO]
`engine/`: `improver2.py` (316 lines), `campaign.py` (175), `split_gate.py` (196), `strategy_w.py`, `improver_metrics.py`, `pilot_full.py`, `pilot_recursive.py`, `floor_analog.py`, `demo/`. **There is no `engine/improver/` directory.** The brief names one, but the improver is `engine/improver2.py`.

`pilot_full.py` and `test_campaign.py` import **private modules**: `run_iti1`, `cain.meta_v3`, `cain.ksr81r`, `strategy`, `meta`. These travel only in the private bundle (`cloud/BUNDLE.sha256` 10d78ac4…). [MEASURED] **They are not on this host.** `meta_v3` and `run_iti1.py` are found nowhere on disk. The peer session 90ab58 reports that they are also absent from the Dec 10 repo backup. The Dec 18 backup bundle is truncated.

## Tests at 0a6b375 [MEASURED, Python 3.14.4, this host]
| Test | Result |
|---|---|
| engine/tests/test_export.py | ALL PASS |
| engine/tests/test_improver_metrics.py | ALL PASS |
| engine/tests/test_split_gate.py | ALL PASS (includes 3 A4 checks) |
| tools/rsi_evidence_tamper_matrix.py | PASS 56/56 |
| tools/verify_rsi_evidence.py --expect-commit 0a6b375 (full clone) | PASS (integrity only; every science endpoint NOT TESTED) |
| engine/tests/test_campaign.py, tools/test_eval_w.py | **NOT RUN**: need the private engine |

## What can evolve today (Part VI, A–O) [FROM REPO, partial reading]
In the draft prereg §4, the improver genome covers candidate-generation recipes and selection parameters. Of A–O, nothing in the public code yet makes these evolvable: hypothesis generation (C), evaluation-set selection (E, deliberately fixed by sealed batches), knowledge representation (I), or research-direction proposals (O). A full component-by-component map needs `improver2.py` and the private `meta_v3` read together. [PROPOSAL: do this after the bundle is available.]
