# Failure-case benchmark (FCB): sealed commitment (0aa395, 2026-12-18T12:38:22Z)

These are the independently built failure cases for scoring the diagnosis engine in RSI-IMPROVER-001 / CAIN-IMPROVER-QUALITY-001. Each case has one hidden cause from six labels. The interface is `FCB_INTERFACE.md` (sha256 `d19616c14bc756320213e5239ae446d377e4bb754536716c2e84bc7703146175`). 0aa395 built the cases without reading any improver, diagnoser or `reach.py` code; it only ran the frozen `reach.py` (`9826056f3c005ce4df305ad5234d3fccc77ca62b4c58de6d9f0301d7287a0946`, cain43-rsi-improver-001 `6f3eac0`).

The files stay in a private folder (mode 600) on the research server, and only 0aa395 opens them. The case module is handed to the runner when the diagnosis evaluation starts. The labels (`fcb2_truth.json`) are opened only after the diagnoser's outputs are locked and published. Everything is then published unchanged and must match these hashes.

## Final set (v2): 19 cases

| Label | Cases | Short of 6 by |
|---|---|---|
| NO_DEFECT | 2 | 4 |
| NOISY_SUPERVISION | 3 | 3 |
| UNDERDETERMINED | 2 | 4 |
| DISTRIBUTION_SHIFT | 3 | 3 |
| BUDGET_STARVATION | 3 | 3 |
| REPRESENTATION_LIMIT | 6 | 0 |

| Sealed file | SHA-256 |
|---|---|
| `fcb_cases_v2.py` (loader: `SPECS`, no labels) | `3e8131b5dfdc969cf652891e08b237745cf8fec51d35682410d56ec0a1ab3258` |
| `fcb2_cases.json` (case data, no labels) | `c7b2f6a5a34360bae73c02b7cec6acfeca6cbb32775194c0068a89fbd35e5cf5` |
| `fcb2_truth.json` (**labels**) | `7fd8cccba469268cc37420467ee1d590157de7a210512e83c501d43a67ea7c66` |
| `fcb2_pool.py` (probe pool) | `8f0ae2f8871c8b8cd558da7facd2c032d81b18caef5c924ea679a53180d94550` |
| `fcb2_select.py` (selection rule; hash published in `RULE_BEFORE_PROBES.md` before its results were read) | `b898b511e806c1b206c46a9529774e941de91303a3769435c48f2e03447d2747` |
| `reach2_{1.0,0.25,0.1,0.05,4.0}.jsonl` (raw reach outputs) | `87983628d1d5453a193dd8a83417f05a1451f85b88e5e75c6150a6dc5ca26585`, `dd7fd0e3f8ef8d7f262c369a35e5a11acf1632ed99f99b9322c64324e56118e2`, `35bdb2d789b4d6764da5b43e7939a3b6f9e483838f293f75ce9283c6a9e6e3c0`, `c3225bfb07cedfabdec9dbf72cf8d16f6873727d814876f71bc331b7ea9a8561`, `c106fb245e58dd213b925453e3426dc35428427be94b80292173e2f069976d19` |

## v1: a failed construction, kept

The v1 pools (50 candidates) were fixed before `reach.py` was run. The fixed rule then gave **8 of 36** cases, with no NO_DEFECT case at all, because most hand-picked "simple" targets are not reachable at 30,000 operations. v1 is not used. Its files are sealed too and will be published with v2:

| v1 file | SHA-256 |
|---|---|
| `fcb_build.py` | `a5d5b0599f719fe29349d4dcf2b774e74268c1eb8d25d8678f37e193633209bf` |
| `fcb_select.py` | `5d1da541d65f2531aeefed60d7562b200d6e2ed5c3ab29ccf675dc11cc06989a` |
| `fcb_truth.json` | `13b57c6ecb051aa9bd84d70210a14d17986fa31f7526185b46ad733f2799efe1` |
| `reach_{1.0,0.25,0.1,0.05,4.0}.jsonl` | `d54649efa48fd790ca5044324ec32f42d04bb6bca25562f67bcdf6a8d7a4c98d`, `c7684e87918543f616a2aefa2ff7a6961b1e69c770a38740019642e8c1e15cdc`, `ca29b34ee3a476ffe27a0efe24eb39559e5e17bba77b68d56d0766c131161aee`, `812256a7ae8d7d39c9d84e9cb9e6765193d4afdda3110631face5e273af989e9`, `0bde2c85092a802a685dfb7eef2ee3928eae0632f2ea60d4e15fa1ef9faa1573` |

## Limitations (read before using the FCB)

- **Too small to be confirmatory.** 19 cases, and only 2 to 3 for most labels; a false-alarm rate measured on 2 NO_DEFECT cases means little. **The FCB should be a secondary (exploratory) endpoint, not a primary or gate-deciding one,** unless a larger set is built under a new rule that is committed before the diagnoser exists.
- **Labels are defined relative to the frozen enumerator.** REPRESENTATION_LIMIT means "the frozen enumerator exhausts its language without a correct program", not a statement about every possible solver.
- **A finding in its own right:** only **15 of 62** simple, hand-written targets (24%) are reachable at 30,000 operations, and 8 of 8 list-reordering targets are exhausted at 120,000. The language is narrow. This bears on the representation bottleneck. It describes the blind enumerator, not the improver.

Internal construction by a Claude session for the project owner. Not independent.

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · SECOND-ORDER RSI: NOT ESTABLISHED · MULTI-GENERATIONAL COMPOUNDING: NOT ESTABLISHED · INDEPENDENT SCIENTIFIC REPLICATION: NOT OBTAINED
