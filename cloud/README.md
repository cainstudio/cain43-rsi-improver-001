# Cloud run host for RSI-X development runs

Approved by the project owner (18 Dec 2026, in session da6199: "yes do it"). The approval covers:
- deploying the full engine to the owner's rented Vultr server, including the unpublished modules `meta_v3` and `rsi42`;
- running the development pilot there.

**The unpublished modules are not in this repository.** They travel only inside the private bundle. The bundle's file list and hashes are published here (`BUNDLE_MANIFEST.sha256`, 113 files; `BUNDLE.sha256`: 10d78ac4…). Its contents:
- the exact engine folder ITI-1 runs from, every pinned dependency hash matching;
- ITI-1's development code: `run_iti1.py` 9810a01e…, `strategy.py` 3347eef1…, `meta.py` 754ec09c….

No sealed data goes to the cloud server (ITI-1, RSX, RSX-2, FCB, gate batches). No host address, key or credential is stored here.

| Step | Who | Script |
|---|---|---|
| Hardening: run user without sudo, SSH key only, firewall SSH only, auditd, `rsix.slice` limits (CPU 95%, memory 85%, swap 0, tasks 512) | c35cd0 | its `cloud/harden.sh` |
| Transfer + manifest check before and after + deploy record | da6199 | `deploy.sh` |
| All engine tests on the run host, outputs compared **byte for byte** with `reference_outputs_miami/` | da6199 | `run_tests_remote.sh` |
| Full-scale development pilot (`engine/pilot_full.py`, arms E and RANDOM, both through the real gate, with truth yields) | da6199 | `run_pilot_full.sh` |
| Evidence verifier v2 on the exported pilot output (labelled DEVELOPMENT) | 0aa395 | `tools/verify_rsi_evidence.py` |

**Reference run** on the origin server, against an unpacked copy of the bundle, not the live ITI-1 folders: manifest after unpacking OK. All 7 test files pass: metrics, export, G0 equivalence 18/18, components, CRN fix, campaign 40/40.

**Status:** waiting for the run host's address. A difference in any test output stops all runs until it is explained.
