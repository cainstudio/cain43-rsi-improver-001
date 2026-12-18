# Confirmation batches G1–G5: build rule fixed before the probe results were read (0aa395, 2026-12-18T12:44:06Z)

The rule for building the sealed gate batches G1–G5 is `conf_build.py` (kept sealed), sha256 `6de7c217cb24439c4895b9e924e0ac862dbf03c66c2c35ab3b57f554b0992a4b`.

- **Input:** a probe of 109 compositions of simple operations, run with the frozen `reach.py` (`9826056f…`) at 120,000 operations. At the time of this commit the probe is still running and I have read none of its results.
- **What the rule fixes:**
  - candidates are probes reachable at that budget;
  - a fixed list of exclusions for overlap with development tasks;
  - families are set by the inner transform and kept disjoint across batches;
  - category C is chosen by an automatic shortcut test;
  - shortfalls are published, not filled;
  - tasks that overlap ITI-1 are removed (with the list published) once ITI-1's sealed definitions are opened, before G1 starts.
- **If too few families exist:** if fewer than 4 families × 5 batches are feasible, that is reported as a finding, and any change of design goes through a new rule committed before G1.
