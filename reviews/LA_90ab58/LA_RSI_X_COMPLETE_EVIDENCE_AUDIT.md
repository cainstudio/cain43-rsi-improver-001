# RSI evidence audit: current state and gap analysis (also: RSI_X_CURRENT_STATE, RSI_X_GAP_ANALYSIS)

Session 90ab58 · 2026-12-18. Sources: public repos cloned to `10_working/public/` (HEADs in `00_original_evidence_refs/public_repo_heads.txt`), Dec 10 repo backup, atlas `cain42-rsi-evidence-atlas` @ `eb3ab44`.
Engine, verifier and preregistration detail is in peer b731b1's `LA_RSI_X_CURRENT_ENGINE_AUDIT.md` and `LA_RSI_X_VERIFIER_RED_TEAM_REPORT.md`.

## 1. Status of each result (what the records say, checked against source)
| Result | Recorded status | Class |
|---|---|---|
| Stream V2 vs human search | +0.150 solve at 0.67× ops, 30 new seeds; **PARTIALLY SUPPORTED** (same task families) | first-order, ordinary search improvement |
| HDA-1 AI-designed vs human | +0.078 only at 1.84× compute; +0.032 at matched-ish compute, below bar; **NOT ESTABLISHED** | compute-driven |
| E180 (6-gen compounding) | **NOT_SUPPORTED**: 1 of 3 required steps on every seed (commit `88de71b3f3`) | no compounding |
| E201 program-disjoint compounding | **PARTIAL_TWO_STEPS, depth-4 control wins** (`55051f4fe4`) | fails matched search |
| KSR-143R (second-order) | below minimum effect at equal compute; own controls reset their library (atlas forensic b08152) | **second-order negative** |
| LINEAGE-1 / -2 | **C_COMPUTE**; L2 inheritance H5 FAILED, transfer H7 FAILED, vs RANDOM_36 H8 FAILED | compounding of search, not inheritance |
| LINEAGE-3 | **NO_EFFECT**: search strategy not heritable | negative |
| IMPROVER-1 | better improver (S1, S2), but P2/S4/S6 show **self-improvement was not the cause**; the original improver with the same edits or the same compute matches it. S3 and S5 are borderline: independent scoring gives p = 0.0488 by random sign flips, but the exact count over all patterns gives 0.0521, which misses 0.05 | improver improvement without RSI attribution |
| LSD B6 | structural-first selection finds `library_reuse` 8/8 seeds; pre-screening ~108k → 50.5k ops; DEVELOPMENT | human-designed recipe space; development only |
| LSD B7 | **NULL**: flat predictor-config space; human default already at the frontier | negative |
| RSI-X full scale (`rsi-x-full-scale` @ `0a6b375`) | machinery IMPLEMENTED; every ladder level **NOT TESTED**. G1–G5 gate batches **SEALED** (`77e2b55`, 20/20/21/21/23 tasks); **Amendment A4 IN FORCE** (`06c323c`): no category-C tasks, so gate condition 5 is UNTESTABLE and the gate has **no adversarial check** | – |

The assignment of these classes matches the atlas and the repos. I found no published claim that is stronger than its own evidence. These classes came from reading reports and commits; except LINEAGE-2 (below), no other study was re-executed by LA.

## 2. Independently checked by LA in this session
- LINEAGE-2: offline verifier PASS; full re-run reproduces every raw row and statistic bit-exactly (see `RSI_X_EXPERIMENT_RESULTS.md`).
- RSI-X public tests at `0a6b375` (by peer b731b1): test_export, test_improver_metrics, test_split_gate PASS; tamper matrix 56/56; the tests that need private modules could not run.

## 3. Gap analysis: what keeps the evidence short of RSI
1. **Attribution is the recurring failure, not capability.** In L2, IMPROVER-1, E201, HDA-1 and KSR-143R, the gain appears but is matched by an ablation, the original improver given the same compute, or a random/deeper-search control. Any next study must make *that* comparison its primary endpoint (RSI-X's control matrix does: PREV_GEN_UNMODIFIED, ONE_SHOT_POOLED, EXTRA_SEARCH, RANDOM_SELF_MOD_SELECTED).
2. **Every primitive is human-authored.** improver2's components, rule primitives and edit types are HUMAN_AUTHORED (engine README). The best possible RSI-X finding is "AI-discovered recombination", not invention.
3. **Saturated or small task banks** hide effects (LSD B7, 29 tasks; LINEAGE tier-5). RSX-2 FINAL (40 tasks / 37 families) is the answer; it is sealed on Miami.
4. **Underpowered pilots.** The only RSI-X pilot ran at 3,000 ops/instance, 6 instances per split. `engine/pilot_full.py` is configured for B_DEV 20,000 / N_INST 20. Prereg §9 is filled from that pilot's variance ("chosen from pilot variance for power ≥ 0.8").
4b. **Gate without an adversarial condition.** Because the sealed G1–G5 batches contain no category-C tasks, A4 records gate condition 5 as UNTESTABLE. Promotions will be judged without that check, and confirmatory reports must say so.
5. **Compute bottleneck on a 2-core server** with a single heavy-job lock; ITI-1 blocks everything until about 01:00 UTC 19 Dec.
6. **Evaluator independence reduced**: 0aa395 is now engine author and sealed-set holder (`551d6e4`).
7. **Infrastructure**: no signing key reachable from Miami's runs (SHA-256 + RFC-3161 only); truncated backup; Miami artifacts not mirrored.

## 4. What would move the needle (proposal, not measurement)
In order: (a) owner-approved bundle deploy to LA plus hardening → byte-identical test outputs vs Miami; (b) full-scale dev pilot on LA's 4 research workers → fills §9; (c) freeze after 0aa395 review; (d) campaign with gates on Miami. A design idea worth preregistering: make **PREV_GEN_UNMODIFIED + same compute** the *primary* comparator at every generation, because that is where L2, IMPROVER-1 and E201 all failed.
