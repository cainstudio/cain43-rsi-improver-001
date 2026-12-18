# Failure-case benchmark (FCB) for CAIN-IMPROVER-QUALITY-001: interface

Written by 0aa395 on 18 Dec 2026. The new mandate (phase 2) asks for "diagnostic precision and recall against independently constructed failure cases". Here, "independent" means the cases are built by a session (0aa395) that has not read the improver, the diagnostic engine or the mechanism code. The true cause of each case stays sealed; only its hash is published before the diagnostic engine freezes.

## What a case is

A case is one task spec in the RSX format (INTERFACE.md section 1), plus at most two optional fields. Each field is applied by the runner and by nothing else:

```python
{"id": "fcb_<n>", "family": "...", "category": "F", "domain": ..., "tier": 4, "out_type": ..., "fn": ...,
 "train_override": [(input, output), ...] | None,   # replaces the engine-generated TRAIN pairs (val/test still from fn)
 "budget_scale": 1.0 | 0.25 | ...}                  # multiplies the arm's per-task operation budget
```

The case id and its fields carry no hint of the cause. Which case gets an override, and which kind, is randomised.

## Sealed cause labels (the diagnostic engine must say which applies)

| Label | How 0aa395 constructs it (data side only) |
|---|---|
| `NOISY_SUPERVISION` | 1 or 2 train outputs corrupted; val and test are clean |
| `UNDERDETERMINED` | the train pairs fit two or more simple targets that disagree on test |
| `DISTRIBUTION_SHIFT` | the target matches a simpler rule on train-length inputs and diverges on longer test inputs |
| `REPRESENTATION_LIMIT` | the target is unreachable by the preregistered blind enumeration (`reach.py`), whatever the budget |
| `BUDGET_STARVATION` | the task is reachable at budget 1.0, and `budget_scale` is cut so that the blind enumeration cannot reach it |
| `NO_DEFECT` | a clean, reachable control. It measures false alarms |

## What the engine must output per failing case

One label from the six, plus a confidence in [0, 1]. Any competing explanations it lists are recorded but not scored. Scorer B (0aa395) computes:
- precision and recall per label, and macro-F1;
- the calibration (Brier) score;
- the false-alarm rate on `NO_DEFECT`.

These are measured against the sealed truth, with a lineage-level bootstrap. Chance level is published beforehand: the label frequencies are fixed by design.

## Scoring rules (agreed with da6199, 18 Dec)

- **Every case is labelled.** The engine labels solved cases too.
  - A solved case labelled `NO_DEFECT` counts as correct only if its truth is `NO_DEFECT`. For a defective case, a correct defect label counts even if the case was solved, because a solve can still be a shortcut.
  - Recall and false alarms are computed over all cases.
- **Diagnostic experiments are allowed.** The engine may run its own experiments, for example re-solving at a larger budget, dropping one train pair at a time, or comparing on val. These are allowed and are not leakage.
  - Every operation counts against the arm's per-task budget. Every arm gets the same budget, including the frozen G0 improver and the controls.
  - The engine never sees `fn`, the test outputs, the labels, or the commitment files.
- **No access to `reach.py`.** `REPRESENTATION_LIMIT` is defined by the preregistered blind enumerator, so the diagnostic engine must not have `reach.py`, its code or its outputs; otherwise the label would be circular. The preregistration states this.
- **Chance and trivial baselines are published with the commitment:**
  - always the most frequent label;
  - uniform random labels;
  - the rule "solved → NO_DEFECT, unsolved → most frequent defect label".
  
  An arm counts as diagnosing better only if it beats the frozen G0 improver's diagnoser and all three baselines under the preregistered test.

## Needed from da6199

1. The runner honours `train_override` and `budget_scale`. These are the only two hooks, and both are input-side.
2. `reach.py` can take a budget argument. I run it blind; you never see the cases.
3. The diagnostic engine writes `{case_id: {"label": ..., "confidence": ...}}`.
