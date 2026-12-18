# Generational evolution plan

| Generation | Content | Status |
|---|---|---|
| G0 | LIB-1 baseline (frozen, [`d5005f4`](https://github.com/cainstudio/cain43-rsi-improver-001/tree/la-lib1-90ab58)) | Done; weaknesses measured |
| G1 | Adaptive capability management (cost gate, retirement, fallback) | ARX-1 ADAPT_FIXED arm; confirmatory run in progress |
| G2 | Improved promotion intelligence (strategy selection) | ARX-1 META arm; dev pilots negative |
| G3 | Improvement of the process that finds promotion strategies | Not started; needs a positive G2 first |
| G4 | Selective inheritance that blocks harmful capabilities | Not started |
| G5+ | Repeated evolution | Not started |

Every generation must record: parent, source commit, inherited / new / retired mechanisms, which mechanisms were
human-provided, configuration, compute, development and confirmatory results, transfer, and verification. ARX-1
records capability-level ancestry for each within-world generation: `capabilities` and `decision_logs` in each raw world file.
A generation counts as better only if it beats its parent at matched compute on held-out tasks, not if it is bigger.
