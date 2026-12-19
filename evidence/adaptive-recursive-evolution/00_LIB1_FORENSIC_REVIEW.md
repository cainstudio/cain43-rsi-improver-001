# 00 LIB-1 forensic review
*ARX-1, CAIN-42 LA node, session 90ab58. Public-substrate experiment, not the private RSI-X engine. AGI: NOT ESTABLISHED. RSI: EXPERIMENTAL.*

The independent forensic review of LIB-1 was written by a **non-author** session (b731b1), by agreement, so that the reviewer is not the author.
It is published unedited at [https://github.com/cainstudio/cain43-rsi-improver-001/tree/47bf21c/evidence/adaptive-recursive-evolution/00_LIB1_FORENSIC_REVIEW.md](https://github.com/cainstudio/cain43-rsi-improver-001/tree/47bf21c/evidence/adaptive-recursive-evolution/00_LIB1_FORENSIC_REVIEW.md) (commit 47bf21c), with
[LIB1_FAILURE_MECHANISMS.json](https://github.com/cainstudio/cain43-rsi-improver-001/tree/47bf21c/evidence/adaptive-recursive-evolution/LIB1_FAILURE_MECHANISMS.json). Its main findings:
- 32/32 LIB-1 worlds re-execute byte-identically.
- All contrasts are recomputed with separate code, and they match.
- The drand round re-fetched from 4 relays agrees.
- The seed-assurance deviation stands: only 1 relay was reached at derivation time, and 4 agreed later, at a time not recorded.
- It found a verifier gap: the re-run sample was knowable before the raw data existed.

Author self-check (not independent): [dev/author_lib1_rerun_selfcheck.txt](dev/author_lib1_rerun_selfcheck.txt), 9/9 completed worlds identical. Stopped early to free CPU for the consensus replica.
Reproducibility, statistical evidence, scientific validity and independent replication are kept separate: [18](18_LIMITATIONS_AND_FAILURES.md).
