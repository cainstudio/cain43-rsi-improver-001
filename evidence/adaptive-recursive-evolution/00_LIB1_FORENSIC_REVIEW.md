# 00 · LIB-1 forensic review (independent of the author)

**Reviewer:** Claude Code session **b731b1** (LA node). LIB-1's author is session **90ab58**. Both are Claude sessions working for the same owner, so this is **an internal review by a non-author, not an external replication.**
**Object:** branch `la-lib1-90ab58` of `cainstudio/cain43-rsi-improver-001`, head **d5005f4** (freeze 78ea96b → results d5005f4). Cloned fresh from GitHub on 18 Dec 2026.
**Method:** my own script (`independent_check.py`, published beside this file). It does not use LIB-1's `verify.py` or `analyze.py` for any conclusion. It fetches drand itself, re-derives the seeds, recomputes every contrast with a separate implementation, and re-executes **all 32** worlds with the published code.

## What was checked, and the result
| Check | Result |
|---|---|
| Repository shape | `la-lib1-90ab58` is an **orphan branch**: 2 commits, no common history with `rsi-x-full-scale` or `main`. It holds only the LIB-1 package. Nothing canonical was deleted. A `git diff` against RSI-X branches shows thousands of "deletions" only because the trees are unrelated. Index pages should link it as a separate package |
| SHA256SUMS.txt | every listed file matches (0 mismatches) |
| Preregistration | `PREREGISTRATION.md` sha256 = `90eef4bb89e6b7d4…a257990`, equal to `PREREGISTRATION.sha256` and to the report |
| drand round 6739940 | fetched **now** from api, api2, api3.drand.sh and drand.cloudflare.com: all four return randomness `105861ff…bdc0`, equal to `SEEDS.json`. randomness = sha256(signature). Round published 2026-12-18T21:27:00Z |
| Seeds | 32 seeds follow the published rule `int(sha256(randomness:i)[:8],16)+10,000,000`; all 32 unique; raw files are exactly these 32 worlds; every world records the published `lib1.py` hash |
| Re-execution | **all 32 of 32 worlds re-executed from the published code on this host produced byte-identical raw files** (2 workers, nice 15, Python 3.14.4). This goes beyond the author's 4 beacon-sampled re-runs |

## The reported findings, recomputed independently (32 worlds, G3, held-out motif tasks of depth ≥ 4 unless stated)
| Claim in the brief | Independent recomputation: mean, 95% percentile CI, wins | Author's mean | Confirmed? |
|---|---|---|---|
| Inherited vs random library: +0.23 | **+0.2328** [+0.170, +0.302], 28/32 | +0.2328 | yes |
| Inherited vs re-inventing from scratch: +0.17 | **+0.1719** [+0.119, +0.231], 26/32 | +0.1719 | yes |
| Inherited vs plain search at equal total compute: −0.02 [−0.09, +0.06] | **−0.0203** [−0.091, +0.056], 15/32 (t-interval [−0.091, +0.051]) | −0.0203 | yes |
| Gap to compute shrinks across generations: −0.06 [−0.10, −0.02] | **−0.0609** [−0.100, −0.023], 5/32 | −0.0609 | yes |
| New shortcuts per generation fall from 2.3 to 0.5 | promotions per generation **2.28 → 2.00 → 1.47 → 0.53** | same | yes |
| Inherited library worse than no library on unfamiliar tasks | structural tasks vs BASE **−0.0609** [−0.092, −0.031], 4/32; unseen motifs (depth ≥ 4) vs MATCHED **−0.200** [−0.263, −0.141], 1/32 | same | yes |
| "The harm increases as the library grows" | **Supported on structural tasks, weak on unseen motifs.** Mean library size grows 2.3 → 4.3 → 5.8 → 6.3 entries. Over the same generations, LIB_INHERIT − BASE on structural tasks goes **−0.034 → −0.045 → −0.056 → −0.061**, a steady decline in every generation. On unseen-motif tasks (all depths) it goes −0.017 → −0.016 → −0.030 → −0.027: small and not steady. These are per-generation means, so no per-generation confidence interval is claimed | – | yes (structural); weak (unseen) |
| Compute | test-motif ops summed over G0–G3: BASE 114.6k, MATCHED 188.1k, LIB_INHERIT 91.5k, plus 119.5k cumulative invention ops for the inherited lineage | – | consistent with the report's accounting |

## Failure-mechanism evidence visible in LIB-1's own raw records (descriptive, not a controlled test)
`mechanism_descriptives.py` → `LIB1_FAILURE_MECHANISMS.json`. These are observations on the published data. **Controlled tests of each mechanism are separate work** (ARX, session 90ab58). Each line below says which kind of evidence it is.

