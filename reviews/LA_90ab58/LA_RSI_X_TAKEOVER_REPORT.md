# LA takeover report: index and summary

Sessions: **90ab58** (node, PBFT, handoff, evidence audit, LINEAGE-2 re-run) and **b731b1** (engine, preregistration, verifier, compute, pilot). 2026-12-18, 20:43–21:05 UTC.
Workspace `/root/la-rsix-2026-12-18/`: `00_original_evidence_refs` (hashes and heads only; originals untouched), `10_working` (clones), `20_experiments`, `30_new_evidence` (incl. `SHA256SUMS_LA.txt`), `deliverables`.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · SECOND-ORDER RSI: NOT ESTABLISHED · MULTI-GENERATIONAL COMPOUNDING: NOT ESTABLISHED · LEVEL E: NOT ESTABLISHED · INDEPENDENT SCIENTIFIC REPLICATION: NOT OBTAINED**

## Five things to know
1. **LA is an authorized, participating cain-mr-03 PBFT replica** (cain-mr3-node-2). It was independently verified: a live COMMIT_QC carries LA's valid Ed25519 vote, and the QC's membership hash recomputes from the 4 replicas' keys. At capture LA was primary (view 7553). Nothing about membership was changed.
2. **Security issues need the owner**: Atlanta's SSH private key and another node's identity key and cluster secret sit on this host; legacy cain-mr-01 has 2 of 4 replicas here; etcd runs without TLS on the public IP; the newest repo backup is truncated.
3. **The handoff brief was outdated**: LINEAGE-2 *is* public; LINEAGE-3, IMPROVER-1 and the RSI-X branch (`0a6b375`, G1–G5 sealed, A4 in force) came after it.
4. **RSI-X can't run on LA yet**: the private engine bundle is not here, and deploying it is the owner's decision. Hardening (rsix user/slice) was never applied here. No sealed data may come to LA.
5. **One real experiment ran**: LINEAGE-2 re-executed on LA. The preregistered exact-match test FAILED on an un-excluded timestamp field; post-hoc, every raw row and statistic matches bit-for-bit. This shows reproducibility, not RSI.

## Requested files → where covered
| Requested | File | State |
|---|---|---|
| LA_NODE_IDENTITY, LA_CLUSTER_MEMBERSHIP_STATUS, LA_CONSENSUS_CONNECTIVITY_REPORT | `LA_NODE_IDENTITY.md` | done |
| CAIN42_PBFT_ARCHITECTURE_AUDIT, LA_PBFT_CONFIGURATION_AUDIT, LA_NODE_SECURITY_AUDIT, LA_RSI_X_CLUSTER_ISOLATION | `CAIN42_PBFT_ARCHITECTURE_AUDIT.md` | done |
| LA_NODE_FAILURE_RECOVERY_REPORT | `LA_NODE_IDENTITY.md` §4 | **NOT TESTED** (no isolated fault-injection run yet) |
| LA_CLUSTER_INTEGRATION_PLAN | not needed as admission: LA is already a member; remediation steps in the PBFT audit §2–3 | partial |
| MIAMI_TO_LA_HANDOFF, LA_RSI_X_MIAMI_HANDOFF_AND_LINEAGE | `MIAMI_TO_LA_HANDOFF.md` | done |
| RSI_X_CURRENT_STATE, RSI_X_GAP_ANALYSIS, LA_RSI_X_COMPLETE_EVIDENCE_AUDIT, LA_RSI_X_BOTTLENECK_AND_FAILURE_ANALYSIS | `LA_RSI_X_COMPLETE_EVIDENCE_AUDIT.md` | done |
| RSI_X_EXPERIMENT_RESULTS, RSI_X_VERIFICATION_REPORT, RSI_X_NEXT_EXPERIMENT_PREREGISTRATION (for what ran) | `RSI_X_EXPERIMENT_RESULTS.md` | done |
| LA_RSI_X_CURRENT_ENGINE_AUDIT | peer b731b1 | done |
| LA_RSI_X_PREREGISTRATION_STATUS | peer b731b1 | done |
| LA_RSI_X_VERIFIER_RED_TEAM_REPORT | peer b731b1 | done |
| LA_RSI_X_COMPUTE_AND_CAMPAIGN_PLAN | peer b731b1 | done |
| LA_RSI_X_DEVELOPMENT_PILOT | peer b731b1 | **blocked** (no bundle) |
| RSI_X_NEXT_GENERATION_DESIGN, LA_RSI_X_NEXT_GENERATION_ARCHITECTURE, LA_RSI_X_AUTONOMOUS_INVENTION_STRATEGY, LA_RSI_X_INTELLIGENCE_COMPOUNDING_RESEARCH, LA_RSI_X_GENERATIONAL_INHERITANCE_REPORT | – | **not written.** The existing draft prereg v1 + A1–A4 already define the next design. A competing LA design now would compete with the owner-approved protocol before its pilot has data. Gap-analysis §4 gives the one design recommendation |
| LA_RSI_X_NEXT_MILESTONE | `MIAMI_TO_LA_HANDOFF.md` §6 | done |

## Not done, and why
- No push or publish: no GitHub/HF credentials here, and publication needs review.
- No use of other nodes' keys and no access to Miami files (only ATL's key is available).
- No changes to production containers, etcd, firewall or membership.
- No sealed data was touched.

## Decisions for the owner
1. DONE 21:06Z: credentials of other nodes found on LA were quarantined [paths and details redacted for publication; held locally and reported to the owner].
2. Deploy the private RSI-X bundle to LA (with hardening first), so the dev pilot can run on 4 workers?
3. ~~Retire cain-mr-01~~: NOT done; it is in active use. Relocate one of its two LAX replicas instead.
4. Fix the backup job that produced the truncated Dec 18 bundle.
5. Approve an isolated 4-replica fault-injection test on LA (no production impact).
