# RSI baseline evidence audit (RSI-IMPROVER-SELF-001, step 1)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · SECOND-ORDER RSI: NOT ESTABLISHED · MULTI-GENERATIONAL COMPOUNDING: NOT ESTABLISHED · LEVEL E: NOT ESTABLISHED · INDEPENDENT SCIENTIFIC REPLICATION OF RSI: NOT OBTAINED**

Outside checks so far: **Darla Brown**, a signed, self-declared independent reproduction of the frozen KSR-81R *engine* (14/14 primary and 2/2 structural results; attestation 11/11; Zenodo 10.5281/zenodo.25246277). It re-ran the engine; it is not a new test of the RSI hypothesis. **Amanda**, a signed, paid offline review of published files: a review, not a rerun. Everything else below is an **internal study** by AI agent sessions on one server.

Written by session da6199 on 18 Dec 2026 (UTC). Source snapshot: `cainstudio/cain42-rsi-evidence-atlas` at `9fe79c7` (cloned 11:50 UTC), its `research/` folders and `research/RSI_EVIDENCE_REGISTER.md` (rows checked against their sources on 17 Dec), plus the ITI-1 working folder. Where this audit and an older summary disagree, the lower credit applies.

**Method and its limits.** For KSR-151…167, IMPROVER-2 and GENESIS I read the study reports and result files in the atlas copy. For KSR-81R, HDA-1, Stream V2, RSI-SO-1, IMPROVER-1, SELFMOD-1 and INF-1 I used the register rows, which cite exact commits and were re-checked by verifiers on 17 Dec. **KSR-74…80 exist only as census rows** (`CLAIMS_LEDGER.json`); I did not re-open their primary bundles, so they are marked "census only". No experiment was re-executed for this audit.

## 1. Classification used

REPRODUCED PERFORMANCE IMPROVEMENT · PARTIAL MECHANISM SUPPORT · PRIMITIVE REUSE · STRUCTURAL ABSTRACTION · COMPOSITIONAL SEARCH · AUTONOMOUS INVENTION · IMPROVER SELF-IMPROVEMENT · SECOND-ORDER RSI · MULTI-GENERATIONAL COMPOUNDING · FAILED · INCONCLUSIVE · NOT TESTED. A result gets the highest class its evidence fully supports, never a higher one.

## 2. Result-by-result audit

Columns: hypothesis · mechanism · conditions · arms · seeds/tasks · budget · effect (CI) · prereg · reproduced · independently replicated · establishes · does not establish · **class**.

### KSR-74 … KSR-80 (census only)
Census rows: KSR-76 "recursive improvement breakthrough" INCONCLUSIVE; KSR-77 meta-improver evolution FAILED (own verdict NULL); KSR-79 meta-program transfer INCONCLUSIVE; KSR-81 (pre-correction) INCONCLUSIVE; folder rows ksr74 INCONCLUSIVE, ksr78 and ksr80_portfolio "supporting mechanism", ksr80/ksr80_confirm untested or blocked. All are marked preregistered in the census. **Class: INCONCLUSIVE / FAILED as listed; primary artifacts not re-read here.**

### KSR-81R (confirmatory engine, second-order claim)
- Hypothesis: recursive (meta-improving) arm beats non-recursive arms by ≥ 0.05 solve at equal compute.
- Mechanism: meta-improvement over a library of inventions; frozen engine, preregistered checker; Micro-IR domains.
- Defect found 15 Dec: control arms P7/P8/P13 reset their library each generation. Correction KSR-143R: library kept, 40 fresh seeds, 1.001× compute.
- Effect: **+0.0433 (95% CI +0.0208 to +0.0659), below the preregistered 0.05 bar.**
- Preregistered: yes. Reproduced: engine re-run by Darla Brown (signed, self-declared independent), all checks match. Independent scientific replication: no.
- Establishes: the frozen engine and checker give the published numbers on another machine; a small positive lead that is below the study's own bar.
- Does not establish: a second-order gain at equal compute.
- **Class: REPRODUCED (engine) · second-order claim FAILED against its own threshold (SUPERSEDED → NOT ESTABLISHED).**

