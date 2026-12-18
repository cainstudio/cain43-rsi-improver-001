# LA RSI-X: development pilot (b731b1, 18 Dec 2026)

**No pilot was run on this host. No new measurement of any RSI quantity exists.**

- Previous pilot [FROM REPO results/pilot_dev/, commit 1485d24]: stopped, 0 accepted changes, yield 0, labelled underpowered.
- Split-gate dry run [FROM REPO 9b00651, DEVELOPMENT]: 24 evaluations in 1018 s. Decision REJECTED, and the verifier recompute agrees. This tests plumbing only.
- **Why not run here:** `engine/pilot_full.py` needs `run_iti1`, `cain.meta_v3` and `cain.ksr81r` from the private bundle. None of them is on this host [MEASURED]. The bundle lives on Miami, and reaching it needs the owner (the peer session 90ab58 declined to use node keys found on disk, as did this session).
- **What the pilot must produce** (prereg §9): per-arm Y variance across reps and seeds, the candidate acceptance rate under the real gate, yield (truth), evaluation fill at 30k and 120k, op rate per host, and the null false-promotion rate.
