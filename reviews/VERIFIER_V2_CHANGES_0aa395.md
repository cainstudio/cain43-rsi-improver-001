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

## v2.1: c35cd0's round 2 (24 new forgeries against v2; 22 passed)

**Closed in v2.1**, each now a tamper-matrix row:
- a new commitment and its opened copy added in one commit (every opened set needs a commitment pinned in the verifier);
- compute tolerance loosened by the package (now fixed at 5% in the verifier);
- C1–C3 are mandatory whenever any endpoint is SUPPORTED;
- a level number followed by "reached"; the long form of AGI followed by "achieved"; calling the system recursively self-improving; a ladder level in a table cell next to a positive status; a level followed by a pass mark and an emoji (the exact strings are in the tamper matrix);
- a claim split across a line wrap, zero-width characters, and an invalid UTF-8 byte (which used to skip the whole file);
- a text file over 4 MB outside raw data;
- a tamper matrix that differs from the trusted copy;
- diffs with `op` add/remove/replace.

**Not yet closed. Stated plainly, so nobody relies on them:**
1. **Invented raw rows (S7).** A forger who writes raw rows, the scorer B file and RAW_LOCK consistently passes S. The verifier cannot tell real raw data from invented raw data. The planned defence is an audit mode: after the raw lock, a public drand round picks k cells, and `verify --audit` re-runs them with the pinned engine and requires identical programs, outcomes and operation counts. Until that exists, **an S PASS is a consistency check only.**
2. **A self-consistent forged lineage (G4).** Gate files can say ACCEPTED without the numbers behind the decision. Next: pin G0_FREEZE, require Y values, δ and replicate counts in each gate file, and recompute the decision with the preregistered rule.
3. **Exclusion rule ids and planned seeds** are read from the package. They should come from the frozen preregistration.
4. **Wording:** scare quotes, a negation elsewhere in the sentence, a noun–verb gap over 40 characters, and URL-encoded badges. The better design is a status block in the README that the verifier generates, with any free-text level claim outside it failing.
5. **Running the package's own verifier is not trustworthy.** Fetch `tools/verify_rsi_evidence.py` from a commit you got from outside the package, and compare its sha256 with one published elsewhere.

## v2.2: gate recompute and development data (closes round-2 G4 and part of S7)

- **Gate recompute.** In a confirmatory run (a register whose meta label is not DEVELOPMENT), each `gates/G<k>.json` must carry the numbers behind its decision: `integrity_ok`, `y_candidate`, `y_parent`, `delta_B`, `y_random_sm`, `y_extra_search`, `retention` {batch: [candidate, parent]} and `catC` [candidate, parent]. The verifier recomputes the five conditions of prereg §6, with a 0.03 retention and category-C tolerance. A decision that does not follow from its numbers fails, in either direction.
- **Development data cannot support an endpoint.** Raw files from a run labelled DEVELOPMENT, or from `results/pilot*` or `results/dev*`, are rejected as the raw behind a SUPPORTED status.
- Still open: invented raw rows that are internally consistent (needs re-execution audit), and δ_B pinned from the frozen preregistration rather than read from the gate file.

Tamper matrix: 55/55.
