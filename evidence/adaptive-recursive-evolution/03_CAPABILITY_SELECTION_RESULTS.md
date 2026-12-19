# 03 Capability selection results (E1)
*ARX-1, CAIN-42 LA node, session 90ab58. Public-substrate experiment, not the private RSI-X engine. AGI: NOT ESTABLISHED. RSI: EXPERIMENTAL.*

Unfamiliar-task solve rate by generation (G0..G3), 32 worlds:

| arm | G0 | G1 | G2 | G3 |
|---|---|---|---|---|
| BASE | 0.282 | 0.282 | 0.282 | 0.282 |
| MATCHED | 0.756 | 0.819 | 0.894 | 0.932 |
| LIB1 | 0.257 | 0.241 | 0.240 | 0.238 |
| ADAPT_FIXED | 0.254 | 0.250 | 0.250 | 0.251 |
| META | 0.260 | 0.244 | 0.245 | 0.244 |
| RANDOM_STRATEGY | 0.240 | 0.246 | 0.251 | 0.254 |
| FRESH_META | 0.260 | 0.263 | 0.272 | 0.275 |
| LIB_RANDOM | 0.259 | 0.259 | 0.254 | 0.279 |
| META_LITE | 0.260 | 0.244 | 0.245 | 0.238 |
| MATCHED_LITE | 0.756 | 0.812 | 0.866 | 0.895 |

| Contrast at G3 | Result | Preregistered verdict |
|---|---|---|
| H1 META − MATCHED (unfamiliar), primary | -0.6883 [-0.7078, -0.6695], wins 0/32, p_boot 1.0000 | not supported |
| H1b META_LITE − MATCHED_LITE (unfamiliar), primary | -0.6570 [-0.6813, -0.6320], wins 0/32, p_boot 1.0000 | not supported |
| H2 META − LIB1 (unfamiliar) | +0.0055 [-0.0031, +0.0148], wins 6/32, p_boot 0.1262 | not supported |
| H2b ADAPT_FIXED − LIB1 (unfamiliar) | +0.0125 [-0.0063, +0.0344], wins 15/32, p_boot 0.1166 | not supported |
| H3 META vs BASE non-inferiority (margin −0.05) | -0.0383 [-0.0594, -0.0188], wins 3/32, p_boot 1.0000 | not supported (LCB below −0.05) |
| H3b ADAPT_FIXED vs BASE non-inferiority | -0.0312 [-0.0531, -0.0125], wins 1/32, p_boot 0.9999 | **SUPPORTED** |

Fallback activity: in the final ADAPT_FIXED arm, a mean of 23.9
of 200 test tasks per world were solved in the plain phase without touching the library.

**Reading:**
- No adaptive arm beats plain search at matched compute (both primaries fail by about 0.66–0.69).
- ADAPT_FIXED (cost gate + retirement + fallback) is **non-inferior to no library** on unfamiliar tasks (H3b), which LIB-1 was not. But its gain over LIB-1 (+0.0125) is below delta and not significant.
- The harm is reduced, mostly by keeping the library tiny (about 1 entry). It is not removed.
