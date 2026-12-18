# Miami → LA handoff (also: LA_RSI_X_MIAMI_HANDOFF_AND_LINEAGE)

Session 90ab58 · 2026-12-18 ~21:00 UTC. Every line comes from a file, commit or command output named here. Where nothing was available, the line says so.

## 1. Corrections to the handoff brief
| Brief said | Verified now |
|---|---|
| LINEAGE-2 lives at `/root/cain-work/lineage2/src/CAIN42_RSI_LINEAGE2_2026-12-15/` | That path is on **Miami**, not here. `/root/cain-work` does not exist on LA |
| LINEAGE-2 "not yet published to GitHub/HF" | **Outdated.** Public at `github.com/cainstudio/cain42-rsi-lineage2-2026-12-15`, HEAD `ce1511fa86cc…`, 3 commits (first commit `58d103d`, 2026-12-15T00:28Z). The repo is 681 KB; most of the ~1.3 GB of artifacts was **not** published. Not on HF dataset `vicentenoriega/cain-42-evidence` (no lineage files; last modified 12-09) |
| Dec 15 may not be newest | Correct. Newer: LINEAGE-3 (12-15, NO_EFFECT), post-LINEAGE-3 forensics (12-15/16), IMPROVER-1 (12-17), and **RSI-X itself** in `cain43-rsi-improver-001` (12-18, active today) |

## 2. Latest authoritative RSI-X state
- Repo `cainstudio/cain43-rsi-improver-001`. Branch **`rsi-x-full-scale` HEAD `0a6b375`** (2026-12-18T18:54Z); `main` = `d5257ec` (14:42Z merge). The reference commit `ee0078d` is an ancestor; there are 7 newer commits.
- Since `ee0078d`: **G1–G5 gate batches sealed** (`77e2b55`, 20/20/21/21/23 tasks, no category-C); **Amendment A4 in force** (`06c323c`: gate condition 5 recorded as UNTESTABLE on batches without category-C); **0aa395 now holds both the engine role and the sealed sets** (`551d6e4`; that costs scorer independence, as the commit states); split-gate dry run (DEVELOPMENT) REJECTED with agreeing recompute.
- Preregistration `GENERATIVE_RSI_PREREGISTRATION_DRAFT_v1.md`: **draft, not frozen**; §9 (power/feasibility) empty by design.
- Every science endpoint: **NOT TESTED**. The only pilot (3,000 ops/instance) accepted 0/8 and 0/3. It was underpowered and is not evidence either way.
- **Running elsewhere:** ITI-1 full run (systemd `iti1-full`, on the 2-core origin server = Miami) holds `/root/cain-work/heavy.lock`, expected RAW_DONE about 01:00 UTC 19 Dec (per the state audit; to be checked, not assumed). **LA must not interfere.**

## 3. Experiment status
| Study | Status | Verdict |
|---|---|---|
| LINEAGE-1 (12-14) | published | C_COMPUTE |
| **LINEAGE-2** (12-15) | published, prereg RFC-3161 00:14:05Z | **C_COMPUTE**; G2>G1 10/12; G2−G1 +1.67 pp (L1) / +1.83 pp (C); **H5 inheritance FAILED** (ablation from human default ≥ inherited); **H7 tier-5 transfer FAILED**; **H8 vs RANDOM_36 FAILED** |
| LINEAGE-3 (12-15) | published, prereg RFC-3161 01:04:34Z | **NO_EFFECT** (search strategy not heritable) |
| Post-L3 forensics | published | analysis only; no experiment |
| IMPROVER-1 (12-17) | published | better improver (S1/S2 supported) but **self-improvement not the cause** (P2, S4, S6 not supported; P1 split between scorers → not supported) |
| ITI-1 | RUNNING on Miami | sealed; unknown |
| RSI-X full-scale G0+→G5 | NOT STARTED | – |

## 4. Missing or inaccessible evidence
- The **~1.3 GB of LINEAGE-2 artifacts** and anything else under Miami's `/root/cain-work/`: not reachable. LA has **no credential of its own** for Miami. The only usable key on disk belongs to another node [file name redacted for publication], and using it would impersonate that node, so it was **not used**.
- **Private engine bundle** (`cain/meta_v3`, `cain/rsi42`, `run_iti1.py`): not on LA, and not in any ref of the Dec 10 repo backup. It is needed for `pilot_full.py`, `test_campaign`, `test_g0_equivalence`.
- Newest local repo backup is **truncated** (Dec 18 incoming bundle). Last intact backup: Dec 10 (`cain-repo-20261210T030500Z.bundle`).
- No Ed25519 signature on LINEAGE-2 (its report says the signing key is on Atlanta). Integrity rests on SHA-256 and RFC-3161 only.

## 5. Compute here
6 vCPU / 15 GiB / 225 GB free, shared with production consensus (see `LA_NODE_IDENTITY.md`). Peer session b731b1 recalculated the RSI-X budget for 4 research workers: LA is **not** the bottleneck; Miami's sealed evaluation is (`LA_RSI_X_COMPUTE_AND_CAMPAIGN_PLAN.md`).

## 6. Exact next experimental step
1. Owner decides to deploy the private bundle to LA (README in `cloud/` already approves the "rented Vultr server"; hardening first).
2. `run_tests_remote.sh` on LA: byte-identical comparison with `cloud/reference_outputs_miami/`.
3. `run_pilot_full.sh` (DEVELOPMENT) to measure variance, acceptance and yield, which fill prereg §9.
4. 0aa395 formal review → freeze → confirmatory campaign with sealed gates on Miami.

What LA already did toward reproducibility: see `RSI_X_EXPERIMENT_RESULTS.md` (LINEAGE-2 re-run on LA).
