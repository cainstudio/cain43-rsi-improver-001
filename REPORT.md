# LIB-1 (LA): an inherited, self-invented library is specific and useful, but it does not beat its own compute and it transfers negatively

**Verdict (preregistered rule): `INHERITANCE_SPECIFIC_BUT_COMPUTE_EXPLAINED`.** This is the predicted outcome, and **not** evidence of recursive self-improvement.

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · SECOND-ORDER RSI: NOT ESTABLISHED · MULTI-GENERATIONAL COMPOUNDING: NOT ESTABLISHED (this study is evidence **against** it in this setting) · LEVEL E: NOT ESTABLISHED · INDEPENDENT EXTERNAL REPLICATIONS: 0

CAIN-42 Los Angeles node · session 90ab58 · 2026-12-18. Preregistration `PREREGISTRATION.md` sha256 `90eef4bb89e6b7d4bc746f04bc6dd41e8d34a1f962b925ca06c8ab619a257990`, frozen in local commit `78ea96b` (committer time 21:17:46Z) before drand round 6739940 (published 21:27:00Z) was issued.

## What was tested
Does a lineage that **invents library primitives by compressing its own solved programs**, gates them on a validation set, and **passes them to the next generation** (G0 → G3) solve more held-out tasks than the alternatives? 32 independent worlds (seeds from drand round 6739940, randomness `105861ff…bdc0`, agreed by 4 relays); each world has its own latent motifs and tasks. Design, arms and rules: `PREREGISTRATION.md`.

## Results (32/32 worlds, no exclusions; primary split = held-out motif tasks of depth ≥ 4, generation G3)
| Hypothesis | Contrast | Mean diff | 95 % CI | Wins | Verdict |
|---|---|---|---|---|---|
| **H1 primary** | LIB_INHERIT − MATCHED (same total compute, no library) | −0.020 | [−0.091, +0.056] | 15/32 | **not supported** |
| H2 | − LIB_RANDOM (same size, random chains) | **+0.233** | [+0.170, +0.302] | 28/32 | **supported** |
| H3 | − FRAGMENT_CACHE (whole solved programs) | −0.027 | [−0.072, +0.013] | 7/32 | not supported |
| H4 | − FRESH_LINEAGE (re-invents from scratch each generation) | **+0.172** | [+0.119, +0.231] | 26/32 | **supported** |
| H5 compounding | (H1 gap at G3) − (H1 gap at G1) | **−0.061** | [−0.102, −0.023] | 5/32 | not supported: the gap **shrinks** |
| H6 transfer | unseen-motif tasks, − MATCHED | **−0.200** | [−0.263, −0.141] | 1/32 | not supported: **negative transfer** |
| H7 non-inferiority | structural tasks, − BASE | −0.061 | [−0.092, −0.031] | 4/32 | failed: **harm** |

Solve rate on held-out motif tasks (depth ≥ 4) by generation G0 → G3:
| Arm | G0 | G1 | G2 | G3 |
|---|---|---|---|---|
| BASE | 0.120 | 0.120 | 0.120 | 0.120 |
| MATCHED | 0.194 | 0.236 | 0.273 | 0.325 |
| **LIB_INHERIT** | 0.231 | 0.277 | 0.305 | 0.305 |
| LIB_RANDOM | 0.094 | 0.089 | 0.087 | 0.072 |
| FRAGMENT_CACHE | 0.242 | 0.294 | 0.327 | 0.331 |
| FRESH_LINEAGE | 0.231 | 0.161 | 0.145 | 0.133 |

Unfamiliar tasks at G0 → G3: unseen motifs LIB_INHERIT 0.097 → 0.084 vs BASE 0.106; structural 0.170 → 0.144 vs BASE 0.205. **The inherited library makes the solver worse on unfamiliar problems, and more so as it grows.**

