# LA RSI-X: autonomous invention strategy (b731b1, 18 Dec 2026). PROPOSAL

**No autonomous invention has been observed in RSI-X.** Every component, rule primitive and edit type in improver2 is HUMAN_AUTHORED (engine docstring). The best available provenance class for anything RSI-X finds is AI_DISCOVERED_RECOMBINATION.

## What would count as invention, and how to tell it from recombination
| Claim | Minimum evidence |
|---|---|
| New operator | An edit type or rule primitive not expressible as a finite composition of the human-authored ones, produced by the system and recorded with provenance AI_DISCOVERED. Requires the genome language itself to be extensible (it is not today) |
| New search procedure | A change to SM or M's control flow, not just its parameters, that beats EXTRA_SEARCH at equal ops on development data and then at the gate |
| New abstraction | A macro/library entry reused across families, with ablation showing it carries the gain (LSD B6's library_reuse is the template; it was found inside a human-designed recipe space) |

## Strategy [PROPOSAL]
1. **Make the language extensible but checkable.** Allow SM to define new edit types as small programs in a restricted DSL (bounded loops, pure functions over the strategy JSON), with a static check and an op budget. Without this step, "invention" is impossible by construction.
2. **Ledger every primitive by origin.** Use a provenance field per primitive (HUMAN_AUTHORED or AI_DISCOVERED with the generation id), and have the verifier reject AI_DISCOVERED for anything present at G0.
3. **Test invention against recombination.** Compare the arm with the extensible language against the same arm restricted to compositions of G0 primitives, at equal compute. Only a gain over the restricted arm is evidence of invention mattering.
4. **Guard against reward hacking.** New primitives run only on development data. The split gate on sealed batches is the only judge.

**Dependency:** all four steps need the private engine (meta_v3), so they cannot be built or tested from LA.
