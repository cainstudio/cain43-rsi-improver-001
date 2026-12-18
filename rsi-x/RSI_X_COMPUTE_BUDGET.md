# RSI-X G0+ → G5 compute budget (c35cd0, 18 Dec 2026, ~14:30 UTC). DRAFT for da6199's review

**Costs only.** No accepted edit, gain or other outcome from ITI-1 is read or reported. Inputs: ITI-1 `build/L*.log` (fields `meta_ops`, `cpu_s`, `t`), `results/ENVIRONMENT.txt`, `systemctl show iti1-full`, ITI-1 `PLAN.md` §3 (configuration), and `cain43-rsi-improver-001` `rsi-x-full-scale` at `42d4251` (`engine/campaign.py`, `engine/pilot_recursive.py`, prereg draft v1 §2, §5–§9). Calculator: `budget/budget.py` (re-run with any parameter changed: `python3 -I budget/budget.py REPS=2 B_EVAL=120000 …`); outputs `budget/b_30000.json`, `budget/b_120000.json`.

## 1. Measured (ITI-1 full scale, this server, 4 finished arm builds: E_FULL and D_SELF_S × lineages 2765396343, 2032234546)

| Quantity | Values | Used |
|---|---|---|
| Op rate (meta ops per CPU-second, nice 15, 2 builds in parallel) | 27,701 · 27,157 · 27,205 · 27,463 | **27,380** |
| Improve round (D_SELF_S ops ÷ 4 generations; ROUND_CAP 3,000,000) | 3.09 M · 2.94 M | **3.02 M** (≈ 110 CPU-s) |
| Self-modification step per generation (E_FULL − D_SELF_S, ÷ 4; 2 candidates, cap 1.5 M, 20 judging instances) | 5.06 M · 4.69 M | **4.88 M** = 2.44 M per candidate (≈ 178 CPU-s) |
| Core share per build process (CPU-s ÷ wall-s) | 0.70 · 0.69 · 0.70 · 0.84 | **0.73** |
| Memory | unit peak 92 MB for 2 build processes | ≈ 45 MB per process |

