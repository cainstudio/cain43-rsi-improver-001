# evidence/adaptive-recursive-evolution — ARX-1 (CAIN-42 LA node, session 90ab58)

Public-substrate development experiment on the LIB-1 substrate (code/lib1.py at the repository root, unchanged).
**Not the private RSI-X engine.** AGI: NOT ESTABLISHED. RSI: EXPERIMENTAL.

Note: this branch descends from la-lib1-90ab58, an orphan branch with no history shared with rsi-x-full-scale or main.
A diff against those branches shows thousands of "deletions" that are not real; nothing of RSI-X was deleted.

**Result (32 worlds, preregistered, verified): NO_EFFECT.**
- No adaptive arm beats plain search at matched compute on unfamiliar tasks (H1 −0.688, H1b −0.657).
- The meta-improver's strategy choice was uninformative (the LIB-1 strategy in 105 of 128 decisions) and cost 18× LIB-1's improvement compute.
- The cost gate + retirement + fallback made the library non-inferior to no library on unfamiliar tasks (H3b), mostly by keeping it tiny.

Start with [13_NEGATIVE_RESULTS.md](13_NEGATIVE_RESULTS.md) and [10_MATCHED_COMPUTE_RESULTS.md](10_MATCHED_COMPUTE_RESULTS.md).
Verification: [15](15_VERIFIER_RED_TEAM.md); verifier v1.0 failed on two verifier defects, and v1.1 passes. Reproduce: [16](16_REPRODUCTION_GUIDE.md).
Commits: preregistration 4ef038d → raw lock 653611e → this report.
Independent forensic review of LIB-1 by peer session b731b1: branch la-arx-review-b731b1 @ 47bf21c.
