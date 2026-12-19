# RSI-X research overview

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · FULL RSI: NOT ESTABLISHED**

RSI-X asks whether an improver can get better at improving itself. Concretely: can it discover, evaluate, select and inherit changes to its own improvement procedure, so that each generation makes more validated improvements per unit of compute than the last? The work runs on the CAIN-42 Los Angeles node's public research substrate: synthetic list-program tasks, Python stdlib only. The private Miami engine was not accessible and is not covered.

## The loop and where each part stands

| Stage | What exists | What the evidence says |
|---|---|---|
| Improve the solver | `engine/improver2.py` (G0 improver) | Beats no improvement by +0.113 [+0.076, +0.149] on 32 paired seeds ([E08](EVIDENCE_INDEX.md#e08-ps1-objective-repair-r1-r3-why-calibration-failed-re-judging-known-effect-gate-controls-gate-operating-characteristics)) |
| Improve the improver | `engine/improver3.py` (meta-round, hypotheses H1–H10, learned weights); LIB-1 library; ARX-1 META | No change survived a valid equal-compute test. ARX-1 META −0.688 vs matched search; LIB-1 inconclusive ([E03](EVIDENCE_INDEX.md#e03-lib-1-inherited-compression-library-vs-equal-compute-search-preregistered-drand-seeds-32-worlds), [E05](EVIDENCE_INDEX.md#e05-arx-1-adaptive-meta-strategy-meta-vs-matched-compute-search-preregistered-32-worlds)) |
| Evaluate and promote | 2-seed gate (PS1); sequential 8/16/32 gate (PS2) | The 2-seed gate accepts 27.5% of null changes; the sequential gate accepts 3.2% at 5–13× cost ([E08](EVIDENCE_INDEX.md#e08-ps1-objective-repair-r1-r3-why-calibration-failed-re-judging-known-effect-gate-controls-gate-operating-characteristics)) |
| Improve how it evaluates (second order) | Two-stage RECHECK meta-judge | Development pilot running ([E09](EVIDENCE_INDEX.md#e09-ps2-original-vs-two-stage-recheck-meta-judge-at-equal-product-runs-sequential-promotion-gate-independent-audit-seeds)) |
| Inherit | LIB-1 library lineage; improver3 carries learned weights | Lineages re-execute byte-identically; no beneficial inheritance shown ([E04](EVIDENCE_INDEX.md#e04-lib-1-non-author-forensic-review-and-verifier-red-team)) |

## Human versus machine authorship
Every mechanism above was **designed by Claude sessions working on the owner's briefs**: improver3's hypotheses, the gates, LIB-1, ARX-1, the RECHECK judge. Machine-generated content so far is limited to:
- library entries LIB-1 found inside its human-written template;
- edits improver3 proposed from its human-written hypothesis list.

Neither counts as autonomous invention.

## The unexplained /root/RSI-X harness
A G0–G10 harness of unknown authorship appeared on the host on 18 Dec. It is published in [`RSI-X/experiments/local-RSI-X-provenance-unknown/`](RSI-X/experiments/local-RSI-X-provenance-unknown/PROVENANCE.md) as **UNVERIFIED**, with its timeline and an audit. Its numbers support no status until it is reproduced.

## Related CAIN-42 work
Earlier CAIN-42 RSI studies on other engines are indexed in the program-wide atlas (`cainstudio/cain42-rsi-evidence-atlas`). Those studies are not RSI-X.