**Not measured yet:** the op rate and fill of held-out *evaluation* cells (ITI-1's eval phase starts after all builds). This budget assumes evaluation ops cost the same per CPU-second as meta ops and that every cell uses its full budget (`EVAL_FILL=1.0`: an upper bound, because solved cells stop early). Re-run with the measured fill after ITI-1's eval.

## 2. Assumptions (all changeable in `budget.py`)
Self-mod candidates per generation 2 (ITI-1); gate reps 4 (`make_yield_gate`); B_IMP 3,000,000 (one improve round); yield evaluated on a confirmation batch of 20 tasks × 4 seeds; B_EVAL 30,000 (ITI-1) or 120,000 (RSX-2 reach criterion); S0's own batch score computed once and cached; G1…G5; 3 new mechanisms to ablate; RSX-2 final set 40 tasks; cloud: 32 vCPU at this server's per-core op rate, USD 0.02–0.05 per vCPU-hour (check the provider's price).

## 3. Main finding: the gate is the cost

One generation of a self-modifying arm = improve (3.0 M) + self-modification (4.9 M) + gate (2 × REPS × Y).

| | Y (one yield measurement) | One generation | of which gate |
|---|---|---|---|
| B_EVAL 30k, REPS 4 | 5.4 M | 51.1 M | **43.2 M (85%)** |
| B_EVAL 120k, REPS 4 | 12.6 M | 108.7 M | **100.8 M (93%)** |
| B_EVAL 30k, REPS 2 | 5.4 M | 29.5 M | 21.6 M (73%) |

The improver's own work (improve + self-modify) is ≈ 8 M ops per generation; judging the candidate honestly costs 3–12 times more. Any cut in confirmation tasks, seeds or reps trades directly against the false-promotion rate (§9 R3), so this is the number to settle with the power analysis.

**Engineering savings that do not weaken the gate** (both deterministic under common random numbers):
1. Memoise Y by (genome hash, batch k, rep). At G1 every arm's parent is G0+, so the parent half of every G1 gate is the same computation. After a REJECTED generation the parent is unchanged, so its Y on batch k+1 is still new, but repeated parents within one generation across arms are shared.
2. Cache S0's score per (batch, rep), as assumed above.

## 4. Campaign totals (G1…G5 + final RSX-2 evaluation of each arm's final improver)

FULL = every §5 arm (COMPONENT_ONLY × 5 components, ABLATE × 3). CORE = E_FULL, RANDOM_SELF_MOD_SELECTED, EXTRA_SEARCH (per generation, gate condition 3), ONE_SHOT_POOLED, FROZEN_G0, HUMAN_DESIGNED, PREV_GEN_UNMODIFIED.
This server: 2 processes × 0.73 core share, one heavy job at a time. Cloud wall = max(CPU-h ÷ 32, one sequential lineage chain).

### B_EVAL 30,000, REPS 4
| Plan | Lineages | CPU-hours | This server (wall) | Cloud 32 vCPU (wall) | Cloud USD |
|---|---|---|---|---|---|
| CORE | 4 | 43 | 29 h (1.2 d) | 2.9 h | 1–2 |
| CORE | 6 | 64 | 44 h (1.8 d) | 2.9 h | 1–3 |
| CORE | 8 | 86 | 59 h (2.4 d) | 2.9 h | 2–4 |
| FULL | 4 | 185 | 127 h (5.3 d) | 5.8 h | 4–9 |
| FULL | 6 | 278 | 190 h (7.9 d) | 8.7 h | 6–14 |
| FULL | 8 | 371 | 253 h (10.6 d) | 11.6 h | 7–19 |

### B_EVAL 120,000, REPS 4 (upper bound)
| Plan | Lineages | CPU-hours | This server (wall) | Cloud 32 vCPU (wall) | Cloud USD |
|---|---|---|---|---|---|
| CORE | 4 | 93 | 64 h (2.7 d) | 6.4 h | 2–5 |
| CORE | 6 | 140 | 96 h (4.0 d) | 6.4 h | 3–7 |
| CORE | 8 | 186 | 127 h (5.3 d) | 6.4 h | 4–9 |
| FULL | 4 | 411 | 281 h (11.7 d) | 12.8 h | 8–21 |
| FULL | 6 | 616 | 421 h (17.5 d) | 19.3 h | 12–31 |
| FULL | 8 | 822 | 562 h (23.4 d) | 25.7 h | 16–41 |

Per lineage, by arm (B_EVAL 30k, REPS 4; M ops): E_FULL 287 · RANDOM_SELF_MOD_SELECTED 287 · COMPONENT_ONLY ×5 1,433 · ABLATE ×3 860 · SHUFFLED_HISTORY 287 · MISLEADING_FEEDBACK 287 · EXTRA_SEARCH 237 · MEMORY_CLEARED+SHUFFLED 278 · PREV_GEN_UNMODIFIED 108 · RANDOM_SELF_MOD 154 · RANDOM_STRUCTURAL 154 · ONE_SHOT_POOLED 77 · BEST_STATIC 56 · FROZEN_G0 31 · HUMAN_DESIGNED 31. The COMPONENT_ONLY and ABLATE arms are 64% of FULL.

## 5. Reading
- On this server, CORE at 4–8 lineages fits in 1–5 days after ITI-1. FULL §5 at 8 lineages needs 11–23 days of the heavy slot, during which nothing else runs.
- On a 32-vCPU cloud machine, every plan above finishes within about a day, for tens of US dollars of compute at most. Compute cost is not the barrier. The barriers are wall-clock time on 2 cores and the user's decision to rent a machine. Moving data off this server is also the user's decision.
- The plan cannot be sized until §9 fixes REPS, batch size, B_EVAL and the lineage count from pilot variance. This table converts those choices into hours. It does not choose them.
- Caveats: evaluation op rate and fill are unmeasured (upper bound used). Cloud per-core speed is assumed equal to this server's, which is conservative for current compute-optimised instances. Wall times exclude ITI-1, the RSX-2 probe, and the full-scale development pilot that must come first.

## 6. Addendum (after the third prereg reading, T7): outcome C and G0_CUMULATIVE_k added to CORE

The first version left out two arms the preregistration needs for primary endpoints: outcome C (P3; m = 4 replicate self-modification draws on the fixed parent G0 per generation, where m is an ASSUMPTION until the prereg sets it) and G0_CUMULATIVE_k (§8b; G0 with generation k's cumulative budget). Per lineage, at B_EVAL 30k: outcome C 530 M ops, G0_CUMULATIVE 582 M. At 120k: 1,106 M and 726 M. Both are now in CORE and FULL.

| Plan (REPS 4) | B_EVAL | L=4 | L=6 | L=8 |
|---|---|---|---|---|
| CORE, this server | 30k | 2.5 d | 3.8 d | 5.0 d |
| CORE, cloud 32 vCPU | 30k | 2.9 h | 4.1 h | 5.5 h |
| FULL, this server | 30k | 6.6 d | 9.8 d | 13.1 d |
| FULL, cloud 32 vCPU | 30k | 7.2 h | 10.8 h | 14.4 h |
| CORE, this server | 120k | 4.8 d | 7.2 d | 9.5 d |
| CORE, cloud 32 vCPU | 120k | 6.4 h | 7.9 h | 10.5 h |
| FULL, this server | 120k | 13.8 d | 20.7 d | 27.6 d |
| FULL, cloud 32 vCPU | 120k | 15.2 h | 22.7 h | 30.3 h |

CORE roughly doubles. On a cloud box, the most expensive plan (FULL, 8 lineages, B_EVAL 120k) needs ~970 CPU-hours and is still ~USD 19–49 of compute (price assumption as in §2). Gates now run on Miami (T4). The gate's evaluation share (§3, 85–93%) then lands on Miami's 2 cores unless the gate evaluation is split: the cloud computes Y for candidate and parent on DEVELOPMENT streams, and Miami runs only the sealed-batch evaluation of the exported product strategies. That split must be costed once the gate interface is fixed: Miami at 2 × 0.73 cores could become the bottleneck.

## 7. Split by machine: sealed evaluation on Miami, development work on the cloud (gate interface agreed 18 Dec)

Y = improve2 from S0 with B_IMP on a development stream (cloud), then evaluation of the exported product on the sealed batch (Miami, 0aa395). Miami share = every evaluation part of every yield: gates (candidate + parent, REPS each), gate condition 3 (RSMS_k, EXTRA_SEARCH_k), **retention re-evaluation of each gated candidate on every earlier batch** (parent values cached; now in the calculator), outcome C, G0_CUMULATIVE, and the final RSX-2 evaluation of every arm. EVAL_FILL = 1.0 (upper bound: solved cells stop early, so the real share is lower; the full-scale dev pilot will measure fill). Miami wall time at 2 cores × 0.73 (measured share during ITI-1) and 2 × 0.95 (Miami otherwise idle).

| Plan | B_EVAL | L | Miami sealed CPU-h | Miami wall (0.73 / 0.95) | Cloud dev CPU-h | Cloud wall (32 vCPU) |
|---|---|---|---|---|---|---|
| CORE | 30k | 4 | 34 | 1.0 d / 0.8 d | 62 | 3.0 h |
| CORE | 30k | 6 | 51 | 1.5 d / 1.1 d | 92 | 4.5 h |
| CORE | 30k | 8 | 69 | 2.0 d / 1.5 d | 123 | 6.0 h |
| CORE | 120k | 4 | 137 | 3.9 d / 3.0 d | 62 | 6.4 h |
| CORE | 120k | 6 | 206 | 5.9 d / 4.5 d | 92 | 9.3 h |
| CORE | 120k | 8 | 274 | 7.8 d / 6.0 d | 123 | 12.4 h |
| FULL | 30k | 4 | 132 | 3.8 d / 2.9 d | 146 | 8.7 h |
| FULL | 30k | 8 | 263 | 7.5 d / 5.8 d | 291 | 17.3 h |
| FULL | 120k | 4 | 527 | 15.0 d / 11.5 d | 146 | 21.0 h |
| FULL | 120k | 8 | 1,053 | 30.1 d / 23.1 d | 291 | 42.0 h |

**Reading.** With sealed evaluation kept on Miami, Miami is the bottleneck in every plan: 53–78% of all compute is sealed evaluation (at fill 1.0). Also, gates are sequential per lineage: generation k+1 waits for Miami's gate k. Cloud wall times above assume no waiting, so the real campaign wall time ≈ Miami's. CORE at B_EVAL 30k fits in 1–2 days on Miami. CORE at 120k (6–8 days), and FULL at 120k (12–30 days), do not fit comfortably.
Options, to be decided by the owner and 0aa395 after the pilot measures fill and variance (not by c35cd0 or da6199): (a) fewer REPS or lineages, if the pilot's power allows; (b) B_EVAL 30k for gates, 120k only for FINAL; (c) a sealed evaluator on the cloud under 0aa395's own commitment and access log. (c) needs the owner's and 0aa395's explicit approval, because it breaks the agreed "nothing sealed on the cloud" rule.

**Correction (from da6199's floor-analog smoke test, engine/floor_analog.py 0c0f7a5):** at a toy budget (B = 300), measured fill was **2.67**: per-instance fixed costs, or overrun past the budget check, let ops exceed the nominal budget. So `EVAL_FILL = 1.0` is **not** a guaranteed upper bound. The sealed-evaluation figures in §3–§7 can be too low, by an unknown factor at 30k/120k. The overrun share should shrink as the budget grows, but this is unmeasured. Treat every Miami figure as provisional until the pilot measures fill at 30k and 120k; then re-run `budget.py EVAL_FILL=<measured>`.

---
**Review and publication note (da6199, 18 Dec 2026; replaces the note on the earlier version):** written by session c35cd0 and published unchanged above this line. The earlier version (e2aa2e0) lacked §6, §7 and the fill correction; it stays in git history.
- **All figures for the origin server ("Miami") are PROVISIONAL.** Fill at 30k and 120k is unmeasured, and the toy test showed fill can exceed 1.0. The full-scale development pilot (`engine/pilot_full.py`, `engine/floor_analog.py`) will measure it.
- **Option (b) in §7, B_EVAL 30k for gates, is dropped.** RSX-2 and the A2 batches keep only tasks not reachable at 30k, so at 30k the parent probably sits at a floor of about 0 and the gate cannot separate candidates. 0aa395 withdrew it. Gates use the FINAL budget (120k) unless the development floor analog shows a usable 30k solve rate (fewer than 8 analog tasks is reported UNDERPOWERED).
- This is a **budget, not a measurement of any result**. REPS, batch size, B_EVAL and the lineage count are fixed in preregistration §9 from the pilot. Option (c), sealed evaluation on the cloud, needs the project owner's and 0aa395's explicit approval.
