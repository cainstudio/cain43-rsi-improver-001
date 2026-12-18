# GENERATIVE_RSI_BASELINE: the frozen G0 improver

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · SECOND-ORDER RSI: NOT ESTABLISHED · MULTI-GENERATIONAL COMPOUNDING: NOT ESTABLISHED · INDEPENDENT SCIENTIFIC REPLICATION: NOT OBTAINED**

Mission 1 of the *Generational Recursive Self-Improvement* mandate. Written by session da6199 on 18 Dec 2026, from the frozen source code; nothing here is a new experimental result. The status labels follow the mandate: PROPOSED → IMPLEMENTED → EXECUTED → VALIDATED → REPRODUCED → INDEPENDENTLY REPLICATED, or NOT ESTABLISHED.

## 1. Which improver is G0

G0 is the **ITI-1 improver** as frozen in `cainstudio/CAIN-42-PROJECT-GENESIS-INFINITY` at commit `92a2521` (12:05 UTC, 18 Dec 2026). It is the most complete improver in CAIN's history: the only one that can edit both the strategy it improves (S) and its own improvement rules (M). Later generations in this programme start from exactly these bytes.

| Item | Frozen value |
|---|---|
| Strategy language and S0 (`strategy.py`, `G0`) | sha256 `3347eef1bb3a8bb257b37756031c550f5b6afd40798d9f172dddc16a978d6b29` |
| Meta-improver and M0 (`meta.py`, `M0`) | sha256 `754ec09ce8155d50373ac24508f0aa0cc5752c31721e4037889f2c25d4a6eaf3` |
| Improvement loop, controls, evaluation (`run_iti1.py`) | sha256 `9810a01ebdd5c01bd2bb8d57cf29c2a03f606196b7ce06c4ad9fe136b3e7fbe6`; full list in `iti1/code/CODE_SHA256.txt` |
| Engine (imported closure, 15 modules) | `iti1/code/DEPENDENCY_HASHES.txt` |
| M0 | `n_props 8, k_max 1, margin 0.02, proposer uniform, hist_temp 1.0, greedy_chain true` (+ `invent_ops 0`, `macro_rate`) |
| Compute budget | 20,000 ops per development instance; 3 M ops per improve() round; 1.5 M per meta-candidate judgement; 30,000 per held-out instance |
| Development data | 53 tasks (`preregistration/dev_pool_53.txt`); fresh instance seeds per lineage, role and counter |
| Evaluation data | ITI-1 sealed set (25 tasks, 6 families, unopened); RSI-IMPROVER-001's sealed RSX set (30 tasks, committed by hash, `e1efcf0`) |
| Seeds | drand round 6738895 → `results/seeds.json` (ITI-1) |

## 2. The improvement pipeline, stage by stage, as it really is

| Mandate stage | What G0 actually does | File | Origin | Can G0 change it? | Measured effectiveness |
|---|---|---|---|---|---|
| State inspection | none beyond scores: the loop sees only solve rates and op counts of whole strategies | `run_iti1.py` | human | no | — |
| Performance diagnosis | **absent.** No record of why a task failed is used anywhere | — | — | no | — |
| Failure classification | **absent** | — | — | no | — |
| Hypothesis generation | a proposal = 1..k_max random atomic edits from **12 human-written edit types** | `meta.py propose, random_edit` | human | type weights only (proposer = history); the types themselves, no | B1 test: of 16 random edits from S0, 4 help, 5 hurt, 7 change nothing |
| Candidate generation / modification design / implementation | the same step: an edit is applied mechanically to the S dictionary | `meta.py apply_edit` | human | no | — |
| Experiment selection | **fixed**: every proposal gets the same two splits of N_INST = 20 instances; no choice of what to test next | `run_iti1.py improve` | human | no | — |
| Candidate evaluation | proposal split screen, then acceptance split | `run_iti1.py improve` | human | margin (via M) | B1: one 20-instance set has reliability 0.59 for single-edit effects |
| Acceptance / rejection | accept if solve gain ≥ margin on the acceptance split | `run_iti1.py improve` | human | margin, greedy_chain (via M) | pilot: 1 of 69 proposals accepted (cause not yet known) |
| Knowledge retention | per-lineage history of measured gains by edit type; online search-order prior inside the solver | `meta.py pick_type`; `strategy.py learn` | human | hist_temp, learn rule | INF-1: a shuffled prior did as well (FAILED) |
| Improvement inheritance | next generation starts from the accepted S and M and the macro library | `run_iti1.py full` | human | no | KSR-155: inheritance equalled one-shot; ITI-1 H4 tests it again |
| Self-modification | improve_meta: 2 random M edits from **8 human-written meta-edit types**, each judged by one improve(S, M′) run | `run_iti1.py improve_meta` | human | this *is* the self-modification step | pilot: M almost never changed |
| Invention | macros: compositions of edit lists that were accepted before | `meta.py macro_candidates` | human | invent_ops, macro_rate | off in M0; not engaged in the pilot |

