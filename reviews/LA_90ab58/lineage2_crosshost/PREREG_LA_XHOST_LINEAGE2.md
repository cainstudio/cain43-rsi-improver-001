# LA-XHOST-L2: cross-host reproduction of RSI-LINEAGE-2 (preregistration)

Written 2026-12-18 on host `vultr` (LAX, 45.76.169.191) BEFORE running run_lineage2.py here.

- **What:** re-execute `run_lineage2.py` from public commit `ce1511fa86cc6875f9497d6d3646a2231f4e8527`
  (cainstudio/cain42-rsi-lineage2-2026-12-15), unmodified, on the LA node (Python 3.14.4, 6 vCPU).
- **Hypothesis H-X1:** the regenerated `LINEAGE2_RESULTS.json` equals the published one after deleting
  every key named `seconds` or `wall_seconds` (at any depth). Comparison: canonical JSON (sorted keys) SHA-256.
- **Secondary H-X2:** `final_outcome` == "C_COMPUTE" and H5, H8 still FAIL.
- **Seeds:** none chosen by LA; the study's own committed seeds are used (this is reproduction, not a new test).
- **Budget/stop:** single run, timeout 1800 s, nice 10, one process. No retries unless the process crashes
  for an environmental reason, which would be reported.
- **Exclusions:** none.
- **Outcome rule:** H-X1 PASS = exact match; otherwise FAIL, and the first differing path is reported.
- **Scope:** this is same-code, different-host computational reproduction. It is NOT an independent
  scientific replication (same code, same author family, same benchmark) and does not change LINEAGE-2's verdict.