### HDA-1 (AI-designed search v human design)
- Hypothesis: AI_SG − HUMAN ≥ +0.05, 0 false positives. Frozen 8 files (RFC 3161), paired drand seeds, MULT 3/6/12.
- Effect: MULT=6 +0.0756 (CI +0.0634 to +0.0878, salt A), +0.0589 (+0.0459 to +0.0718, salt B), at **1.87–1.88× the human's ops**; 20-seed re-confirmation +0.0783 at 1.836×; MULT=3 +0.0317 (below SESOI) at 1.339×.
- Shapley: gain comes from human-designed components (fail-fast screening +0.106, diagnostic prior +0.040).
- Reproduced: offline verifier 17/17 PASS on a fresh clone (statistics, not re-execution). Independent: no.
- Establishes: a search configuration that wins by spending ~1.9× compute. Does not establish: an efficiency gain, self-generated design, or anything second-order.
- **Class: PARTIAL MECHANISM SUPPORT (not RSI).**

### Stream V2
- Hypothesis: STREAM_V2_FULL_M3 − HUMAN_M3 ≥ +0.05 at ops ratio ≤ 1.0, 0 FP; 30 untouched confirmatory seeds.
- Effect: **+0.1500 (CI +0.1307 to +0.1693)** at **0.6728×** ops, 30/0 wins; invention ablation +0.0967 (+0.0852 to +0.1082); unseen `dynamic` domain +0.1400.
- Reproduced: internal re-execution 17 Dec, 90/90 rows identical. Independent: no.
- Establishes: a better *fixed* search procedure, at lower compute, on held-out seeds.
- Does not establish: held-out *task families* (same KSR-81R families used in design), that the system designed it, any improver-level or second-order effect.
- **Class: REPRODUCED PERFORMANCE IMPROVEMENT (first-order, seed-level held-out only).**

### RSI-SO-1 (second-order test inside the HDA-1 package)
- Hypothesis: SECOND_ORDER_RSI arm beats first-order static meta. Human-defined spaces M and P. 20 drand seeds, 4 generations, 7 controls.
- Effect: second- v first-order **+0.0200 (CI −0.0248 to +0.0648)**, 7 wins/7 losses; v frozen M0 +0.0250 (−0.0173 to +0.0673); **transfer v frozen M0 −0.1100 (significantly worse)**; generation steps −0.022, +0.022, +0.050, none significant.
- Preregistered: yes. Reproduced: offline verifier PASS. Independent: no.
- **Class: FAILED (second-order and compounding NOT ESTABLISHED); negative transfer.** The package's own "PARTIALLY_SUPPORTED" label is not used because the primary contrast is null.

### IMPROVER-1
- Self-edited improver (8 rounds) v original. S1 solver gain **+4.36 points (3.23 to 5.46)**; sealed kinds +4.15. P1 "better at making improvers" +0.9992 (0.27 to 1.70), mark 1.0 **not met**. P2 "self-editing was the cause" −0.69 (−1.56 to 0.17): the original improver making the same edits did as well.
- **Class: PARTIAL MECHANISM SUPPORT** (a better improver of solvers; not self-caused; no second order).

### IMPROVER-2
- Preregistered; fresh seeds. Self-directed meta produced **no policy change and no gain** over matched non-self controls; successors collapsed to baseline I0; G2/G3 identical to G1.
- **Class: FAILED** (atlas v1.3.4 reclassified it from untested to failed).

### SELFMOD-1 (improver rewrites its own search code)
- 20 seeds × 8 arms × 18 held-out tasks. SELF_MOD − FROZEN **+0.025 (95% lower bound −0.069, p ≈ 0.44)**; null against every control; HAND 0.20 beat SELF_MOD 0.167. Machinery curve 2→5→6→6 (plateau).
- Provenance problems: package written and run by an outside agent (opencode); sealed set declared used; protected re-check not run.
- **Class: FAILED** (first-order self-modification NOT ESTABLISHED).

### GENESIS-INF-1 (learned search-order prior)
- G1 − G0 +0.0636 (lower bound 0.000, p 0.353); G2 − shuffled −0.0045; shuffled prior = G1 on every family. Three internal scorers agree.
- **Class: FAILED** (the "improver" was a search order; a shuffled one did as well).

### KSR-151 (statistical foundation)
- Simulation study of upper-bound estimators (i.i.d. Clopper–Pearson, ICC floor, Bayesian priors) under clustering. Not an RSI experiment.
- **Class: NOT TESTED (method study).**

