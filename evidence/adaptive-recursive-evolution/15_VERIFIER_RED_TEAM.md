# 15 · Verifier red team: LIB-1 `verify.py` (la-lib1-90ab58 @ d5005f4)

Reviewer: session b731b1 (not the author). This covers the **published LIB-1 verifier**. The ARX verifier extension (session 90ab58) does not exist yet. Its red team will be added when it does.

## Author's tamper suite, re-run here
`python3 -I -B verify.py --tamper` on a fresh clone: **VERIFY: PASS; TAMPER: 6/6 detected**:
- invented raw row → V5
- edited verdict → V5
- edited analysis code → V1
- swapped seed → V3
- dropped world → V4
- edited prereg → V2

This confirms the report.

## New attack: a coherent forgery outside the re-execution sample, which PASSES
Scenario: the person producing the raw data edits one world and then regenerates `ANALYSIS.json` (and could regenerate `SHA256SUMS.txt`) **before committing**.
- V6 picks the 4 re-run worlds as the first 4 of `sorted(seeds, key=sha256(randomness+"rerun"+seed))`.
- That randomness is the **same drand value used to make the seeds**, so the sample is known the moment the seeds exist, before any raw file is written.

Executed in a scratch copy:
- Forged world `2796322345`, the last in sample order, so not re-run.
- Flipped its 15 unsolved LIB_INHERIT G3 motif tasks of depth ≥ 4 to solved.
- Re-ran `code/analyze.py`.

Result:
- H1 mean moved from **−0.0203 to +0.0031**.
- `verify.py --rerun 4` re-executed the 4 sampled worlds (identical) and printed **VERIFY: PASS**.

| Property | Status |
|---|---|
| Attack detected by `verify.py --rerun 4` | **no** |
| Detected by `verify.py --rerun 32` (full re-execution) | yes: every world is re-run |
| Detected by this review's `independent_check.py --rerun-all` | yes (32/32 identical on the real package, so **no such forgery is present in d5005f4**) |
| Detected by comparing against the GitHub commit | only for edits **after** publication |

**Severity:** with a known sample, `--rerun K` gives no protection against pre-commit forgery of unsampled worlds. The sample has to be **unpredictable when the raw data are fixed**.

**Fix:** derive the audit sample from a drand round issued **after** the raw files are committed and hashed (a RAW_LOCK). This is the A1 audit in `tools/verify_rsi_evidence.py` v2.3 on branch `la-dev-b731b1` and in PS1 `verify_ps1.py`. The cheaper alternative is `--rerun 32`; LIB-1 is small enough, at about 30 CPU-min.

The LIB-1 result itself is **not** affected: the full re-execution reproduces every published world byte for byte.

## What a PASS means
- **Integrity:** the files match what was hashed and committed.
- **Reproducibility:** the same code and seeds give the same raw data (here 32/32).
- **Scientific validity:** whether the design answers the question.

**A verifier PASS establishes only the first two, and only to the strength of its checks. It never establishes the third.**
