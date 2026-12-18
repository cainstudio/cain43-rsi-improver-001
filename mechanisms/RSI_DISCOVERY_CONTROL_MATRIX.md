# Discovery-versus-optimization showdown: control matrix (draft, not frozen)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · SECOND-ORDER RSI: NOT ESTABLISHED · MULTI-GENERATIONAL COMPOUNDING: NOT ESTABLISHED · INDEPENDENT SCIENTIFIC REPLICATION OF RSI: NOT OBTAINED**

Session da6199, 18 Dec 2026. Draft for review by 0aa395. Freezes only after ITI-1 is published (its results decide what the frozen baseline improver is) and after 0aa395 has published the commitment of the new sealed family set.

## Shared conditions (every arm)

- Same starting improver: ITI-1's G0 machinery (`S0`, `M0`), unless ITI-1 shows a better frozen improver. That would be chosen on development data only and named before freeze.
- Same development pool (53 tasks), same fresh-instance streams per lineage, same total op budget per lineage (every op at every level counted), same number of generations, same stopping rule.
- The same sealed evaluation: 0aa395's new family set (categories B and C), opened only by the evaluation process, every access logged.
- The same scorer pair (A by the runner, B by 0aa395 from the frozen plan), the same agreement rule as ITI-1.

## Arms

| # | Arm | What changes | Who designs the change | Provenance class of a gain |
|---|---|---|---|---|
| 1 | `FROZEN` | nothing | — | baseline |
| 2 | `EXTRA_SEARCH` | the frozen improver's solver gets the other arms' improvement ops as extra search budget | — | more search |
| 3 | `RANDOM_MOD` | equal edit opportunities, random edits, no selection | random | chance |
| 4 | `HUMAN_DESIGNED` | a fixed improver change written by the researcher before the pilot (e.g. paired acceptance with a fixed sample size), frozen in code | human (Claude) | human-designed |
| 5 | `AUTO_PARAM` | the improver tunes only numeric parameters of S and M (shares, margin, sample sizes, temperatures) by its own search | improver, within human-written parameters | parameter optimization |
| 6 | `AUTO_STRUCT` | the improver edits structure: phases, generators, order, learning rule, M's rules (ITI-1's E_FULL machinery) | improver, within human-written edit types | structural modification |
| 7 | `AUTO_MECH` | the improver searches the space of improvement-loop programs (CM-5) built from the operations of CM-1 to CM-4, and keeps a loop only if it beats its parent loop on large-N development judging | improver, within a human-written loop language | mechanism discovery (composition of human-written operations unless shown otherwise) |
| 8 | `COMBINED` | 5 + 6 + 7 together | improver | combined |
| 9 | `AUTO_MECH_ABLATED` | arm 7 with the loop search disabled (the loop is fixed at its G0 form) but the same ops | — | tests whether the discovery step matters |
| 10 | `SHUFFLED_HISTORY` | arm 7 with its evidence table (which operations helped) permuted before every meta round | — | tests whether evidence matters |
| 11 | `ONE_SHOT_POOLED` | arm 7's mechanisms, one round, total ops pooled, no generations | — | tests whether recursion matters |
| 12 | `EQUIV_EDIT` | the frozen improver handed arm 7's final edits | — | tests whether self-made changes matter |

## Endpoints (to be preregistered; proposal)

- **Improver-level primary:** acceptance precision. This is the mean true effect, measured on large fresh development validation sets that no arm used for selection, of the changes each improver accepted, per 10⁶ ops. It measures the quality of the improvements an improver makes, not the final task score.
- **Task-level co-primary:** held-out solve rate on the sealed families (category B), arm 7 minus each of arms 1–6.
- **Second order:** the swap test (as ITI-1 H3) for the loop program: G_k's loop and G0's loop each run once from the same start, same ops, same instances.
- **Compounding:** each generation's increment ≥ preregistered SESOI and beating arm 11 and arm 12.
- **Transfer:** category B v category A difference; negative transfer reported per family; category C (adversarial) reported separately.

## Arms that may not be fair yet (stated before design is final)

- Arm 4 is written by the same researcher who writes arm 7's building blocks; it cannot be "independent human engineering". It is disclosed as such.
- Arm 7's loop language is human-written (B5). A pass for arm 7 supports "the improver composes a better improvement loop from human-written parts", not autonomous invention of new operations; the provenance file classifies it.
