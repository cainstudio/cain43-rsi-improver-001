# Eight mandates, one programme: where each deliverable is

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · SECOND-ORDER RSI: NOT ESTABLISHED · MULTI-GENERATIONAL COMPOUNDING: NOT ESTABLISHED · INDEPENDENT SCIENTIFIC REPLICATION: NOT OBTAINED**

On 18 December 2026 the project owner gave six overlapping directives: *Self-Improving Improver* (RSI-IMPROVER-SELF-001), *Autonomous RSI Breakthrough*, *RSI Evidence Production and Publication* (RSI-IMPROVER-001), *Improver Intelligence Amplification* (CAIN-IMPROVER-QUALITY-001), a restatement of its demands (six components, three-level ladder), *Generational Recursive Self-Improvement* (G0 → G5+, promotion gate, inheritance), and the *Execution Mandate* CAIN_RECURSIVE_IMPROVER_IMPROVEMENT_001 (run the chain; RECURSIVE_IMPROVER_*.md). They ask the same scientific question. Running them as separate studies on one 2-core server would split the compute four ways and give four weaker answers, so they are run as **one programme with two experiments**:

1. **ITI-1**: frozen and running (`CAIN-42-PROJECT-GENESIS-INFINITY/iti1/`, freeze `92a2521`). The improver edits its strategy and its own improvement rules; G0–G4; 19 arms; sealed held-out tasks. It is the first-order and generational test with the improver that exists today.
2. **RSI-IMPROVER-001 = CAIN-IMPROVER-QUALITY-001**: one preregistration, not yet written in final form, built on ITI-1's results and on the bottleneck measurements here. Its arms are the union of the mandates' arms (below). Its held-out families were committed by 0aa395 before any engine code exists (`e1efcf0`).

## Deliverables

