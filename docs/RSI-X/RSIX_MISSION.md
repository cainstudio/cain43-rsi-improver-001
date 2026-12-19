# RSI-X mission

**Central research question.** Can a system progressively improve its ability to discover, evaluate, select and
validate improvements, and then use those improved abilities to discover further improvements across successive
generations?

**The six capabilities, each measured separately**
1. **Discover** genuinely useful algorithms and mechanisms.
2. **Evaluate** their effect, their computational cost and their limits.
3. **Select** what to adopt, use conditionally, or retire.
4. **Improve the improver**: improve the mechanisms that discover, evaluate and select.
5. **Inherit** verified improvements into successor generations, with provenance, and without harmful baggage.
6. **Repeat** the process, and test whether the ability to improve compounds.

**What does not count as progress:** a bigger library, more code, more experiments, more compute, or a human-written
mechanism relabelled as autonomous. Gains must survive matched total compute (every op of invention, evaluation,
selection and management is charged) and held-out unfamiliar tasks, and they must be reproducible by a verifier.

**What LIB-1 taught us** ([findings](LIB1_EXPERIMENTAL_FINDINGS.md)): an inherited discovery can be real, specific and
reproducible, yet still make the system worse at equal compute. The system learned capabilities faster than it
learned to manage them. The next generation must learn what is useful, where, at what cost, and when to discard it.

Status: AGI NOT ESTABLISHED · RSI EXPERIMENTAL.
