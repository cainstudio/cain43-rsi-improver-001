# 00 · PS1 calibration: forensic audit of the claims made about it

Scope: the PS1 public research substrate on the LA node. This is not the private RSI-X engine. Everything here is **development evidence**. The calibration's 2 post-fix lineages are not, and will not become, confirmatory evidence.
Sources: `studies/ps1/calibration/` (commits 978e648 and 83f9d06), `engine/improver3.py`, `studies/ps1/exp1.py`, and the follow-up R1 here (`raw/R1_rejudge.json`, code `studies/ps1/rejudge.py`).

| # | Claim made about the calibration (as listed in the owner's directive) | Checked against raw records and code | Verdict |
|---|---|---|---|
| 1 | Two calibration lineages | `calib2-0`, `calib2-1` after the runner fix, plus `calib-1_PRE_FIX` (pre-fix, kept, not comparable) | **true** |
| 2 | 18 gated generations, zero promotions | 3 arms × 3 generations × 2 lineages: 12 REJECTED, 6 NO_CHANGE, 0 ACCEPTED | **true** |
| 3 | All final improvers identical to G0 | Behaviour hash (genome without the meta-state H) equals G0 for all 6 final improvers. HYP arms differ from G0 only in the carried meta-state H | **true** (behaviourally) |
| 4 | Inner judge approved 11 of 48 | 11 of 48 `meta3_round` entries have `accepted: true` | **true**, but these are only **4 distinct changes**: "margin → 0 on G0" was approved 7 times |
| 5 | None of the 11 passed the gate | true. The 4 distinct changes faced 4 distinct gate tests (mean differences −0.021, 0.000, −0.094, 0.000 for margin→0; others −0.167, −0.094) | **true** |
| 6 | Extra-search and one-shot controls beat G0 (0.354 vs 0.271) | calib2-0: EXTRA_SEARCH IN 0.354 vs G0 IN mean 0.271. calib2-1: 0.271 vs 0.146. These controls spend more compute, so this is expected and is not evidence about self-improvement | **true** (n=2, descriptive) |
| 7 | "Reducing the internal acceptance margin to zero approximately doubled the judge's score" | The edit sets the **improver's** `M.margin` (its acceptance margin for solver edits) to 0. The judge's score is solves + 0.25 × efficiency on 12 instances. Recorded jumps: 2.11→3.03, 4.13→8.09, 2.11→3.03, 1.02→3.04, i.e. +1 to +4 solved judge instances | **partly**: "doubled" fits one case |
| 8 | "The judge rewards accepting more changes while the gate measures downstream solvers" (the mechanism stated in 978e648) | **False, retracted in 83f9d06.** The judge also measures the downstream solver, on a smaller sample: 12 instances, 1 seed, a 250k cap. See 01 | **retracted** |
| 9 | "The outer gate found no improvement from the approved edits" | True of the gate's decisions. **But R1 shows margin→0 has a real positive effect** of +0.043 [+0.006, +0.080] at gate settings with 32 seeds. The gate rejected it 4 out of 4 times | **the gate's verdict was a false negative** (see 01, 02) |

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
