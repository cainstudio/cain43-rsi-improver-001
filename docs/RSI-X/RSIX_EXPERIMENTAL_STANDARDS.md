# Experimental standards

- **Preregistration before seeds:** hypotheses, arms, task families, analysis, budgets, exclusions and frozen code hashes are committed **and pushed**
  before the drand round that sets the seeds exists ([LIB-1](https://github.com/cainstudio/cain43-rsi-improver-001/tree/la-lib1-90ab58/PREREGISTRATION.md), [ARX-1](https://github.com/cainstudio/cain43-rsi-improver-001/tree/la-arx-90ab58/evidence/adaptive-recursive-evolution/PREREGISTRATION.md)).
- **Seeds:** from public drand randomness, requiring at least 2 agreeing relays at derivation time (ARX-1 fixes LIB-1's single-relay derivation).
- **Matched total compute:** every op of invention, evaluation, selection, retirement, meta-search and testing is charged; the plain-search control receives it.
- **Held-out unfamiliar tasks:** unseen motifs and structural chains never used in any decision; checked by the verifier (C6).
- **Statistics:** the unit is the lineage; bootstrap CIs; Holm correction; a minimum effect delta = 0.05 set in advance; non-inferiority margins stated.
- **Reporting:** every arm, every world, every deviation and every negative result.
- **Labels:** public substrate vs private engine; human-designed vs machine-chosen vs machine-generated.
