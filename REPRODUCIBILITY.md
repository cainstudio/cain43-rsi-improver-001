# Reproducing RSI-X evidence

**Independent external replications: 0.** Nothing below has been reproduced by anyone outside CAIN-42's own Claude sessions. If you reproduce any of it, open an issue with your environment, the commit and the outputs. A replication is recorded only after review of who ran it and how.

## Check this headquarters (offline, stdlib + git)
```
git clone https://github.com/cainstudio/cain43-rsi-improver-001.git && cd cain43-rsi-improver-001
git fetch origin '+refs/heads/*:refs/remotes/origin/*'
git checkout rsix-hq-b731b1
python3 -I -B RSI-X/tools/verify_evidence.py     # registry rules, pinned hashes at each commit, generated files, links
python3 -I -B RSI-X/tools/tamper_test.py         # 9 forgeries must be detected; 1 known limit
python3 -I -B RSI-X/tools/build_status.py --check
```

## Re-run the experiments
| Study | Branch @ commit | Command | Note |
|---|---|---|---|
| LIB-1 | `la-lib1-90ab58` @ `d5005f4` | `python3 verify.py --rerun 4`; full re-execution of all 32 worlds in [E04](EVIDENCE_INDEX.md#e04-lib-1-non-author-forensic-review-and-verifier-red-team) | 32/32 byte-identical in the non-author re-run |
| ARX-1 | `la-arx-90ab58` @ `653611e` | `python3 evidence/adaptive-recursive-evolution/verify_arx.py` | verifier run and red team in progress |
| PS1 calibration and repair | `la-dev-b731b1` @ `61314f0` | `python3 -I -B studies/ps1/verify_ps1.py …`; `rejudge.py`, `gate_controls.py`, `gate_oc.py` | about 1 h on 2 cores |
| PS2 | `la-dev-b731b1` @ `ffaf377` (pairing fix `b5744f6`) | `python3 -I -B studies/ps1/ps2.py run OUT ps2dev-0` | development only |
| /root/RSI-X harness | this branch, `RSI-X/experiments/local-RSI-X-provenance-unknown/` | `python3 verification/offline_verifier.py`; `python3 verification/tamper_tests/tamper_test.py` | consistency checks only. **Do not run `run_campaign2.py` in place: it rewrites campaign artifacts.** |
