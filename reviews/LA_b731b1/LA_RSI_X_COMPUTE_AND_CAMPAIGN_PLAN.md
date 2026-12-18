# LA RSI-X: compute and campaign plan for this host (b731b1, 18 Dec 2026)

## This host [MEASURED]
Vultr instance, metadata region **LAX**, hostname `vultr`. 6 vCPU Intel Xeon (Skylake, IBRS), 15 GiB RAM (12 GiB available), 7.7 GiB swap, 210 GB free of 300 GB, Ubuntu 26.04.1, Python 3.14.4 without numpy.
**This host also runs production consensus.** `cain-mr3-node-2` (LA replica of cain-mr-03, was primary at view 7553 when the peer session 90ab58 captured it at about 20:50 UTC; the primary rotates by view mod 4), plus legacy `cain-mr-node-2` and `cain-mr-node-3`, `cain-node` and `cain72-pg` in Docker. Research must not starve them.

## Role [FROM REPO cloud/README.md]
This host matches the "owner's rented Vultr server" approved as the **development cloud run host**. It does **no sealed evaluation**: gates, RSX-2 FINAL and FCB evaluation stay on Miami (0aa395). The planned hardening has **not** been applied: there is no `rsix` user, and `rsix.slice` is inactive with no limits. `cloud/harden.sh` is not in the repository. No bundle has been deployed.

## Correction to the existing budget
`rsi-x/RSI_X_COMPUTE_BUDGET.md` assumes a **32 vCPU** cloud host. This host has **6**, and research should leave about 2 vCPU for consensus. Also, if the planned slice limit "CPU 95%" is written as systemd `CPUQuota=95%`, it caps the slice at 0.95 of **one** core. For 4 cores it must be `CPUQuota=400%`. [Check when harden.sh is found.]

Cloud development CPU-hours from §7 of the budget, converted [ESTIMATE: per-core op rate here unmeasured, assumed equal to Miami's 27,380 meta ops/CPU-s]:

| Plan | B_EVAL | Lineages | Cloud dev CPU-h | Wall at 4 workers here | Budget's 32-vCPU figure | Miami sealed wall (budget §7, 0.73 core share) |
|---|---|---|---|---|---|---|
| CORE | 30k | 4 | 62 | ~16 h | 3.0 h | 1.0 d |
| CORE | 30k | 8 | 123 | ~31 h | 6.0 h | 2.0 d |
| CORE | 120k | 8 | 123 | ~31 h | 12.4 h | 7.8 d |
| FULL | 30k | 4 | 146 | ~37 h | 8.7 h | 3.8 d |
| FULL | 120k | 8 | 291 | ~73 h | 42.0 h | 30.1 d |

**Reading:** even at 6 vCPU, LA is not the bottleneck. Miami's sealed evaluation is 1–30 days, and gates are sequential per lineage. All Miami figures stay provisional, because fill was 2.67 at a toy budget.

## Order of work [PROPOSAL]
1. Owner decision: deploy the private bundle to LA, or keep LA out of the development runs.
2. If deploying: apply hardening (with a 400% CPU quota, research at nice 15, and `cain-*` containers untouched), run `deploy.sh` with manifest checks, then `run_tests_remote.sh`, which requires byte-identical outputs against `reference_outputs_miami/`.
3. Measure the op rate here (it replaces the assumption above).
4. Run the full-scale development pilot (`pilot_full.py`, arms E and RANDOM) → variance, acceptance rate, yield, fill → prereg §9.
5. Run the power analysis, the owner freezes, then the campaign.
