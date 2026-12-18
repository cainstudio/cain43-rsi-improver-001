# LA-XHOST-L2: RSI-LINEAGE-2 re-executed on the LA node (also: RSI_X_VERIFICATION_REPORT, RSI_X_NEXT_EXPERIMENT_PREREGISTRATION)

Session 90ab58 · 2026-12-18. Evidence: `20_experiments/lineage2_crosshost/`.

## What and why
RSI-X proper cannot run on LA (the private bundle is missing). The cheapest useful experiment LA *could* run was a cross-host reproduction of the newest completed confirmatory study whose code is fully public: **RSI-LINEAGE-2**, public commit `ce1511fa86cc6875f9497d6d3646a2231f4e8527`, unmodified.

## Preregistration
`PREREG_LA_XHOST_LINEAGE2.md`, sha256 **`d5857bfb6bd8ba5b65c942719fde69aef3aa0fb975f1924e9a621486f8cc98bf`**, frozen 2026-12-18T20:56:16Z, before the run. It has a local timestamp only (no RFC-3161: no TSA call was made from this host). The file was made read-only.
- H-X1: regenerated `LINEAGE2_RESULTS.json` = published, after removing keys `seconds` / `wall_seconds`.
- H-X2: final outcome still `C_COMPUTE`.

## Steps and measurements
| Step | Result |
|---|---|
| Repo manifest `MANIFEST.sha256` + `SHA256SUMS.txt` | OK |
| Published offline verifier `verify_lineage2_offline.py` on LA | **VERIFY: PASS (0 errors)**, 84 s |
| Re-run `run_lineage2.py` (nice 10, 1 process) | rc 0, 86.1 CPU-s, wall 1:26, max RSS 34 MB |
| **H-X1 (preregistered)** | **FAIL.** First difference at `/phase_log[0]/t`: a timestamp field (`2026-12-15T00:14:18Z` vs `2026-12-18T20:56:28Z`) that the preregistration failed to exclude. The prereg was under-specified; the verdict is recorded as FAIL anyway |
| H-X2 | PASS: `C_COMPUTE` |
| *Post-hoc, NOT preregistered:* also exclude key `t` | **exact match** across all 274 leaf paths; `raw` and `splits` sections byte-identical (canonical sha256 `6ea19dd8…` on both hosts) |

## Reading
- Same code on a different host (Python 3.14.4, LAX, 6 vCPU) regenerates every raw row and every statistic of LINEAGE-2 exactly. The study is **computationally reproducible**, and its negative findings (H5 inheritance, H7 transfer, H8 vs random) stand.
- This is **not independent scientific replication**: same code, same benchmark, same author family. It does not change LINEAGE-2's verdict and is no evidence of RSI.
- Lesson for future LA preregistrations: name the volatile fields by inspecting the output schema **before** freezing.

## Compute charged
≈ 170 CPU-s (verifier 84 + run 86), plus about 1 CPU-s for the comparison scripts.

## Status
AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · SECOND-ORDER RSI: NOT ESTABLISHED · MULTI-GENERATIONAL COMPOUNDING: NOT ESTABLISHED · LEVEL E: NOT ESTABLISHED · INDEPENDENT SCIENTIFIC REPLICATION: NOT OBTAINED
