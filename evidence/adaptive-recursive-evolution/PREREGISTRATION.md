# ARX-1 preregistration: adaptive capability management and a strategy-selecting meta-improver on the LIB-1 substrate

CAIN-42 Los Angeles node, session 90ab58, written 2026-12-18. **Public-substrate development experiment, not the private
RSI-X engine** (the private modules are only on Miami; there is no Miami access). Status: AGI NOT ESTABLISHED, RSI EXPERIMENTAL.

## Research question
LIB-1 (branch la-lib1-90ab58 @ d5005f4) found that an inherited, compression-invented library beats a random library and
re-invention, but not plain search at matched compute, and that it harms unfamiliar tasks. Can an improver that (a)
evaluates capabilities by cost and unfamiliar-task utility, retires them, and activates them only after a plain-search
fallback phase, and (b) selects its own improvement strategy per generation from a menu by measured dev utility (META),
beat plain search at matched total compute on unfamiliar held-out tasks?

## Provenance of mechanisms (no autonomy is claimed for these)
All five strategies S0–S4, the cost gate, leave-one-out retirement, fallback-first activation, the strategy menu, the
META selection rule (argmax meta-probe solves) and the META_LITE regression trigger are HUMAN_DESIGNED (this session).
What the system does autonomously is choose among them (META/META_LITE) and invent library entries (LIB-1 compression);
these choices are logged per world and generation. Nothing here is autonomous invention of a mechanism.

## Arms (per world, 4 generations G0–G3, LIB-1 world generator and DSL unchanged)
BASE (no library, B) · MATCHED (no library, B + META cumulative improvement ops / n_test) · LIB1 (S0, = LIB-1 batch gate) ·
ADAPT_FIXED (S4: cost gate + retire + f=0.5, fixed) · META (per-generation strategy selection over S0–S4) ·
RANDOM_STRATEGY (uniform random strategy each generation) · FRESH_META (META's chosen strategy from an empty library, no
inheritance) · LIB_RANDOM (random chains, size of META's library) · META_LITE (strategy search only at G0 or when the
inherited strategy's library scores lower on the meta-probe than in the previous generation) · MATCHED_LITE (no library,
B + META_LITE improvement ops / n_test). Every solve in invention, gating, retirement, strategy trials, meta-probes and
regression checks is charged (unit = LIB-1 op).

## Tasks and held-out separation
Per world: LIB-1 build_world (dev/dev2 per generation, test_motif depths 2/3/4/6 x 40, test_unseen 20, test_struct 20),
plus dev-side probe (12 structural tasks from training motifs) and meta-probe per generation (6 training-motif + 6 tasks
from a third motif set disjoint from training and unseen-test motifs). Test tasks are never used in any decision.
UNF = test_unseen + test_struct (unfamiliar); MOTIF4 = test_motif depth >= 4; ALL = MOTIF4 + UNF. Analysis at G3.

## Hypotheses (unit = world; one-sided lineage bootstrap, 10,000 resamples, seed 0; delta = 0.05)
Primary family with Holm over all of: H1 META − MATCHED (UNF); H1b META_LITE − MATCHED_LITE (UNF); H2 META − LIB1 (UNF);
H2b ADAPT_FIXED − LIB1 (UNF); H4 META − MATCHED (MOTIF4); H5 META − ADAPT_FIXED (ALL); H6 META − RANDOM_STRATEGY (ALL);
H7 META − FRESH_META (ALL); H8 META − LIB_RANDOM (ALL); H10 META − LIB1 (MOTIF4). Supported = Holm-significant at 0.05
AND mean >= delta. Non-inferiority: H3 META vs BASE (UNF), H3b ADAPT_FIXED vs BASE (UNF): supported if one-sided 95% LCB > −delta.
H9 (compounding): (META − MATCHED, ALL) at G3 minus at G1, supported if LCB > 0. H11 META_LITE − META: descriptive only.
Verdict: ADAPTIVE_BEATS_MATCHED_COMPUTE_ON_UNFAMILIAR if H1 or H1b; else HARM_REMOVED_BUT_COMPUTE_EXPLAINED if
(H2 and H3) or (H2b and H3b); else HARM_REDUCED_NOT_REMOVED if H2 or H2b; else NO_EFFECT. Descriptive (no test): strategy
choices, promotions/retirements per generation, library sizes, META_LITE trigger rate, compute per arm.

