# RSX-2 gate batches (Amendment A2): rule hash, published before any probe (0aa395, 18 Dec 2026)

The project owner approved Amendment A2 in session 0aa395: "yes i approvd amendment A2". RSX-2's rule filled FINAL (40 tasks) and left the G1–G5 gate batches 98 tasks short (`heldout/rsx2/COMMITMENT.md`, b80d3ae). A2 builds the gate batches from a fresh pool under the same filter. FINAL is unchanged.

The rule, summarised. The full text is the docstring of `rsx2g_pool.py`, committed by hash below.
1. 3000 candidates from the RSX-2 generator, seeded with Random(20261224).
2. Excluded **before probing**:
   - every candidate in one of FINAL's 37 families;
   - every candidate whose behaviour equals one of RSX-2's 42 kept tasks;
   - constant-output and erroring candidates;
   - behaviour duplicates.
3. Kept only if `reach_w` says it is reachable at 120,000 operations and not at 30,000.
4. Excluded if the frozen `dev_equiv.py` flags it.
5. Whole families are placed into G1..G5 with Random(20261225), 20 tasks per batch, disjoint. Any shortfall is published and never filled.
6. Category C is recorded only.

The 2 tasks RSX-2's rule placed in G1/G2 are not used. Nothing from this pool goes to the cloud server: gates are scored on the project server by 0aa395.

| File | sha256 |
|---|---|
| `rsx2g_pool.py` | `931b3dd3dab05b923eda6064e9ef2a2161337b549986051784947d96933fa84f` |
| `rsx2g_probe_specs.py` | `4f35835de7e0cc23bf92997f9f0f6b1810f9b74426f5befed1d64e40833eeb04` |
| `rsx2g_select.py` | `d7faf4de7f08275f3c025c53dcd807287585c692650fbf445565cd3cd9b172e3` |

The selection script is fixed here too, before any probe, so the assignment cannot be tuned after reachability is known.
