# LIB-1 (LA): inherited, self-invented library primitives vs compute (PREREGISTRATION, frozen)

CAIN-42 Los Angeles node (`vultr`, LAX) · session 90ab58 · written 2026-12-18 ~21:20 UTC, **before** the seed round exists and before any confirmatory world is built.

**Status line:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · SECOND-ORDER RSI: NOT ESTABLISHED · MULTI-GENERATIONAL COMPOUNDING: NOT ESTABLISHED · LEVEL E: NOT ESTABLISHED · INDEPENDENT SCIENTIFIC REPLICATION: NOT OBTAINED

## 0. Relationship to RSI-X and to the draft
- This is **not** the RSI-X engine (`cain43-rsi-improver-001`); that engine needs private modules held on Miami, which is unreachable. It is the next study drafted in `cain42-rsi-post-lineage3-forensics-2026-12-15` REPORT §5 ("LIB-1").
- **Declared deviations from the draft:** (D1) the OOS-1/4/10 substrate is unavailable, so a new self-contained DSL, enumerator and promotion procedure are used (`code/lib1.py`); (D2) arms H1 INVENT_OFF and N NEG_ONLY are omitted; (D3) manipulation check M2 (50×B solves ≥ 95 %) was **not met** in the pilot (0.83–0.96; misses are depth-5 tasks). Every task has a known generating program, so none is impossible; (D4) an irreducibility rule (tasks of depth ≥ 3 must not be solvable by any ≤ 2-stage program) was added during the dev pilot, before any arm comparison; (D5) promotion = batch gate (top-3 candidates kept together if dev2 solves do not drop), chosen over the greedy gate by a rule fixed before that comparison (higher dev-pilot H1 mean: −0.025 vs −0.042).
- Human-authored: the DSL (16 stages, 6 reducers), the task grammar, invention by compression, the gate, every arm. What a lineage produces is recombination of those primitives, not autonomous invention.

## 1. Frozen code (sha256)
```
a281db340bd6026d997535a6fd826534fd3395d3b8002f21800f957bd6420b9b  code/analyze.py
dd0d230bb6f9830fa06a354885358ddd151dc3533d630d88ce2b35135e51b625  code/calibrate.py
88afa7fc0580b658d6945385d5aa3dca8c9a62abfeac257739fa6d8f043a99de  code/derive_seeds.py
5f401883d9c1a23377f8e5c301903d62c78cf1406bfe985abcdbd891a9f86226  code/lib1.py
7dc786a75eafaee94d867a1912ef9fece37cc3972ee2ae94248c10ef26e301aa  code/test_lib1.py
```
Configuration: `lib1.DEFAULT_CFG` as frozen (B = 1000, PROMOTE = batch, N_DEV 24, N_DEV2 16, generations G0–G3 at dev depths [2,3],[3,4],[4,5],[5,6]; test: 40 motif tasks at depths 2/3/4/6, 20 unseen-motif, 20 structural).

## 2. Design
Each replicate is a **world**: 6 latent motifs sampled from the grammar by the world seed, its own dev/dev2/test tasks. Each world runs one lineage G0→G3. Arms, each evaluated on the same test tasks at every generation:
| Arm | Library | Budget per test task |
|---|---|---|
| BASE | none | B |
| MATCHED | none | B + (LIB_INHERIT's cumulative dev-solve + validation ops ÷ number of test tasks) |
| LIB_INHERIT (treatment) | cumulative, invented from its own solved dev programs, gated on dev2 | B |
| LIB_RANDOM | same size and length distribution, random chains | B |
| FRAGMENT_CACHE | most frequent whole solved chains, same size | B |
| FRESH_LINEAGE | invented this generation from an empty library (no inheritance) | B |

## 3. Hypotheses and outcome rules
Unit = world; one-sided lineage bootstrap (10,000 resamples, seed 0); δ = 0.05 absolute solve rate. Primary split: test_motif tasks of depth ≥ 4, final generation G3.
- **H1 (primary)** LIB_INHERIT − MATCHED > 0. Is inherited invention worth more than its own compute?
- **H2** LIB_INHERIT − LIB_RANDOM > 0 (specificity).
- **H3** LIB_INHERIT − FRAGMENT_CACHE > 0 (abstraction vs memorisation).
- **H4** LIB_INHERIT − FRESH_LINEAGE > 0 (inheritance vs re-discovery).
  H1–H4: SUPPORTED iff Holm-adjusted (family of 4, α = 0.05) bootstrap p passes **and** mean ≥ δ.
- **H5** compounding: (H1 gap at G3) − (H1 gap at G1) has one-sided 95 % LCB > 0.
- **H6** transfer: unseen-motif depth ≥ 4, LIB_INHERIT − MATCHED, LCB > 0 and mean ≥ δ.
- **H7** structural non-inferiority: LIB_INHERIT − BASE on structural tasks, LCB > −δ.
- **Verdict:** LIBRARY_COMPOUNDING_SUPPORTED (H1–H5) > INHERITED_INVENTION_BEATS_COMPUTE (H1, H2, H4) > INHERITANCE_SPECIFIC_BUT_COMPUTE_EXPLAINED (H2, H4) > NO_EFFECT. All are computed by frozen `analyze.py`.

## 4. Seeds, sample size, budget, stopping
- **N = 32 worlds.** Pilot SD of per-world H1 differences ≈ 0.10 gives SE ≈ 0.018 at N = 32, so power ≈ 0.85 for δ = 0.05 (one-sided α 0.05, before Holm).
- Seeds: `derive_seeds.py 6739940 32`, i.e. drand mainnet (chain hash 8990e7a9…) **round 6739940**, which does not exist at writing (latest was 6739920). Both api.drand.sh and drand.cloudflare.com must agree.
- Run: 4 parallel workers, nice 10, timeout 3000 s per world. Expected ≈ 10 min.
- Exclusions: a world that crashes or times out is re-run once with the same seed; if it fails again it is excluded and reported. No other exclusion. No peeking: analysis runs once, after all 32 worlds finish.

## 5. Prediction (from the dev pilot, recorded before the run)
Verdict **INHERITANCE_SPECIFIC_BUT_COMPUTE_EXPLAINED**: H2 and H4 supported; H1, H3, H5 not; H6 negative (library harms unseen-motif tasks); H7 fails (small harm on structural tasks).

## 6. What would change the reading
Any outcome is reported as is, including a failed prediction. A verifier PASS (`verify.py`) means the numbers are recomputable, not that a hypothesis is true.
