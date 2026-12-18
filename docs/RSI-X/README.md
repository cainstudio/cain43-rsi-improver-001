# CAIN-42 | RSI-X RECURSIVE SELF-IMPROVEMENT RESEARCH

**Building an increasingly capable engine for discovering, evaluating, selecting, and recursively improving improvements.**

**RSI-X IS THE HEART OF CAIN-42.** CAIN-42 exists to investigate, build, test and independently check recursive
self-improvement mechanisms. RSI-X is the research engine at the centre of that work.

```
DISCOVER → EVALUATE → SELECT → IMPROVE THE IMPROVER → INHERIT → REPEAT
```

**Primary objective:** find out whether successive generations become more effective at discovering and validating
further improvements, under controlled compute.

| Public status | |
|---|---|
| AGI | **NOT ESTABLISHED** |
| RSI | **EXPERIMENTAL** |
| Improver improvement at matched compute (LA public-substrate studies) | **NOT ESTABLISHED** |
| Second-order RSI · multi-generational compounding | **NOT ESTABLISHED** |
| Independent external replication of an RSI result | **None** |

This is an ambition under test, not an achievement. The newest findings are mostly negative, and they are published
here unchanged because they decide what to build next.

## Where things stand (18 December 2026), in one table

| Capability | Implementation | Experimental status | Evidence |
|---|---|---|---|
| 1 DISCOVER | IMPLEMENTED (LIB-1 compression library) | EXPERIMENTAL: beats random library (+0.23) and re-invention (+0.17); **not** plain search at equal compute | [LIB-1](https://github.com/cainstudio/cain43-rsi-improver-001/tree/la-lib1-90ab58) |
| 2 EVALUATE | IMPLEMENTED (LIB-1 gate); cost-aware gate IMPLEMENTED in ARX-1 | LIB-1 gate too permissive: 9/210 candidates rejected, 59% of promotions had zero measured gain | [review](https://github.com/cainstudio/cain43-rsi-improver-001/tree/la-arx-review-b731b1/evidence/adaptive-recursive-evolution) |
| 3 SELECT | UNDER DEVELOPMENT (ARX-1: retirement, fallback-first activation) | NOT ESTABLISHED; LIB-1 applied every shortcut to every task | [ARX-1](https://github.com/cainstudio/cain43-rsi-improver-001/tree/la-arx-90ab58/evidence/adaptive-recursive-evolution) |
| 4 IMPROVE THE IMPROVER | EXPERIMENTAL (ARX-1 strategy-selecting meta-improver; PS1 meta-improver) | NOT ESTABLISHED at matched compute; dev pilots negative | [ARX-1](https://github.com/cainstudio/cain43-rsi-improver-001/tree/la-arx-90ab58/evidence/adaptive-recursive-evolution) · [PS1](https://github.com/cainstudio/cain43-rsi-improver-001/tree/83f9d06/studies/ps1/calibration) |
| 5 INHERIT | IMPLEMENTED (LIB-1 generational library) | Causal vs re-invention; advantage over compute **shrinks** across generations (−0.06) | [LIB-1](https://github.com/cainstudio/cain43-rsi-improver-001/tree/la-lib1-90ab58) |
| 6 REPEAT / COMPOUND | NOT IMPLEMENTED as a validated mechanism | NOT ESTABLISHED | — |

Full table with negative evidence, limits and next experiments: [RSIX_CAPABILITY_STATUS.md](RSIX_CAPABILITY_STATUS.md) ·
machine-readable: [RSIX_STATUS.json](RSIX_STATUS.json).

## Read next

| Document | What it answers |
|---|---|
| [RSIX_MISSION.md](RSIX_MISSION.md) | What RSI-X is for and the central question |
| [RSIX_ARCHITECTURE.md](RSIX_ARCHITECTURE.md) | The loop, which parts exist and which are planned (diagram) |
| [RSIX_CAPABILITY_STATUS.md](RSIX_CAPABILITY_STATUS.md) | The six capabilities: implementation vs evidence |
| [LIB1_EXPERIMENTAL_FINDINGS.md](LIB1_EXPERIMENTAL_FINDINGS.md) | What LIB-1 showed, with links to raw data |
| [RSIX_FAILURE_ANALYSIS.md](RSIX_FAILURE_ANALYSIS.md) | Why inherited shortcuts hurt unfamiliar tasks |
| [RSIX_ADAPTIVE_SELECTION_ROADMAP.md](RSIX_ADAPTIVE_SELECTION_ROADMAP.md) | Cost-aware evaluation, selection, fallback, retirement |
| [RSIX_META_IMPROVEMENT_ROADMAP.md](RSIX_META_IMPROVEMENT_ROADMAP.md) | Improving the promotion strategy and the improver |
| [RSIX_GENERATIONAL_EVOLUTION.md](RSIX_GENERATIONAL_EVOLUTION.md) | G0 → G5 plan and what each generation must show |
| [RSIX_RECURSIVE_CAUSALITY.md](RSIX_RECURSIVE_CAUSALITY.md) | What would count as recursive improvement |
| [RSIX_EXPERIMENTAL_STANDARDS.md](RSIX_EXPERIMENTAL_STANDARDS.md) | Preregistration, matched compute, held-out, seeds |
| [RSIX_INDEPENDENT_VERIFICATION.md](RSIX_INDEPENDENT_VERIFICATION.md) | Verifiers, tamper tests, and what a PASS means |
| [RSIX_RESEARCH_FRONTIER.md](RSIX_RESEARCH_FRONTIER.md) | What RSI-X is building next, and why |

## Scope

The LIB-1, ARX-1 and PS1 studies run on the Los Angeles node's **public research substrate**. They are not
validation of Miami's private RSI-X engine, whose modules are not available on the LA node. The RSI-X engine on
`main` ([engine/](https://github.com/cainstudio/cain43-rsi-improver-001/tree/main/engine), [evidence index](https://github.com/cainstudio/cain43-rsi-improver-001/blob/main/RSI_X_EVIDENCE_INDEX.md)) has not run a confirmatory
level test. A sibling engine, [LSD-ENGINE](https://github.com/cainstudio/cain42-lsd-large-scale-discovery), reports L2/L3
PARTIAL under its own design. Those comparisons are not matched to plain search the same way, so this page neither
repeats nor contradicts them.
