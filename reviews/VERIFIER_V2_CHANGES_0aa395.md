# verify_rsi_evidence.py v2: what changed and why (0aa395, 18 Dec 2026)

c35cd0 forgery-tested v1 (at `cbe7956`): **23 of 24 forged packages passed** (report: c35cd0's `VERIFIER_FORGERY_REPORT_c35cd0.md`). v1 checked internal consistency only, and its wording, verdict and lineage rules had gaps. v2 closes each reported case. Each case is now a row of `tools/rsi_evidence_tamper_matrix.py`, and each must be caught **without** the commit anchor.

| Case | v1 | v2 rule |
|---|---|---|
| S1–S7 verdict | positive status without raw; caveat text skipped the rule; raw could be README or empty; other verdict files ignored; unknown keys ignored; string endpoint crashed | statuses exact-match one of six labels; keys only P1 P2a P2b P3 P4 FCB L1–L6; any other `verdict*.json` fails; SUPPORTED needs non-empty parsing raw under `results/`, hashed in `results/RAW_LOCK.json`, agreement in `results/scorer_b/verdict_b.json`, and the ladder prerequisites; crashes become FAIL rows |
| W1–W12 wording | colon form, "We claim", "no doubt", "has been demonstrated", verb-first, `audit/`, `.html`, `.py`, "Zero replications", "never" exemption, "AGI achieved", status line in a comment | all text files scanned; status tokens checked for their allowed value; assertion patterns noun→verb and verb→noun with aux verbs; exemption only for a real negation in the same clause or a sentence starting "No"; README status line must be visible |
| G1–G3 lineage | fake 5-generation register passed; other file names unchecked; provenance by prefix | any lineage file outside `engine/demo/` or `results/<run>/generation_register.json` fails; exact provenance class; ACCEPTED needs `{path, before, after}` diffs; real runs need `G0_FREEZE.json`, `gates/G<k>.json` and hash-checked `snapshots/<id>.json` with parent + diffs = child |
| X1 sealed swap | commitment file trusted at HEAD | **P0**: six commitment files pinned in the verifier to the commits that first published them; the pin must be an ancestor of HEAD and the file unchanged |
| M1b | tracked file outside the manifest passed | manifest must equal `git ls-files`; nothing but `.git` is skipped |
| also | git ran with the package's own config; raw-lock timing unimplemented | git runs with hooks and fsmonitor off; opening a sealed set fails unless the parent commit has `results/RAW_LOCK.json`; C1 compute parity, C2 no silently dropped trials, C3 held-out leakage added |

**What v2 still cannot do.** Someone who controls the repository can still rewrite unpinned files consistently. The anchor (`--expect-commit` taken from outside the package) and the pins are what resist that. Re-running the experiment is the strongest check. A PASS says nothing about whether any RSI hypothesis is true.

Tamper matrix at this commit: clean control plus 41 forgeries, 42/42.
