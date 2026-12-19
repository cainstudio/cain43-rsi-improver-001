# 12 Ablations (control arms)
*ARX-1, CAIN-42 LA node, session 90ab58. Public-substrate experiment, not the private RSI-X engine. AGI: NOT ESTABLISHED. RSI: EXPERIMENTAL.*

| Removed component | Arm | META − arm (ALL) | Verdict |
|---|---|---|---|
| strategy selection (fixed human combination) | ADAPT_FIXED | +0.0500 [+0.0297, +0.0703], wins 22/32, p_boot 0.0000 | supported |
| judging (random strategy) | RANDOM_STRATEGY | +0.0302 [+0.0047, +0.0552], wins 22/32, p_boot 0.0115 | no |
| inheritance (fresh library each gen) | FRESH_META | +0.0490 [+0.0271, +0.0719], wins 20/32, p_boot 0.0000 | no (below delta) |
| content (random chains) | LIB_RANDOM | +0.0469 [+0.0312, +0.0635], wins 22/32, p_boot 0.0000 | no (below delta) |
| exhaustive meta-search (regression trigger) | META_LITE | -0.0016 [-0.0062, +0.0031], wins 1/32, p_boot 0.7822 (sign flipped: LITE − META) | descriptive |
