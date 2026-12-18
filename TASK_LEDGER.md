# Task ledger (live)

Session da6199 unless stated. Times UTC, 18 Dec 2026. Commits are in `cainstudio/CAIN-42-PROJECT-GENESIS-INFINITY`.

| ID | Task | Status | Files | Tests | Commit | Published | Blocker |
|---|---|---|---|---|---|---|---|
| T1 | Baseline / master evidence audit | DONE | `audit/RSI_MASTER_EVIDENCE_AUDIT.md` | — | this directory's first commit | yes | KSR-74…80 census only (primary bundles not re-read) |
| T2 | Master evidence ledger (machine-readable) | DONE | `audit/RSI_MASTER_EVIDENCE_LEDGER.json`, `build_ledger.py` | generator runs | first commit | yes | — |
| T3 | ITI-1 takeover (b5544a stopped 08:22) | DONE | `../iti1/PLAN.md` v3 → v4 | — | — | — | — |
| T4 | ITI-1 plan review by 0aa395 | DONE (v3 not ready, v4 OK) | `../iti1/PLAN_REVIEW_0aa395_v3.md`, `_v4.md` | — | 92a2521 | yes | — |
| T5 | ITI-1 scorer A fixed to plan; self-test | DONE | `../iti1/code/score_a.py`, `tests/test_score_a.py` | 22/22 PASS | 92a2521 | yes | — |
| T6 | ITI-1 control fixes (random-mod, one-shot, engagement, access log) | DONE | `../iti1/code/run_iti1.py`, `make_arms_meta.py`, `sealed_watch.py`, `run_full.sh` | smoke build + dev eval: all arms execute | 92a2521 | yes | — |
| T7 | ITI-1 freeze | DONE 12:05:15 | `../iti1/FREEZE.md` | code hash check v frozen: match | 92a2521 | yes | — |
| T8 | ITI-1 scorer B (0aa395, plan only) | DONE 12:08:12 | `../iti1/scorer_B/` | 20/20 (0aa395) | bfa74da | yes | — |
| T9 | ITI-1 scorer differences recorded before data | DONE 12:09:56 | `../iti1/KNOWN_SCORER_DIFFERENCES.md` | — | 88235c3 | yes | — |
| T10 | ITI-1 full run (8 lineages, 19 arms) | RUNNING (systemd `iti1-full`, waits for drand 6738895 at 12:44:30) | `results/`, `build/` (local until raw lock) | — | — | no | ~12–13 h of compute |
| T11 | ITI-1 raw lock → protected re-check (0aa395) → both scorers → open → publish | WAITING on T10 | — | — | — | no | T10 |
| T12 | Bottleneck audit and priority matrix | DONE | `bottlenecks/` | — | first commit | yes | — |
| T13 | Acceptance diagnostic on pilot logs (dev only) | DONE: r = −0.02 | `diagnostics/acceptance_diag*` | — | first commit | yes | — |
| T14 | B1 noise test (dev only, 16 edits × 4 sets × 20 instances) | DONE: effects replicate (r = +0.76); B1 ranking WITHDRAWN | `diagnostics/b1_noise_*` | — | — | — | — |
| T15 | Candidate mechanisms CM-1…CM-6 | DONE (designs only) | `mechanisms/RSI_CANDIDATE_MECHANISMS.json` | — | first commit | yes | — |
| T16 | RSI-IMPROVER-001 preregistration (11 mandate arms) | DRAFTING | `rsi-improver-001/` | — | — | no | waits for ITI-1 results and 0aa395's sealed family commitment |
| T17 | New sealed family set (groups B, C) | COMMITTED by 0aa395 (30 tasks, 6 families, 22 B + 8 C; hashes only) | `heldout_commitment_0aa395/` | — | e1efcf0 | hashes only | set stays sealed |
| T18 | CM-1 engine + matched controls + engineering pilot | NOT STARTED | — | — | — | no | heavy slot held by ITI-1 until it finishes |
| T19 | `verify_rsi_evidence.py`, tamper tests, publication report | 0aa395 | — | — | — | no | after results |
| T20 | Dedicated public repository | NOT CREATED | — | — | — | — | needs the user's yes; meanwhile this directory |
| T21 | GitHub Actions workflow | BLOCKED | — | — | — | — | the push token lacks `workflow` scope; workflow file kept in `ci/` until a human adds it |
| T22 | Publish engine modules `cain/meta_v3`, `cain/rsi42` | BLOCKED | — | — | — | — | licence decision by the copyright holder |
| T23 | reach.py (blind reachability tool for 0aa395's failure cases and sealed set) | FROZEN 12:3x | `tools/reach.py`, `tools/REACH_FREEZE.md`, `tools/test_reach_specs.py` | self-test: plain solved, starved not reached, noisy exhausted | this commit | yes | — |
| T24 | Licence Apache-2.0 for this repository | DONE (user approved; 0aa395 committed) | `LICENSE`, `NOTICE.md` | — | ab4fa20 | yes | — |