## Ladder mapping (no level is awarded from documentation)
L1 solver improvement at matched compute = H1/H1b. L2 improver improvement = H5 and H6 (does strategy selection beat the
fixed human combination and random choice?) AND H1. L3+ (meta-improver improves; recursive causal chain) is NOT tested
as a confirmatory claim here; META_LITE vs META (H11) is descriptive. L6 transfer = H1/H1b are on unfamiliar tasks.

## Prediction stated before seeds (from the dev pilots, seeds 2101–2108)
H1 and H1b FAIL by a wide margin (pilot means −0.69 to −0.73): strategy search costs ~2.0–2.6M ops per world vs ~0.13M
for LIB-1, so the matched budget is ~30x B. Expected verdict: HARM_REDUCED_NOT_REMOVED or NO_EFFECT.

## Sample size
N = 32 worlds. Largest pilot per-world SD among secondary contrasts was 0.114 (H3); for delta 0.05, one-sided alpha 0.05,
power 0.8: n = ((1.645+0.84) x 0.114 / 0.05)^2 = 32.

## Seeds
drand mainnet (chain 8990e7a9…b2ce) round **6740067** (publishes at 2026-12-18T22:30:30Z, after this file is committed and pushed).
seed_i = int(sha256(randomness + ":arx:" + i)[:8], 16) + 20,000,000, i = 0..31, via code/derive_seeds_arx.py, which
requires >= 2 agreeing relays of 4 (fixes LIB-1's single-relay derivation). Dev seeds 2001–2999 are disjoint.

## Exclusions, stopping, failure
No exclusions planned. A world that crashes is re-run once; if it crashes again it is reported as missing and the
analysis runs on the rest (reported). No interim looks; the analysis runs once on all completed worlds.

## Verification
verify_arx.py: V1 code hashes below, V2 this file's hash, V3 seeds (>=2 relays online), V4 raw/config, C1–C8 capability
identity, promotion/retirement evidence, ancestry, compute accounting, held-out separation, task identity, invocation and
fallback; V5 analysis recomputation; V7 raw lock with a post-lock drand audit round; V6 re-execution of a sample drawn
from that audit round; 10 forgeries + 1 untampered control. A PASS is consistency/reproducibility, not scientific validity,
and not an independent replication.

## Deviations already known
D1 Public substrate, not the RSI-X engine. D2 META_LITE and the H2b/H3b contrasts were added after dev pilot 1 (disclosed).
D3 Dev pilot 2 worlds 2107/2108 started after the task-fingerprint field was added; 2105/2106 ran without it (dev only).
D4 Matched-compute convention copied from LIB-1: improvement ops amortized over the n_test test tasks of one world.
D5 Known design weakness, stated before seeds: META scores strategies by meta-probe solves at fixed B, which ignores
improvement compute and is half training-motif tasks, so META's inner objective is NOT the confirmatory estimand
(unfamiliar solves at matched compute). This is the PS1 finding (b731b1, la-dev-b731b1 @ 978e648) one level up and predicts H1 failure.

## Frozen code (sha256)
3a27c4151beec3f490e08c1155f24024e406b772c15ee3b7e5e1cd4eb583fbda  code/analyze_arx.py
8a3564c347026bfb2c438561c8f376420e309a1b4ee1472f100bace60b280b1d  code/arx.py
8b130236d60ba94eec423240cfa3e307e7700b6282e81a2c6b7be7f535793b62  code/derive_seeds_arx.py
310aa5e562966134a0a8a9232a20e890c6e385bb0f5b13490e6dc5df7268a7e5  code/diag.py
07597599434caa314dce99d7adc6a6b325356c5c11044c8905f4949521153fd7  code/raw_lock.py
904770079dbabec85cca499b8907f35887c9053f07b8feef363aa77dd640444a  code/test_arx.py
5f401883d9c1a23377f8e5c301903d62c78cf1406bfe985abcdbd891a9f86226  ../../code/lib1.py
a576b3bc95fd85302b71c4890e39b2a055d9751f6bb64ee136a51c76e5f1206f  config: code/CONFIG.json