## 3. Human-supplied knowledge (all of it, as far as the code shows)

Everything in G0 is human-authored (by Claude sessions acting for the owner, or by earlier CAIN engineering): the strategy language and its 8 generators, the 4 inits and 4 emits, the 12 S-edit types, the 8 M-edit types, the acceptance rule, the history rule, the macro rule, the budgets and the task families. **G0 contains no autonomously discovered mechanism.** A later generation can only change parameter values and toggles inside these spaces, plus compose macros of existing edits. In the mandate's terms, that is parameter tuning and recombination, not invention.

## 4. What existing results show, and what was re-checked

| Result | Level (mandate ladder) | Status | How re-checked |
|---|---|---|---|
| Stream V2: fixed redesigned search +0.150 at 0.67× compute | L1 solver improvement | REPRODUCED (internal re-execution 90/90 identical rows) | atlas reruns, 17 Dec |
| KSR-81R engine | engine only, not an RSI hypothesis | REPRODUCED: Darla Brown, signed, self-declared independent re-run, 14/14 + 2/2 | attestation 11/11; corrected result: no second-order gain at the 0.05 bar |
| IMPROVER-1: better improver of solvers | partial L2 | EXECUTED; not self-caused (P2 −0.69) | both scorings |
| SELFMOD-1, IMPROVER-2, INF-1, KSR-154, KSR-155, RSI-SO-1 | L2 / L3 attempts | FAILED | see `audit/` |
| ITI-1 (G0 → G4 of this improver) | L2 / L3 | EXECUTING (frozen, running from 12:44 UTC 18 Dec) | protected re-check and two blind scorers after lock |

**No existing result establishes improver improvement (L2) or recursive improver improvement (L3).** Solver improvements (L1) exist and are not evidence for either.

## 5. Known limitations of G0 that the next study must face

1. No diagnosis: the improver never uses why something failed.
2. A fixed, small, human-written edit space: 7 of 16 random edits are inert, and the helpful ones are "shrink the search so it finishes within budget", which is a first-order efficiency gain.
3. No experiment selection: every candidate gets the same test, regardless of how informative it is.
4. Self-modification is one noisy judgement of 2 random parameter changes per generation.
5. Invention is composition of existing edits only.
6. Earlier tests found inheritance equal to one-shot (KSR-155).
7. Withdrawn, see `diagnostics/B1_RESULT_AND_CORRECTION.md`: the claim that acceptance is driven by noise. Single-edit effects do replicate at N = 20.

## 6. What G0 is used for next

- **ITI-1** (running) measures whether this G0 can improve itself through G4 at all, under 19 arms.
- **RSI-IMPROVER-001 / GENERATIVE_RSI** gives the improver the missing stages: diagnosis (tested against 0aa395's sealed failure cases), hypothesis generation from diagnoses, experiment selection, calibrated evaluation, failure learning, and self-modification that acts on those stages. It runs G0 → G5 under a promotion gate with rollback, on fresh sealed confirmation tasks per generation. Its preregistration is not written yet. It waits for ITI-1's results and for a feasibility table built from ITI-1's measured compute.
