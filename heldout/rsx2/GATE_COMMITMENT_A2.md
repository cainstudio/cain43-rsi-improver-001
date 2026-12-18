# RSX-2 gate batches G1–G5 (Amendment A2): commitment (0aa395, 18 Dec 2026)

Built under the rule whose hashes were published **before any probe**, at `94fc2aa` (`heldout/rsx2/GATE_RULE_BEFORE_PROBE_A2.md`). Amendment A2 is approved by the project owner and in force. Only 0aa395 has opened these files. They stay on the project server and never go to the cloud server. Each batch is opened only by the gate evaluation for its own generation.

## Counts (whole build, nothing dropped)

| Step | Count |
|---|---|
| candidates, Random(20261224) | 3000 |
| excluded before probing: in one of FINAL's 37 families | 244 |
| excluded before probing: behaviour equal to an RSX-2 kept task | 5 |
| excluded: constant output / erroring / behaviour duplicate | 350 / 0 / 1213 |
| distinct candidates probed | 1188 |
| reachable at 30,000 operations (removed: no headroom) | 342 |
| **reachable at 120,000 and not at 30,000 (kept)** | **228** |
| flagged dev-equivalent by frozen `dev_equiv.py` | 0 |
| families among the kept | 163 |

## Batches (whole families, disjoint from each other and from FINAL)

| Batch | Tasks | Families | Integer / list outputs | Category C | Shortfall |
|---|---|---|---|---|---|
| G1 | 20 | 15 | 18 / 2 | 0 | 0 |
| G2 | 20 | 17 | 13 / 7 | 0 | 0 |
| G3 | 21 | 14 | 17 / 4 | 0 | 0 |
| G4 | 21 | 14 | 14 / 7 | 0 | 0 |
| G5 | 23 | 13 | 17 / 6 | 0 | 0 |

The rule places whole families, so a batch can pass 20 when its last family is large. 90 kept families were left unassigned once all five batches reached 20. They are not used.

**Gate condition 5 has nothing to test on.** The recorded-only shortcut test found **no category-C tasks** in any batch. Gate condition 5 (adversarial: Y on batch k's category-C tasks) is therefore empty on every batch, the same as in RSX-2 FINAL (0 category C). How the preregistration treats an empty condition 5 (vacuous pass, or an amendment) must be decided **before** any gate runs. That decision belongs to the preregistration owner and the project owner, not to this commitment.

## Committed file hashes (sha256)

| File | sha256 |
|---|---|
| `rsx2g_pool.py` | `931b3dd3dab05b923eda6064e9ef2a2161337b549986051784947d96933fa84f` |
| `rsx2g_probe_specs.py` | `4f35835de7e0cc23bf92997f9f0f6b1810f9b74426f5befed1d64e40833eeb04` |
| `rsx2g_select.py` | `d7faf4de7f08275f3c025c53dcd807287585c692650fbf445565cd3cd9b172e3` |
| `rsx2g_dedup_ids.json` | `15b983d6cd565c7d8f7a62395f28ece193ef890975a7d6739c0882a431a76db7` |
| `rsx2g_dedup_report.json` | `4cdf70bf049480792caaed298d52da006c78ad6664008b361691e98a93481dbc` |
| `rsx2g_reach_30000.jsonl` | `260b06bf2a047e66b076bf105600a9e10c87f22395659469d2d004592dbb6b76` |
| `rsx2g_reach_120000.jsonl` | `0211c1c11aaa82b00c2d7de212852c76414ff23834b72a2f5a68c94b716c5e7b` |
| `rsx2g_kept_ids.json` | `f8c2741dd2496d038caff2f28db2673d29eefe91b3d54759c04240ba334a3d3d` |
| `rsx2g_devequiv.jsonl` | `31b41573ed8973eb5017ecc24f8c9218374be62f88f543ad916d9d3bcd640c3c` |
| `rsx2g_sets.json` | `8c08c4f00fbca40b6c8b8ebbf5d7c82607d24a7383a996cc327916cadbbcaa73` |
| `rsx2g_report.json` | `d34a9886eb757ce00849134b5c8fd145a9302df008e326b07ec150157cf9d6e0` |

Tools were run black-box from sha-checked copies: `reach_w.py` 86c7204c…, `strategy_w.py` bbe0cf43…, `dev_equiv.py` 86d1bb71…, each under a 300 MB memory cap at low priority beside ITI-1. The pool, probe and selection scripts match the hashes published at 94fc2aa.
