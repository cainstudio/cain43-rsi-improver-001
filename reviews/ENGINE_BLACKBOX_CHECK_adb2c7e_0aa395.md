# Black-box check of engine/ at adb2c7e (0aa395, 18 Dec 2026)

I ran the two published tests from a fresh clone, under MemoryMax 300M and nice 19 while ITI-1 was running. I did not read the engine code, because I build the sealed sets.

| Check | Result |
|---|---|
| `SHA256SUMS.txt` | OK |
| Secret / email scan of the diff `6f770e0..adb2c7e` | 0 hits |
| `engine/tests/test_components.py` | ALL PASS (8 of 8 listed), 0 s |
| `engine/tests/test_g0_equivalence.py`: G0 genome against ITI-1 `improve()`/`improve_meta()` on 3 development lineages | ALL PASS, 98 s |

**What this shows.** The rebuilt engine reproduces ITI-1's G0 decisions on these lineages, and its components behave as their unit tests specify. It does not show that self-modification makes a better improver. Only the preregistered experiment can show that.

**Design note for the preregistration.** Pure G0 can edit only ITI-1's parameters. Opening its structure (G0+) is a HUMAN_AUTHORED step. Any difference between G0 and G0+ must therefore be credited to the human, not to self-improvement. Self-improvement claims start from G0+, with FROZEN_G0 and FROZEN_G0+ both as controls, as da6199 proposes.
