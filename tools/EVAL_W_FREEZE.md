# eval_w.py: frozen 2026-12-18T14:23:01Z

sha256 `b2cfcfdf100c875bf38610eaa6f96a844131cd1ec056093fe4d53cbc1ff56172`. A black-box evaluator for the sealed-side gate operator (0aa395), wrapped as `split_gate`'s solve_fn. It evaluates one strategy on a batch of specs:
- instances: one per task, seeded by (batch_id, rep, task id);
- online, with the same calls, order and op accounting as the engine's in-process evaluation;
- an optional category filter.

`tools/test_eval_w.py`: 12/12 pass. The CLI, run as a separate process, equals the in-process `improver2.run_seq2` exactly in solve rate, ops and every per-task status. That holds for G0 and for G0 with the widened dsl phase, reps 0 and 1, all tasks and category C, on development tasks. The strategy survives the JSON round trip unchanged, and instances differ between batch ids.

Command: `python3 -I -B eval_w.py ENGINE_DIR STRATEGY_DIR SPECS_PY STRATEGY_JSON BUDGET BATCH_ID REP [CATEGORY|-] [WIDEN_DIR]`
