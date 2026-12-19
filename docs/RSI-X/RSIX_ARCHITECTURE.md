# RSI-X architecture: the loop, and what exists

Legend: **solid green = IMPLEMENTED and tested in code**, **amber = EXPERIMENTAL / under development (code exists, no
positive confirmatory result)**, **grey dashed = PLANNED (no code)**. No planned component is drawn as implemented.

```mermaid
flowchart TD
  D[DISCOVERY ENGINE<br/>LIB-1 enumerator + compression]:::impl --> C[CANDIDATE GENERATION<br/>sub-chain candidates]:::impl
  C --> E[EXPERIMENTAL EVALUATION<br/>LIB-1 gate; ARX-1 cost gate]:::impl
  E --> U[COST AND UTILITY ASSESSMENT<br/>ARX-1 cost gate, leave-one-out retirement]:::exp
  U --> S[ADAPTIVE CAPABILITY SELECTION<br/>ARX-1 fallback-first activation]:::exp
  S --> V[VERIFICATION internal<br/>author verifiers + non-author review<br/>by another CAIN-42 session]:::impl
  V --> I[GENERATION INHERITANCE<br/>capability registry with provenance]:::impl
  I --> D2[IMPROVED DISCOVERY ENGINE<br/>no positive evidence yet]:::exp
  D2 --> M[RECURSIVE META-IMPROVEMENT<br/>ARX-1 strategy selection; PS1]:::exp
  M --> N[SUCCESSOR GENERATION]:::exp
  N -. feeds back .-> D
  M -. improves .-> E
  M -. improves .-> S
  T[TASK-AWARE ROUTING<br/>planned]:::plan -.-> S
  CMP[MERGING / COMPRESSION OF CAPABILITIES<br/>planned]:::plan -.-> U
  AUT[AUTONOMOUS MECHANISM INVENTION<br/>not implemented]:::plan -.-> M
  classDef impl fill:#dcfce7,stroke:#15803d,color:#14532d
  classDef exp fill:#fef3c7,stroke:#b45309,color:#78350f
  classDef plan fill:#f3f4f6,stroke:#6b7280,color:#374151,stroke-dasharray: 5 5
```

| Component | Status | Source |
|---|---|---|
| Program enumerator (BFS, observational-equivalence pruning), compression candidates, LIB-1 batch gate, generational library | IMPLEMENTED | [lib1.py](https://github.com/cainstudio/cain43-rsi-improver-001/tree/d5005f4/code/lib1.py) |
| Capability records (id = hash of chain, provenance, status, evidence, retirement keeps history) | IMPLEMENTED (ARX-1) | [arx.py](https://github.com/cainstudio/cain43-rsi-improver-001/tree/4ef038d/evidence/adaptive-recursive-evolution/code/arx.py) |
| Cost-aware gate (keep only if solves rise on dev + unfamiliar-like probe at the same budget) | IMPLEMENTED, EXPERIMENTAL | [arx.py](https://github.com/cainstudio/cain43-rsi-improver-001/tree/4ef038d/evidence/adaptive-recursive-evolution/code/arx.py) `improve` |
| Leave-one-out retirement | IMPLEMENTED, EXPERIMENTAL | same |
| Fallback-first activation (plain search first, library second) | IMPLEMENTED, EXPERIMENTAL | `solve_act` |
| Strategy-selecting meta-improver (META) and regression-triggered variant (META_LITE) | IMPLEMENTED, EXPERIMENTAL; all strategies HUMAN_DESIGNED | `meta_select` |
| Task-aware routing, capability merging | PLANNED | — |
| Autonomous invention of new mechanisms (not chosen from a human menu) | NOT IMPLEMENTED | — |
| Verifier with capability / promotion / retirement / fallback / compute / leakage checks and 10 tamper cases | IMPLEMENTED; red team by a non-author session pending; not external | [verify_arx.py](https://github.com/cainstudio/cain43-rsi-improver-001/tree/4ef038d/evidence/adaptive-recursive-evolution/verify_arx.py) |
| Private RSI-X engine (Miami modules) | Not available on the LA node; nothing here validates it | [engine/](https://github.com/cainstudio/cain43-rsi-improver-001/tree/main/engine) |
