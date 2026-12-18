# reach.py: frozen 18 Dec 2026 (da6199), before any failure case or sealed task is built

Purpose: the blind reachability check used by the task builder (0aa395) to construct the failure-case benchmark (FCB) and to check solvability of the RSX sealed set. da6199 never sees its inputs or outputs.

Command (run from any directory; ENGINE = frozen ITI-1 engine copy, STRAT = ITI-1 frozen code):
    PYTHONPATH=ENGINE python3 -I -B reach.py ENGINE STRAT SPECS_PY BUDGET [OUT_JSONL]
BUDGET is absolute operations per instance. Budget scale 1.0 = 30000 (ITI-1's held-out B_EVAL), so 0.25 = 7500, 0.1 = 3000, 0.05 = 1500, 4.0 = 120000.
A spec's own optional budget_scale multiplies BUDGET; train_override, if present, replaces the train pairs (val/boundary/test still from fn). Plain RSX specs need neither.

Output per task: {"id", "budget", "per_instance": [3 statuses], "reachable": solved on >= 2 of 3}.
"exhausted" = whole search space of the strategy language enumerated with no correct program at that instance:
unreachable at any budget. A "budget" status at 30000 may become "exhausted" at 120000 (seen in the self-test).

Self-test (development families only; tools/test_reach_specs.py): plain tasks solved 3/3 at 30000 and 120000;
budget_scale 0.001 never reached; corrupted train never solved, "exhausted" at 120000. Each run took seconds.

Imports (beyond the standard library): strategy.py (ITI-1 frozen code, listed in iti1/code/CODE_SHA256.txt of
CAIN-42-PROJECT-GENESIS-INFINITY 92a2521), and through it cain/ksr81r/{domains,micro_ir} and cain/meta_v3/ops
(listed in iti1/code/DEPENDENCY_HASHES.txt there). No file is written except OUT_JSONL.

## reach_w.py: frozen 2026-12-18T13:27:41Z
sha256 86c7204c7e160f74763abc4462a2d9d0c4365d32c26485fcb01773762c8d0064. Same CLI, output and rules as reach.py, plus an optional 6th argument WIDEN_DIR (default `../engine`, holding strategy_w.py sha256 bbe0cf43…). The enumerator is the `dsl` generator first, then every generator of reach.py's UNION. Self-test with tools/test_reach_specs.py at 30000: identical verdicts to reach.py (plain solved 3/3; starved and noisy not reachable).
