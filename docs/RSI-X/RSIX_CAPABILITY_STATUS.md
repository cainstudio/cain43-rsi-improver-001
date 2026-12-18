# RSI-X capability status (18 December 2026)

Statuses: IMPLEMENTED · EXPERIMENTAL · UNDER DEVELOPMENT · NOT IMPLEMENTED · NOT ESTABLISHED.
**Implementation status is not scientific validation.** Scope: LA public-substrate studies unless stated otherwise.
Machine-readable: [RSIX_STATUS.json](RSIX_STATUS.json).

### 1 DISCOVER
- **Implementation:** IMPLEMENTED. LIB-1 builds shortcuts by compressing its own solved programs ([lib1.py](https://github.com/cainstudio/cain43-rsi-improver-001/tree/la-lib1-90ab58/code/lib1.py)).
- **Evidence:** EXPERIMENTAL. +0.23 vs random library, +0.17 vs re-invention ([analysis](https://github.com/cainstudio/cain43-rsi-improver-001/tree/la-lib1-90ab58/confirm/ANALYSIS.json)), and 32/32 lineages re-ran identically ([review](https://github.com/cainstudio/cain43-rsi-improver-001/tree/la-arx-review-b731b1/evidence/adaptive-recursive-evolution)).
- **Negative evidence:** no advantage over plain search at equal compute (−0.02 [−0.09, +0.06]). New shortcuts fall from 2.3 to 0.5 per generation.
- **Limits:** a small synthetic list DSL; candidates are only 2–3-step sub-chains.
- **Next:** discovery that is judged at matched compute (ARX-1 cost gate).

### 2 EVALUATE
- **Implementation:** IMPLEMENTED. The LIB-1 gate; ARX-1 adds a cost-aware gate.
- **Evidence:** the LIB-1 gate rejected 9/210 candidates, and 59% of the retained shortcuts had zero measured gain ([review](https://github.com/cainstudio/cain43-rsi-improver-001/tree/la-arx-review-b731b1/evidence/adaptive-recursive-evolution)).
- **Negative evidence:** the gate ignored compute cost and unfamiliar tasks.
- **Next:** ARX-1 tests the cost gate (H2b/H3b) ([preregistration](https://github.com/cainstudio/cain43-rsi-improver-001/tree/la-arx-90ab58/evidence/adaptive-recursive-evolution/PREREGISTRATION.md)).

### 3 SELECT
- **Implementation:** UNDER DEVELOPMENT. ARX-1 has leave-one-out retirement and fallback-first activation. Task-aware routing is planned.
- **Evidence:** NOT ESTABLISHED. LIB-1 applied every shortcut to every task.
- **Next:** ARX-1 confirmatory results, then task-aware routing.

### 4 IMPROVE THE IMPROVER
- **Implementation:** EXPERIMENTAL. ARX-1's META selects its own improvement strategy each generation from a human-designed menu ([arx.py](https://github.com/cainstudio/cain43-rsi-improver-001/tree/la-arx-90ab58/evidence/adaptive-recursive-evolution/code/arx.py)). PS1's meta-improver reweights its own hypotheses (session b731b1).
- **Evidence:** NOT ESTABLISHED at matched compute.
  - ARX-1 dev pilots (8 dev worlds, **dev only**, raw in [dev/](https://github.com/cainstudio/cain43-rsi-improver-001/tree/la-arx-90ab58/evidence/adaptive-recursive-evolution/dev)): META used about 2.0–2.6M ops per world vs about 0.13M for LIB-1 (≈20×), and fell far short of matched plain search on unfamiliar tasks (−0.69 to −0.73). The lighter META_LITE also failed (−0.68).
  - PS1 calibration ([record](https://github.com/cainstudio/cain43-rsi-improver-001/tree/83f9d06/studies/ps1/calibration), development finding, n=2): 0 of 18 gated decisions accepted; the inner judge accepted 11 of 48 candidates and none passed the outer gate. Cause not yet separated: a winner's curse on the judge's small sample (12 instances, 1 seed) or a mismatch between judge and gate settings. An earlier explanation, that the judge rewards accepting edits, was retracted by its author at 83f9d06.
- **Scope note:** [LSD-ENGINE](https://github.com/cainstudio/cain42-lsd-large-scale-discovery) reports L2/L3 PARTIAL under its own controls. Those controls are not matched to plain search the same way, so this page neither repeats nor contradicts that claim.

### 5 INHERIT
- **Implementation:** IMPLEMENTED. Generational library (LIB-1); capability registry with provenance (ARX-1).
- **Evidence:** inheritance is causal (+0.17 vs re-invention).
- **Negative evidence:** the advantage over plain search shrinks across generations (−0.06 [−0.10, −0.02]).
- **Next:** selective inheritance that is judged at matched compute.

### 6 REPEAT AND COMPOUND
- **Implementation:** NOT IMPLEMENTED as a validated mechanism.
- **Evidence:** NOT ESTABLISHED. LIB-1's measurements point the other way.
- **Next:** only after capabilities 2–4 pass matched-compute tests.