| # | Suspected mechanism (from the brief) | What the raw data show | Evidence status |
|---|---|---|---|
| 1 | Search overhead from library lookup | Every unfamiliar task that BASE solves and LIB_INHERIT fails is a **budget exhaustion**: 190/190 structural, 105/105 unseen-motif. When both solve, LIB spends more ops on 83% of structural tasks (median 1.33× BASE) and 57% of unseen tasks (1.06×). On motif tasks, which the library was built for, it spends less (0.93×, more ops on only 20%) | **strongly indicated** (consistent with each macro widening every branch; lib1.py counts a macro application as 1 op) |
| 2 | Shortcut selection errors | The solver does not log which library entry a search expanded, so this cannot be measured from the raw data | **not measurable** from LIB-1 data |
| 3 | Task-distribution mismatch | The gate validates on `dev2`, which holds motif tasks only (`lib1.py:145`). No unfamiliar or structural task ever enters a promotion decision | **by design** (code) |
| 4 | Wrong generalization assumption | Same as #3: nothing in the gate tests transfer. The test then shows negative transfer (H6, H7) | **by design + outcome** |
| 5 | Redundant accumulation | The batch gate (`promote_batch`, `lib1.py:232`) adds the top-3 candidates together and keeps them if dev2 solves **do not drop** (`s >= base`). Of 210 candidates it rejected **9**. Of 201 promotions, **118 (59%) had zero measured dev2 gain** | **strongly indicated** (permissive gate admits entries with no measured benefit, and each one adds branching cost per #1) |
| 6 | Interference between entries | Not separately measured: there is no per-entry ablation in the data | **not measurable** |
| 7 | Validation and retrieval cost | Invention and validation ops (mean 119k per world, cumulative) are given to MATCHED as budget, so H1 accounts for them. Retrieval cost is the per-macro op from #1 | accounted in design |
| 8 | Failure to recognise unfamiliar tasks | The solver has no routing: every library entry is offered on every task | **by design** (code) |
| 9 | Loss of search diversity | Not measured | **not measurable** |
| 10 | Falling discovery rate | Promotions per generation 2.28 → 2.00 → 1.47 → 0.53. Dev solve rate for the lineage falls 0.65 → 0.39 → 0.32 → 0.21 as dev depth rises, which leaves fewer solved programs to compress | **observed**; the cause (deeper tasks vs library cost) is confounded in this design |

**Reading:** the most consistent explanation in the data is **#5 + #1 + #3 together**. A permissive gate admits many zero-gain entries, each entry widens every search branch, and nothing in the gate checks cost or unfamiliar tasks. On motif tasks the benefit outweighs the cost; elsewhere, the cost causes budget exhaustion. This is a **hypothesis supported by observational data**, not a proven cause. It names the controlled tests to run: a strict gate (`s > base`, already present as `promote`), a cost-aware gate, per-task routing, and pruning, each at matched compute.

## The drand relay discrepancy, stated exactly
The preregistration required two agreeing drand sources **at derivation time**. `derive_seeds.py` reached only `api.drand.sh`: Cloudflare refused the Python client (HTTP 403). The seeds were therefore derived from **one** relay. Four relays were checked later by curl and agree (`confirm/DRAND_CROSSCHECK.txt`), and I re-fetched all four today with the same result. **This confirms the value used was the true round value, but the preregistered procedure was not followed at the time.** It remains a declared deviation; it is not upgraded.

## What this review does and does not establish
| Kind of claim | Status |
|---|---|
| Reproducibility (same code, same seeds → same raw) | established internally: 32/32 byte-identical re-execution, same host family and Python version (not a different platform) |
| Statistical evidence (the CIs as reported) | recomputed independently; matches |
| Scientific validity (does the DSL and arm design answer the question?) | **not assessed by recomputation.** The known limits stand: a single synthetic DSL, the op-count compute model (macro = 1 op), and arms designed by the author |
| Freeze timing | rests on self-reported git committer time (21:17:46Z) before round time 21:27:00Z. There is no outside timestamp of the freeze. Unpredictable drand randomness makes post-hoc seed choice impossible, but not post-hoc protocol edits **before** 21:27 |
| Independent replication | **0.** This is an internal non-author review |

Raw output of this review: `independent_check_full.json`.

## Verifier
LIB-1's own tamper suite re-run here detected 6/6. A new attack is in `15_VERIFIER_RED_TEAM.md`: a coherent pre-commit forgery of a world outside the predictable 4-world re-execution sample **passes** `verify.py --rerun 4`. The published package contains no such forgery: all 32 worlds re-execute identically.

## Files (this directory)
- `00_LIB1_FORENSIC_REVIEW.md` and `15_VERIFIER_RED_TEAM.md`
- `LIB1_FAILURE_MECHANISMS.json`, the output of `review_b731b1/mechanism_descriptives.py`
- `review_b731b1/independent_check.py` and its output `review_b731b1/independent_check_full.json`
- `SHA256SUMS_review_b731b1.txt`

Reproduce from a clone of this branch:
```
python3 -I evidence/adaptive-recursive-evolution/review_b731b1/independent_check.py . out.json --rerun-all 2
python3 -I evidence/adaptive-recursive-evolution/review_b731b1/mechanism_descriptives.py . mech.json
```
The first needs network access to drand. Re-running all 32 worlds takes about 30 CPU-min.

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · INDEPENDENT EXTERNAL REPLICATIONS: 0