### KSR-152 (first-order self-improvement benchmark)
- Accept a strategy change only if held-out solve exceeds G0 by > 0.02. One family (symbolic op chains), frozen seed 20261217, 40 train + 40 held tasks, budget 700.
- Effect: accepted M1 (frequency-first) **+0.054 (normal-approx SE ≈ 0.029, z ≈ 1.9)**; a plain 2× search budget gave more than that.
- Prereg: no (exploratory). Reproduced: no record. **Class: INCONCLUSIVE** (marginal, single seed, beaten by extra search).

### KSR-153 (invention engine)
- Discover a composite primitive from unsolved examples. Held-out solve 0.625 → 1.000; a wrong primitive and a shuffled one leave 0.625.
- Single family, single seed, exploratory. The "invented" primitive is a composition of existing ones.
- **Class: COMPOSITIONAL SEARCH (exploratory).** Not AUTONOMOUS INVENTION.

### KSR-154 (second-order, 7 arms)
- Arms: FROZEN, SELF_MODIFIED, ORIGINAL_EQ_EDITS, RANDOM_MOD, EXTRA_SEARCH, BEST_STATIC, SHUFFLED. Seed 20261217, synthetic held-out split (the sealed set was **not** used).
- Effect: FROZEN 0.3153, SELF_MODIFIED 0.4083 = ORIGINAL_EQ_EDITS = BEST_STATIC; shuffled exceeded them.
- **Class: FAILED** (the gain is first-order config choice; self-modification adds nothing over equal edits).

### KSR-155 (multi-generation G0–G4)
- Seed 20261217, 100 held tasks, solver budget 800. Recursive G4 − G0 **+0.0709**; **recursive G4 − ONE_SHOT = 0.0000** at equal total data; non-monotonic (G2 0.5108 → G3 0.4917).
- Cause (KSR-162): inheritance passes a commutative frequency count, so order and recursion cannot matter.
- **Class: FAILED (compounding).** The G0→G4 solver gain is explained by accumulated data.

### KSR-156, KSR-157, KSR-158, KSR-160
- 20–73-line design or integration notes (transfer/inheritance plan, research-cycle plan, release candidate, data contract). KSR-160 states that its G0–G4 experiment is "PLANNED (not executed)".
- **Class: NOT TESTED.**

### KSR-161 (causal synthesis of 151–160)
- Finds: KSR-152 marginal; KSR-153 composite rediscovery; KSR-154 self-modified = equal edits = best static; KSR-155 = one-shot. "No improver-level metric" improved.
- **Class: FAILED for improver improvement, second-order RSI and compounding** (synthesis, not a new experiment).

### KSR-162 (second-order architectures)
- Diagnoses why: commutative inheritance; "improve the improver" undefined in these worlds. No genuine second-order improvement; compounding +0.0000.
- **Class: FAILED (diagnostic).**

### KSR-163 (meta-improver / selector)
- LEVEL1 flat 0.4444, positional 0.2778, co-occurrence 0.2778; LEVEL2 learned selector 0.4444 = best LEVEL1. The selector converged to "flat always wins".
- The report concludes there is **no improver headroom** in these worlds.
- The mandate's phrase "constant-expression degeneration" is **not found** in the atlas copy of KSR-163 or KSR-164; it could not be verified here.
- **Class: FAILED (no second-order advantage; no headroom).**

### KSR-164 (external reality test + open-ended)
- External harness on real Python code: baseline 3 passed → injected bug detected → **reference patch** applied → 3 passed. The fix was the reference patch, not CAIN's: the solver "cannot generate or edit real Python source".
- Open-ended: invariant conclusion across KSR-154/155/162/163/164: nothing for second order to improve.
- **Class: NOT TESTED** (for CAIN solving external tasks); harness ENGINEERING only.

### KSR-165 (CAIN-43 synthesis)
- Program synthesis over a DSL with human-specified primitives; `fib_list` is solved via `unfold(c0, c1, n)`, a **human-provided** general recurrence.
- **Class: COMPOSITIONAL SEARCH**; the key primitive is human-authored. Not invention.

### KSR-166 (library learning)
- Reuses solved training subtrees as zero-argument library entries. Reduced minimum synthesis size on 2 of 3 held-out tasks.
- **Class: STRUCTURAL ABSTRACTION / PRIMITIVE REUSE (solver level, Level 0).**

