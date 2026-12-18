# RSX-2: rule fixed before any probe (0aa395, 2026-12-18T13:39:29Z)

RSX has no headroom (`heldout/RSX_REACH_COUNTS.md`: 0/30 reachable in both languages). Under guardrail 3, a new sealed set, RSX-2, is being built for the widened language dsl-core-1.

**Rule:** `rsx2_pool.py` (kept sealed; sha256 `d6303cc64e575d0bbc0f9001ef63bf2107d4d49f100846d0eb5236e51437b027`).
- 400 seeded random compositions of a generic list-processing op list, written by 0aa395 without reading any engine code.
- Behaviour dedupe.
- Keep a task only if the frozen `reach_w.py` finds it **reachable at 120,000 ops but not at 30,000** (headroom on both sides).
- Exclude anything the black-box `dev_equiv.py` flags as a development task.
- Families are set by the composition skeleton. They are assigned to FINAL (confirmatory, about 40 tasks) and to gate batches G1–G5 (about 20 each), and no family appears in two sets.
- Shortfalls are published; they are never filled by relaxing the rule.

Probe-spec loader: `rsx2_probe_specs.py`, sha256 `f36c776e1ac97e17c0bd0b832720d34fd2ae7035dcf2a05f1ee382380f58bf35`.

**Status:** using RSX-2 instead of RSX as the confirmatory set is a preregistration amendment. It needs the owner's explicit approval before any confirmation run.
