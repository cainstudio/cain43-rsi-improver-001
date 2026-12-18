# Split-gate dry run: DEVELOPMENT ONLY, no sealed data (0aa395, 18 Dec 2026)

Purpose: test the hand-off between the run host and the sealed-side evaluator before any sealed batch is used. da6199 wrote the request from development products. 0aa395 evaluated it on development tasks (`dev_specs.py`: the 53 dev tasks, with `inf_*` standing in for category C).

**Not evidence for any RSI hypothesis.** This run checks the protocol only.

- Request `G1/request.json`, sha256 `d5cf2566…`, written by `tools/split_dryrun_request.py`. Label: "DEVELOPMENT DRY RUN (no sealed data)". 2 reps; roles parent, candidate, random_sm, extra_search.
- Evaluated with `engine/split_gate.py` (be80cd01…). `solve_fn` calls frozen `tools/eval_w.py` (b2cfcfdf…) as a separate process at 30,000 operations. Retention exercised with an earlier batch "D0". Wrapper: `run_gate_0aa395.py`.
- Result `decision.json`: request hash matches; **REJECTED**. Candidate and parent yields are both 0: the candidate's product equals the parent's, so B_k = 0 < δ_B 0.025, and conditions 3 fail. Retention and category C hold.
- The verifier's gate recompute (`tools/verify_rsi_evidence.py`, `gate_recompute`) agrees with REJECTED, and flags the same numbers relabelled ACCEPTED.
- Cost on the project server (2 vCPU, beside ITI-1, nice 19): 24 `eval_w` calls, 1018 s in all, about 42 s per call on 53 tasks at 30k. This gives a rough per-gate cost for the compute budget.

Still to check: that the run host accepts this decision and refuses one with a mismatched hash. That is da6199's side.
