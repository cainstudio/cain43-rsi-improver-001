# 19 Next research frontier
1. **Evaluator fidelity per op** is the bottleneck. Inner judges must resolve differences and predict the confirmatory estimand.
   - ARX-1: ties in 8/8 dev generations.
   - PS1: the gate needs about 25 paired seeds per decision.
2. **ARX-2** ([code/arx2.py](code/arx2.py), 10/10 unit tests; **dev pilot only**, 3 of 4 worlds completed, in [dev/arx2](dev/arx2/PILOT_SUMMARY.txt)):
   - The improver generates strategy genomes by mutation (MACHINE_GENERATED parameters, in a human-defined space).
   - A continuous judge with a cost penalty.
   - Successive halving and caching.
   - Self-adapted mutation scale (second-order parameter, tested by a fixed-sigma ablation).
   - A G0→G5 curriculum with harder tasks each generation.
   - A **transplant test**: each generation's genome runs from scratch on a fresh sealed world at matched compute, so improver quality is measured apart from inherited capabilities.
3. **Structural invention** (beyond parameters): a typed grammar over gate/score/activation operators, with provenance per synthesized program. Not implemented.
4. **Task-aware routing:** predict per task whether the library helps. Not implemented.
5. **Cross-domain transfer:** needs a second task family; the LA substrate has one.

Related work and what it implies: [dev/LITERATURE.md](dev/LITERATURE.md).

**ARX-2 dev pilot (3 worlds, development only, not a result):**
- Meta-search cost fell to about 0.60M ops per world, from 2.46M for ARX-1's META.
- GEN adopted a machine-generated mutant genome in 16 of 18 generations.
- In 2 of 3 worlds it drove the library cap to 0, i.e. it discovered that inheriting no library is best here.
- Unfamiliar-task solve rate still trails BASE and is far below matched plain search.
- Transplant test (fresh world, no inheritance): GEN's final genome 0.342 vs the G0 genome 0.300, but BASE on that world scores 0.358.

**Implication:** on this substrate the best "improvement" the improver finds is to stop inheriting. Beating plain search needs a
different kind of capability, a learned search guide that reorders rather than widens the search (DreamCoder's
recognition model is the reference point). That is the next mechanism to test.
