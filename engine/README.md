# improver2: an improver whose improvement machinery is itself editable (draft engine, not frozen)

`improver2.py` turns the frozen ITI-1 improver into six explicit components. Its self-modification step can change all of them, including itself:

| Component | In G0 | What self-modification can do |
|---|---|---|
| M: proposal count, edit combination, margin, proposer, history, macros | ITI-1's M0 | ITI-1's meta edits |
| D: diagnoser (rules: failure statistic → boosted edit types) | no rules | add, remove or mutate rules |
| X: experiment selector (sequential extra evidence near the margin) | off | set band and extra instances |
| F: failure memory (penalise edit types rejected under the same diagnosis; capped) | off | switch on, set the penalty |
| SM: self-modification (its own edit space and candidate count) | parameters only | switch to parameters plus structure; change its candidate count |

Status: **IMPLEMENTED**, not EXECUTED as an experiment. Nothing here is evidence of RSI.

## Tests
- `tests/test_g0_equivalence.py`: with the G0 genome, improver2 reproduces ITI-1's `improve()` and `improve_meta()` exactly: same strategy out, same accepted edits, same operation counts, same log rows and same meta decisions, on 3 development lineages. **18/18 PASS** (18 Dec 2026).
- `tests/test_components.py`:
  - every structural edit type is reachable and never mutates its input;
  - self-modification can edit its own space;
  - diagnosis rules fire correctly;
  - failure memory is capped and steers proposals.
  **8/8 PASS.**

Run both with `python3 -I -B tests/<test>.py ENGINE_DIR ITI1_CODE_DIR`. They need the engine modules; `cain/meta_v3` and `cain/rsi42` are not yet public (the licence decision is pending).

## Honest limits
- Every component, rule primitive and edit type is HUMAN_AUTHORED. Whatever self-modification selects is AI_DISCOVERED_RECOMBINATION of those primitives, not autonomous invention.
- Pure G0 can only edit ITI-1's parameters, so it can never reach its own structure. The study starts from **G0+**, which is G0 with the structural space opened. That opening is a human decision and is recorded as such.
- Candidate improvers are judged, as in ITI-1, by one improvement run on a small judging set. Whether that judgement is reliable enough is exactly what the preregistration's false-promotion analysis (§9) must settle before any claim.

## Campaign runner (`campaign.py`)
Runs generations with an **automatic promotion gate** and **rollback**, and writes the generation register. The gate decides from yield measured on gate data, never from the improver's own judgement score. A rejected successor is never a parent; it stays in the register with its diff. `tests/test_campaign.py`: 25/25 PASS. It forces accept-all, reject-all and alternating gates and checks:
- `improver_before` always equals the last ACCEPTED `improver_after`;
- the final genome contains exactly the accepted successors (real inheritance, not relabelling);
- the gate is consulted only when there is a successor;
- ops > 0 in every row;
- the yield gate accepts only gains ≥ δ.