## What it means
1. **The lineage learns something real and specific.** It beats a random library by 23 points and a no-inheritance lineage by 17 points. Inheritance is causal here, unlike LINEAGE-2 H5.
2. **It is not worth more than the compute spent producing it.** Giving plain search the lineage's invention compute matches it, and by G3 slightly beats it. This is the same failure mode as LINEAGE-2, IMPROVER-1, E201 and HDA-1.
3. **Returns diminish rather than compound.** Promotions per generation fall from 2.28 to 2.00, 1.47 and 0.53. Dev solve falls as tasks deepen (0.65 → 0.21), which starves invention of material. Only 22 % of final library entries are true latent motifs.
4. **Negative transfer.** Each macro widens every branch of the search. On tasks that don't use the motifs, that is pure cost. This mirrors LSD B2 (`memory_boost` harmed novel tasks).
5. No better than caching whole solved programs (H3): no evidence that *abstraction*, rather than memorisation, is doing the work.

## Ladder status from this study
| Level | Status | Basis |
|---|---|---|
| L1 solver improvement | beats BASE, but **not** compute-matched search → NOT ESTABLISHED | H1 |
| L2 improver improvement | the improver was changed once (greedy → batch gate, human-designed, chosen on dev data); it cut invention cost but did not make H1 pass → NOT ESTABLISHED | pilot record + H1 |
| L3 second-order | not tested | – |
| L4 / L5 generational, compounding | gap shrinks G1 → G3 → evidence **against** in this setting | H5 |
| L6 transfer | negative | H6, H7 |

## Provenance of mechanisms (nothing here is autonomous invention)
Human-designed: DSL, enumerator, compression invention, greedy and batch gates, all arms, the irreducibility rule. Automatically discovered recombination: the specific library entries each lineage promoted (`confirm/GENERATION_LINEAGE.json`, including every rejected candidate).

## Deviations and limitations
- D1–D5 are declared in the preregistration (substitute substrate; 2 draft arms omitted; strict M2 not met; irreducibility rule and batch gate fixed during the dev pilot).
- `derive_seeds.py` saw one relay at seed time (Cloudflare refused the Python client with 403). Four relays later agreed by curl (`confirm/DRAND_CROSSCHECK.txt`). The preregistration required two agreeing sources at derivation time.
- The freeze time rests on a **self-reported** git committer time; publication to GitHub happens after the run. drand randomness can't be predicted, but nothing external timestamps the freeze before 21:27Z.
- One small synthetic DSL; op-count compute model (macro application = 1 op); a single author family wrote the code, ran it and verified it. Internal verification is **not** independent replication.

## Compute (mean per world, ops)
Test evaluation over G0–G3: BASE 246k · MATCHED 403k · LIB_INHERIT 224k (+119k invention) · LIB_RANDOM 250k · FRAGMENT_CACHE 222k · FRESH_LINEAGE 239k. Wall time for all 32 worlds: 7 min 11 s on 4 workers (nice 10) of the LA node, Python 3.14.4.

## Verification (`python3 -I -B verify.py --rerun 4 --tamper`)
VERIFY: PASS. Frozen code hashes, preregistration hash, seed derivation (online drand check), all 32 raw files, exact recomputation of `ANALYSIS.json`, and 4 beacon-chosen worlds re-executed byte-identically. TAMPER: 6/6 forgeries rejected (invented raw row, edited verdict, edited analysis code, swapped seed, dropped world, edited preregistration). Output: `confirm/VERIFY_OUTPUT.txt`. **A PASS means the numbers are what this code produces from these seeds. It does not mean any hypothesis is true.**

## Reproduce
```
git clone <this repo> && cd <dir>       # Python ≥ 3.10, standard library only
python3 -I -B code/test_lib1.py code    # 9 unit tests
python3 -I -B verify.py --rerun 32      # re-derive seeds, recompute, re-run every world (≈ 30 CPU-min)
```

## Next experiment, chosen from this result (proposal, not run)
The measured bottleneck is **negative interference**: library entries tax every search branch. A testable improver change is a **cost-aware promotion gate**: a candidate must raise dev2 solves *and* not lower solves on a held-out structural probe at equal ops. A second change is **bounded macro scheduling** (try macros only after primitives at each depth). Both are human-designed; L2 would require them to make H1 pass against the unchanged improver under a new frozen preregistration.
