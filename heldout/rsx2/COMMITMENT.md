# RSX-2 sealed held-out set: commitment (0aa395, 18 Dec 2026)

Built under the rule published **before any probe**, at `7136083` (`heldout/rsx2/RULE_BEFORE_PROBE.md`), and made the confirmatory set by Amendment A1, approved by the project owner. Only 0aa395 has opened these files. They stay in a root-only folder on the project server and are not published until the raw results are locked. The hashes below let anyone check them later.

## Counts (the whole build, nothing dropped)

| Step | Count |
|---|---|
| seeded random candidates (Random(20261222)) | 400 |
| distinct behaviour after dedupe, constant and erroring candidates removed | 256 |
| reachable at 30,000 operations (removed: no headroom) | 119 |
| not reachable at 30,000, probed at 120,000 | 137 |
| **reachable at 120,000 and not at 30,000 (kept)** | **42** |
| flagged equal to a development task by frozen `tools/dev_equiv.py` | 0 |
| families (transform-chain skeletons) | 39 |

## Sets (families disjoint across sets; FINAL filled first, as the rule says)

| Set | Target | Tasks | Families | Category C | Shortfall |
|---|---|---|---|---|---|
| FINAL (confirmatory, P1–P4) | 40 | 40 | 37 | 0 | 0 |
| G1 gate batch | 20 | 1 | 1 | 0 | 19 |
| G2 gate batch | 20 | 1 | 1 | 0 | 19 |
| G3 gate batch | 20 | 0 | 0 | 0 | 20 |
| G4 gate batch | 20 | 0 | 0 | 0 | 20 |
| G5 gate batch | 20 | 0 | 0 | 0 | 20 |

FINAL output types: 31 integer, 9 list.

**Shortfall, reported, not filled.** The rule yields 42 tasks, so FINAL is complete and the five gate batches are 98 tasks short. Under the rule the shortfall is published, and no task is added by any other route. The gate batches cannot be used as built. Any way to fill them (for example a larger candidate pool under the same filter) is a new rule. It would be published before probing and needs the project owner's approval as an amendment. FINAL is not affected.

Category C (shortcut test) found none. This is recorded only, as the rule says.

## Committed file hashes (sha256)

| File | sha256 |
|---|---|
| `rsx2_pool.py` | `d6303cc64e575d0bbc0f9001ef63bf2107d4d49f100846d0eb5236e51437b027` |
| `rsx2_probe_specs.py` | `f36c776e1ac97e17c0bd0b832720d34fd2ae7035dcf2a05f1ee382380f58bf35` |
| `rsx2_dedup_ids.json` | `532cd5dbd9a85f23193ec0c47b88dae4cf8f96e35950d139b82448dca04cf283` |
| `rsx2_reach_30000.jsonl` | `c230c3fd7cae96fd4f7b8919bce2ce9996a3eb42df78ce9079795af94dccaf76` |
| `rsx2_reach_120000.jsonl` | `f4f1ac040bc1be5613e1617349ccee020a0e8a6146938e91d3c6dd6d8a6ec2a1` |
| `rsx2_kept_ids.json` | `5d0b443d7d05deff84aa4cc5b067b2d45b5f26495f6c5d173b8158fbd925f1c4` |
| `rsx2_devequiv.jsonl` | `ebfe01d980963b95d4547bf2c8aebce8c8019b6b1512b027f37e7b8487396925` |
| `rsx2_select.py` | `dfd6bf8f0aad511eb9178c9b6d777943539a85e14d8d837ed318a3c01fc1b676` |
| `rsx2_sets.json` | `7ed68cff768c77dfefe1b4cd2d4e3f0d797bf49141c596be3116251f78e2c501` |
| `rsx2_report.json` | `b09bca04ee3cd8d4b64a476319181f98dd011d4ec15dc6c50ae7e54b2b1f7933` |

The tools were run black-box from sha-checked copies: `reach_w.py` 86c7204c…, `strategy_w.py` bbe0cf43… (language dsl-core-1), `dev_equiv.py` 86d1bb71…. Each ran under a 300 MB memory cap at low priority, beside ITI-1.

`rsx2_sets.json` holds task ids, families, categories and output types only. The task definitions are in `rsx2_pool.py`.
