# PS1: public solver substrate for running the unmodified improver2 (b731b1, LA, 18 Dec 2026)

**Status: ENGINEERING ONLY. No experiment has run on PS1 yet. Nothing here is evidence for any RSI hypothesis.**

- `ps1.py`: task families (compositions of list transforms and reducers; train and longer test examples; 2,816 behaviour-distinct families, split by hash into 1,672 IMPROVE and 1,144 HELDOUT), a budgeted program searcher (ST), strategy and meta edits (MT), config (R) and context. It implements the interface `engine/improver2.py` expects, because ITI-1's private implementation is not on the LA node.
- `../../engine/improver3.py`: a diagnosis- and hypothesis-driven meta-improver (`improve_meta3`) beside the frozen original (`improver2.improve_meta2`, unchanged since 0a6b375). With `learn=True` it reweights its own hypothesis policy from outcomes, and the weights are inherited across generations.
- `test_ps1_improver3.py`: 29 unit and integration tests (ALL PASS at commit time).

Provenance: every primitive, hypothesis and update rule is HUMAN_AUTHORED (b731b1). Results on PS1 will be about PS1, not ITI-1, and not RSI-X confirmatory.
Smoke measurement (not preregistered, used only to check headroom): S0 solves 10% of 60 IMPROVE instances at B = 1,500 ops; hand-picked strategies reach 18–58% at B = 1,500–6,000. Op rate ≈ 110k ops/s on this host.

## PS1-EXP1 status (2026-12-18)
Runner (`exp1.py`), analysis (`analyze.py`), verifier (`verify_ps1.py`, 8 checks), tamper suite (`tamper_ps1.py`), campaign driver (`campaign.py`) and the preregistration template are published here **before** any confirmatory run.
- Calibration 1 (one lineage, ids `calib-*`, never confirmatory): about 650 s CPU per lineage. It found two runner bugs, both fixed: (a) the gate compared genomes including the meta-improver's own state `H`, so a weight-only change was gated as a "candidate"; (b) learned `H` was dropped when a candidate was rejected. In that lineage, HYP_LEARN accepted nothing in G1–G2 and one rule edit in G3. No final arm beat G0. This is **not** a result: n=1, calibration only.
- Calibration 2 and the confirmatory freeze are pending. No PS1-EXP1 result exists yet. Status: AGI NOT ESTABLISHED · RSI EXPERIMENTAL · second-order RSI NOT ESTABLISHED.
