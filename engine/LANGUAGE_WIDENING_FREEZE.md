# Language widening (G0+): frozen 2026-12-18T13:26:27Z, before any held-out reachability is shared

`engine/strategy_w.py` sha256 **bbe0cf43d9387341d3d0fbf24b831fa255af9ed4615ba3836a4624c14e7cac94** (LANG_VERSION dsl-core-1).

- **What:** one new generator, `dsl`: a generic list-processing core (map, filter, scan, sort, reverse, take/drop, pairwise ops; sum/max/min/len/first/last/count; ten arithmetic maps including mod and div by the task parameter; eight predicates). It searches up to 3 transforms plus a reducer, breadth-first, with observational-equivalence pruning.
- **Why:** development evidence only. 0aa395's probe found 15 of 62 simple targets reachable and 33 distinct behaviours built from about 6 primitives (the representation bottleneck).
- **Guardrails (0aa395):**
  1. The primitive list is generic and pre-stated.
  2. Frozen here, before 0aa395 sends any RSX counts.
  3. Widened **once**. If RSX headroom is still bad, a new sealed set is built; there is no second widening aimed at RSX.
  4. HUMAN_AUTHORED, part of G0+, never credited to self-improvement.
  5. ITI-1's language (`strategy.py`) is untouched; with no `dsl` phase, `strategy_w.invent` calls `strategy.invent` unchanged.
- **Same success gates** as the engine (train → val + boundary → behavioural non-triviality and V0 closure → test), with the same op charges.
- **Smoke check (development tasks):** seq_prefix_sum and seq_running_max solved by the dsl generator alone; seq_scan_xor not reachable (XOR is not in the core).
- **Development-pool reach, old v widened:** `engine/reach_dev_w.py`; results to follow in `engine/reach_dev/`.
