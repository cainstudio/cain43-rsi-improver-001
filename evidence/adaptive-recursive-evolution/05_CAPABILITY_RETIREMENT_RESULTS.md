# 05 Capability retirement results (E2)
*ARX-1, CAIN-42 LA node, session 90ab58. Public-substrate experiment, not the private RSI-X engine. AGI: NOT ESTABLISHED. RSI: EXPERIMENTAL.*

| arm | promoted/gen | retired/gen | active size by gen |
|---|---|---|---|
| LIB1 | [2.40625, 2.375, 1.96875, 1.4375] | [0, 0, 0, 0] | [2.40625, 4.78125, 6.75, 8.1875] |
| ADAPT_FIXED | [0.625, 0.375, 0.21875, 0.21875] | [0, 0.0625, 0.09375, 0.25] | [0.625, 0.9375, 1.0625, 1.03125] |
| META | [2.03125, 2.03125, 1.71875, 1.21875] | [0, 0, 0, 0.71875] | [2.03125, 4.0625, 5.78125, 6.28125] |
| META_LITE | [2.03125, 2.03125, 1.71875, 1.375] | [0, 0, 0, 0.25] | [2.03125, 4.0625, 5.78125, 6.90625] |

All 79 retirements, each with its leave-one-out evidence: [CAPABILITY_RETIREMENT_RESULTS.json](CAPABILITY_RETIREMENT_RESULTS.json). The
verifier checks every retirement against its evidence (C3).

**Reading:** retirement works mechanically (history is kept, the decisions are reproducible). Library size stays near 1 in ADAPT_FIXED,
versus 8.2 in LIB1. But retirement plus the cost gate removes useful familiar-task capabilities along with harmful ones,
and leave-one-out is the single most expensive component (65% of META's compute in the dev audit).
