# Engineering demo (NOT EVIDENCE): what it showed

`demo_G0plus_3gens.json` / `.log`: G0+ → G3 on development tasks, tiny budgets, no controls, **without** the common-instance fix (the run predates it).

- G1: the improver changed itself once, `X.extra` 0 → 40. That change has no effect while `X.band` = 0, yet it won its judgement.
- G2, G3: no self-changes. Strategy edits accepted in all three generations: 0.

Why an inert change could win: candidate improvers were judged on *different* development instances, a defect inherited from ITI-1's `improve_meta` (recorded in CAIN-42-PROJECT-GENESIS-INFINITY `iti1/KNOWN_DEFECT_META_CRN.md`, 6f45c65, during ITI-1's run and before any result). The fix is `improve_meta2(..., crn=True)`. `tests/test_crn_fix.py` shows that under the fix an inert self-edit ties exactly with the incumbent and is rejected (3/3).

So the demo shows that self-modification *runs* and changes the improver's own components. It also shows that, without the fix, it can accept changes that do nothing. It shows no improvement of any kind.