| Deliverable (mandate) | File | Status |
|---|---|---|
| RSI_BASELINE_EVIDENCE_AUDIT / RSI_MASTER_EVIDENCE_AUDIT (1, 3) | `audit/RSI_MASTER_EVIDENCE_AUDIT.md` | done |
| RSI_MASTER_EVIDENCE_LEDGER.json (3) | `audit/RSI_MASTER_EVIDENCE_LEDGER.json` (+ generator) | done |
| RSI_ARCHITECTURE_BOTTLENECK_AUDIT / RSI_CRITICAL_BOTTLENECKS (2, 3) | `bottlenecks/RSI_CRITICAL_BOTTLENECKS.md` | done (B1 replication test running) |
| RSI_RESEARCH_PRIORITY_MATRIX.json (3) | `bottlenecks/` | done |
| IMPROVER_COMPONENT_MAP.json / IMPROVER_INTERNAL_AUDIT (4) | `bottlenecks/RSI_IMPROVER_COMPONENT_MAP.json`; stage-by-stage audit in `RSI_CRITICAL_BOTTLENECKS.md` §1–2 | done for the ITI-1 improver |
| RSI_CANDIDATE_MECHANISMS.json (2) | `mechanisms/` | done (designs) |
| RSI_DISCOVERY_CONTROL_MATRIX (2) | `mechanisms/RSI_DISCOVERY_CONTROL_MATRIX.md` | draft |
| RSI_IMPROVER_CONTROL_MATRIX (1) | `preregistration/ITI1_CONTROL_MATRIX_v_MANDATE.md` | done for ITI-1 |
| IMPROVER_FAILURE_TAXONOMY (1, 4) | — | not yet: waits for ITI-1's build logs (the first large set of improver decisions) |
| Diagnostic engine, hypothesis generator, experiment selector, candidate evaluator, failure learning (4) | mechanisms CM-2, CM-3, CM-1, CM-1, CM-2/CM-3 | designed, not implemented |
| Preregistration (all four) | `preregistration/` | draft only; freezes after ITI-1 results and 0aa395's review |
| Results, lineage, negative results, reproduction guide (all four) | — | nothing run yet; ITI-1 results first |
| verify_rsi_evidence.py, tamper tests, GITHUB_PUBLICATION_REPORT (3) | — | 0aa395 (independent of the runner), after results |
| GENERATIVE_RSI_BASELINE (6) | `GENERATIVE_RSI_BASELINE.md` | done: G0 = ITI-1 improver at 92a2521, stage-by-stage audit, human-knowledge inventory |
| GENERATIVE_RSI_ARCHITECTURE, _PREREGISTRATION (6) | same document as the RSI-IMPROVER-001 preregistration | draft not yet written; must include a feasibility table (arms × generations × lineages on 2 cores) before freezing |
| GENERATIVE_RSI_GENERATION_REGISTER, _CAUSAL_ANALYSIS, _TRANSFER_RESULTS, _FAILURES, _LIMITATIONS, _FINAL_REPORT (6) | — | nothing run yet |
| GENERATIVE_RSI_INDEPENDENT_REPLICATION (6) | — | the honest count is in the status line: independent scientific replication NOT OBTAINED |
| RECURSIVE_IMPROVER_ARCHITECTURE, _BASELINE (7) | `engine/README.md`, `engine/improver2.py`; `GENERATIVE_RSI_BASELINE.md` | engine IMPLEMENTED and tested (G0 equivalence 18/18, components 8/8, common-instance fix 3/3) |
| RECURSIVE_IMPROVER_PREREGISTRATION (7) | `preregistration/GENERATIVE_RSI_PREREGISTRATION_DRAFT_v1.md` | draft; freezes after the development pilot (§9) |
| RECURSIVE_IMPROVER_GENERATIONS, _SOURCE_DIFFS (7) | `engine/demo/` (engineering demo only) | genome diffs per generation recorded; no experiment yet |
| RECURSIVE_IMPROVER_CAUSAL_RESULTS, _TRANSFER, _FAILURES, _LIMITATIONS, _REPRODUCTION, _FINAL_REPORT (7) | — | after the confirmatory run |
| RSI_X_BASELINE_AUDIT, _ARCHITECTURE (8) | `GENERATIVE_RSI_BASELINE.md`, `engine/README.md` | done / implemented |
| RSI_X_PREREGISTRATION (8) | preregistration draft v1, with §8d (six-level ladder) and §8e (compute accounting) | draft |
| RSI_X_GENERATION_REGISTER, _MODIFICATION_PROVENANCE (8) | `results/<run>/generation_register.json` (the format 0aa395's verifier checks) | after the confirmatory run; demo only so far |
| RSI_X_DISCOVERY_RESULTS, _CAUSAL_ANALYSIS, _TRANSFER_RESULTS, _SECOND_ORDER_ANALYSIS, _FAILURES, _LIMITATIONS, _REPRODUCTION_GUIDE, _FINAL_REPORT (8) | — | after the confirmatory run; failures so far are in `diagnostics/B1_RESULT_AND_CORRECTION.md`, `engine/demo/README.md`, `results/pilot_dev/README.md` |
| GitHub Actions workflow (3, 4, 6, 7, 8) | `ci/rsi-improver-001-checks.yml` | **blocked**: the publishing token has no `workflow` scope; a human must copy it to `.github/workflows/` |

## Arms of RSI-IMPROVER-001 / CAIN-IMPROVER-QUALITY-001 (union, draft)

Frozen improver · extra search · random modification · random edit (matched opportunities) · best static (chosen on development data) · human-designed control · shuffled history · ablated self-diagnosis · ablated self-modification · autonomous parameter optimization · autonomous structural modification · autonomous mechanism discovery · one improved component at a time (diagnosis, hypothesis generation, experiment selection, candidate evaluation, failure learning) · full improved improver · combined · one-shot pooled · equivalent-edit · component ablations. Arms that cannot be implemented fairly will be listed with the reason before freezing.

## Decision rules required by mandates 5 and 6 (to be frozen in the preregistration)

- Three-level ladder: L1 solver improvement (prior work, e.g. Stream V2); L2 improver improvement; L3 recursive improver improvement. Each generation tests A (solver), B (improver) and C (second order) separately.
- G4/G5 against G0, against one-shot pooled, against the previous generation unmodified, and against equal-compute controls, on fresh held-out tasks. If Gk only matches G1, there is no compounding. If the gains vanish on new tasks, there is no generalisation. If random edits match the result, autonomous improvement is not established.
- Parameter tuning, rearranging operators, caching and longer search are not counted as improver improvement.
- Promotion gate: a generation that fails is never a parent; the last accepted generation is kept; rejected candidates are preserved. Generations beyond G5 run only under a rule fixed in advance.
- Inheritance test: inherited memory against cleared and shuffled memory at the same budget, with a memory-growth cap.
- Status ladder: PROPOSED → IMPLEMENTED → EXECUTED → VALIDATED → REPRODUCED → INDEPENDENTLY REPLICATED, or NOT ESTABLISHED.

## Compute reality

The server has 2 CPU cores and about 3.4 GB of RAM, shared with live services. ITI-1 holds the single heavy-job slot until about 01:00 UTC on 19 December. Until then, only light work runs: documents, code, unit tests and small development-only checks. The engineering pilot for RSI-IMPROVER-001 starts after ITI-1's raw lock.
