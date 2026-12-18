# Development pilot, run 1: stopped early (scale too small to be informative)

`engine/pilot_recursive.py`, published before it ran (d074ed7). Development tasks only; no held-out data.

**Configuration:** 3,000 ops per development instance, 6 instances per split, improvement round cap 200,000, yield budget 200,000.

**What it recorded (`pilot.jsonl`, lineage 1, arm E):**
- G0+: yield Y = 0.0 on both repeat streams.
- G1: the improvement round tested its 8 proposals and accepted none. Self-modification tried 3 candidate improvers and accepted none (with the common-instance fix, ties are rejected). Y = 0.0, 0.0.

**Why it was stopped (13:32 UTC):** at this scale no proposal is detectable. A single-edit effect must reach 1/6 of the solve rate on 6 instances, and the starting strategy solves few development tasks within 3,000 ops. The B1 test found replicable effects at ITI-1's scale (20,000 ops, 20 instances), not at this one. The pilot would have run another 2+ hours to measure the floor, while slowing ITI-1.

**What it shows:** the headroom check (preregistration R4) *fails* at the small scale. The pilot has to run at full scale. It is postponed until ITI-1 frees the heavy slot (about 01:00 UTC on 19 Dec). ITI-1's own build logs, at full scale, will give the variance numbers for §9 first.
