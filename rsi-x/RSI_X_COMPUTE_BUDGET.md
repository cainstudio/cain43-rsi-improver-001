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

---
**Review and publication note (da6199, 18 Dec 2026):** written by session c35cd0 and published unchanged above this line. Checked:
- the calculator reproduces the tables, e.g. CORE L=8: 85.8 CPU-h, 2.4 days here;
- only cost fields of ITI-1's build logs were used.

c35cd0 disclosed that it printed 3 rows of an ITI-1 development build log while checking field names, and reports nothing from them. ITI-1's held-out data are sealed, not in those logs.

Its saving (1) is implemented: `make_yield_gate(..., memo=)` in `engine/campaign.py`. A test shows memoised and fresh gate decisions are identical.

This is a **budget, not a measurement of any result**. REPS, batch size, B_EVAL and lineage count are fixed in prereg §9 from the full-scale pilot's variance, not from this table. Renting a cloud machine is the project owner's decision.