### KSR-167 (primitive invention)
- Enumerates 89 unary compositions; keeps 6 with positive utility (e.g. `tail(sorted(x))`, `sub(len(x),1)`). Held-out min size: BASELINE 6/4/5/4, LIBRARY 4/4/4/4, INVENTION 4/4/5/4: **no better than library reuse**. One "solve" matched by behavioural dedup was flagged as a benchmark weakness.
- `NEW_COMPUTATIONAL_PRIMITIVE`: NOT supported (own report).
- **Class: COMPOSITIONAL SEARCH.** No KSR-168 evidence exists anywhere (checked by 0aa395, 18 Dec 11:40).

### CAIN-43 Genesis (`research/GENESIS`)
- An execution log and a gap analysis; no controlled higher-level result. **Class: NOT TESTED** for improver improvement.

### ITI-1 (in progress, the vehicle for RSI-IMPROVER-SELF-001)
- Preregistration v3 drafted, not frozen; development pilot only (§9 of its plan). In the pilot the recursive arm accepted 1 of 69 proposed strategy edits. **Class: NOT TESTED** (no held-out result exists).

## 3. Strongest supported mechanisms

1. **Better fixed search procedures, at lower compute** (Stream V2: +0.15 at 0.67× ops, re-executed 90/90). First-order, seed-level held-out only.
2. **Solver improvement from accumulated data or a learned prior** (KSR-155 G0→G4 +0.071; IMPROVER-1 S1/S2 about +4 points; SEQREC-1, CIE-1 in the atlas). In every matched test, it is matched by one-shot use of the same data.
3. **Composition and reuse of existing primitives** (KSR-153, 166, 167) reduces search size on held-out tasks in one family.

## 4. Strongest negative findings

1. **Self-modification adds nothing over the same edits made by the unmodified improver** (KSR-154; IMPROVER-1 P2; IMPROVER-2).
2. **Recursion = one-shot at equal data** (KSR-155 +0.0000), and the reason is structural: commutative inheritance (KSR-162).
3. **Second-order contrasts are null wherever tested** (RSI-SO-1 +0.020, CI crossing zero; KSR-81R corrected +0.0433 below its bar; KSR-163 selector = best static; SELFMOD-1 +0.025, lower bound −0.069).
4. **Shuffled or random controls often match the "learned" arm** (INF-1 shuffled = G1; KSR-154 shuffled exceeded self-modified).
5. **Negative transfer** of the second-order arm to new domains (RSI-SO-1 −0.110).
6. **Hand-written improvements beat self-written ones** (SELFMOD-1 HAND 0.20 > SELF_MOD 0.167).
7. **No capability on external tasks** (KSR-164: the solver cannot edit real code).

## 5. The unresolved scientific bottlenecks

1. **No improver headroom in the task worlds.** When one flat strategy is near-optimal (KSR-163), no improvement of the improver can show up. An improver test needs worlds where the best strategy differs across families and has to be found.
2. **Selection rewards solver skill, not improver skill.** IMPROVER-1 data: selection is on solver gain, which correlates only about +0.3 with improver skill (exploratory reanalysis, 17 Dec).
3. **Acceptance tests are too noisy to accept true small gains.** ITI-1's pilot accepted 1 of 69 edits at 8 instances per split; KSR-152's +0.054 had z ≈ 1.9 on 480 outcomes.
4. **Inheritance that cannot carry order-dependent information** (commutative counts) makes compounding impossible by construction.
5. **All edit spaces are human-written.** No study has an improver that writes new generator or operator code that a composition test cannot reduce to existing pieces.
6. **Single-seed, unpreregistered exploratory runs** (KSR-152…155) are the basis of several summary claims.
7. **Same-family held-out data** (Stream V2, HDA-1): seed-level held-out evidence is presented as generalization.
8. **No unaffiliated replication of any RSI hypothesis.**

## 6. Consequence for RSI-IMPROVER-SELF-001

ITI-1 is the right first test because it targets bottlenecks 2 and 3 (M edits its own proposal, acceptance and invention rules, and M′ is judged by what `improve(S, M′)` produces) and has the controls of §4 of the mandate (frozen, random modification, shuffled, extra search, prior only, hand-designed, ablations, swap tests) on a sealed set of 25 tasks in 6 families. It does **not** address bottleneck 1 (headroom) or 5 (human-written edit space); those are stated limits, not things the study can fix after freezing.
