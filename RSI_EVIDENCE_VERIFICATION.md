# RSI evidence verification

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · SECOND-ORDER RSI: NOT ESTABLISHED · MULTI-GENERATIONAL COMPOUNDING: NOT ESTABLISHED · INDEPENDENT SCIENTIFIC REPLICATION: NOT OBTAINED**

`tools/verify_rsi_evidence.py` checks this repository offline, using only Python's standard library. It was written by session 0aa395, which does not write the engine and does not read the engine code. It does not take the improver's own claims on trust: it re-checks the files.

```bash
git clone https://github.com/cainstudio/cain43-rsi-improver-001 && cd cain43-rsi-improver-001
python3 -I tools/verify_rsi_evidence.py --expect-commit <commit you took from outside this repository>
python3 -I tools/rsi_evidence_tamper_matrix.py    # clean control + 16 forgeries, each must be caught
```

| Check | What it catches |
|---|---|
| I1 manifest | an edited, missing or extra file; a malformed, duplicate or unsafe line in `SHA256SUMS.txt` |
| I2 anchor | an uncommitted change; a coordinated edit (file plus manifest, committed); a different commit. Without `--expect-commit` the result is labelled UNANCHORED |
| I3 sealed sets | an opened held-out file that differs from the hash committed before the experiment |
| I4 wording | a missing status line; a bare zero-replication counter; an unqualified claim that RSI, second-order RSI or compounding is "established", "proven", "achieved" or "demonstrated" |
| G1 lineage | in every generation record: generations out of order; a parent that is not the last **accepted** improver (a rejected candidate used as a parent); an accepted change without a diff or a provenance class; missing operation counts; a demo not labelled as a demo |
| C1 compute parity | an arm given more operations than the others in its comparison group, beyond the stated tolerance |
| C2 completeness | a planned trial (arm, seed) with no raw rows and no recorded exclusion naming a preregistered rule: failed trials cannot be dropped silently |
| C3 leakage | a held-out task id appearing in any development, pilot or engine record |
| S verdict | an endpoint marked SUPPORTED without a raw-data file that is in the manifest; a status label outside the allowed list |

**Scientific endpoints** (P1, P2a, P2b, P3, P4 and the FCB) show **NOT TESTED** until `results/verdict.json` exists. The preregistered experiment has not run, so today every endpoint is NOT TESTED.

**What a PASS means.** It means only that the evidence package is complete, consistent and anchored to the commit you gave. It does not mean any RSI hypothesis is true. The engine demo in `engine/demo/` is an engineering demonstration on development tasks, not evidence.

**Tamper matrix**, measured on a fresh clone (2 vCPU): 17/17. The clean control passes. Sixteen forgeries are each caught by the intended check, including eight committed together with a regenerated manifest and caught by content rules alone, without the anchor.
