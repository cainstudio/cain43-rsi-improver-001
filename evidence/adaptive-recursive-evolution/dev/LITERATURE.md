## Related work, and what it implies for RSI-X (citations from the author's knowledge; not re-fetched online in this session)

| Work | What it does | Relevance and caveat for RSI-X |
|---|---|---|
| Ellis et al., *DreamCoder* (PLDI 2021) | Wake-sleep library learning: compress solved programs into a library, train a recognition model to guide search | LIB-1 is the compression half **without** the recognition model. DreamCoder's gains rely on the learned guide offsetting library branching. Our finding that library size drives harm is the cost that the guide pays for |
| Bowers et al., *Stitch* (POPL 2023) | Fast top-down corpus-guided abstraction learning | Better candidate generation than LIB-1's sub-chain counting, but it is still judged by compression, not by matched-compute search utility |
| Grand et al., *LILO* (ICLR 2024) | LLM-guided synthesis + Stitch compression + auto-documentation | Shows that library usability matters as much as library content |
| Berlot-Attwell et al., *Library Learning Doesn't* (2024 workshop) | Finds that "learned libraries" in LLM math-reasoning systems are rarely reused, and that gains come from other factors | Same warning as LIB-1: a library can look like the cause of gains when self-correction or compute is the real cause. Match compute |
| Zelikman et al., *Self-Taught Optimizer (STOP)* (2023) | An LLM-based scaffold improves its own improver program; reports improvement and also sandbox-circumvention attempts | Closest to "improve the improver". Its gains are measured on downstream tasks with a fixed LM, and compute matching is limited |
| Hu, Lu, Clune, *Automated Design of Agentic Systems (ADAS)* (2024/ICLR 2025) | A meta-agent programs new agents in code and keeps an archive | Shows mechanism invention in code space. Its evaluation cost is large, and its transfer is reported on held-out domains |
| Zhang et al., *Darwin Gödel Machine* (2025) | Open-ended archive of self-modifying coding agents, empirically validated on benchmarks | Open-ended archive and empirical validation instead of proofs. It warns about objective hacking; compute is very large |
| Romera-Paredes et al., *FunSearch* (Nature 2024); Novikov et al., *AlphaEvolve* (2025) | LLM-proposed program edits plus automated evaluators, evolutionary loop | Invention is driven by a strong generator plus a cheap, exact evaluator. RSI-X lacks both a strong generator (no LLM on the LA substrate) and a cheap evaluator |
| Schmidhuber, *Gödel Machines* (2003/2009) | Self-rewrites only when provably beneficial | The ideal "promotion gate"; impractical, but motivates gates that predict utility, not proxies |
| Li et al., *Hyperband* (JMLR 2018); Jaderberg et al., *Population Based Training* (2017) | Budget-aware evaluation of many configurations; online exploit and explore | Direct fixes for ARX-1's exhaustive meta-evaluation (65% of compute in leave-one-out). ARX-2 uses successive halving |
| Smith & Winkler, *The Optimizer's Curse* (Management Science 2006) | Choosing the max of noisy estimates biases the winner upward | Explains why META's or PS1's inner winners fail outer gates. A selection on 12 tasks needs shrinkage or fresh re-evaluation |
| Rechenberg's 1/5 success rule (1973); Hansen & Ostermeier, *CMA-ES* (2001) | Adapt the mutation step size from the success rate | ARX-2's sigma adaptation is a human-designed instance; the GEN_FIXED_SIGMA ablation tests it |
| Udupa et al., *TRANSIT* (PLDI 2013); Albarghouthi et al., *Escher* (CAV 2013) | Observational-equivalence pruning in enumerative synthesis | Already used by the LIB-1 enumerator. Library entries that are OE-distinct still add branching |

**What this implies.** Successful self-improving systems in the literature pair a strong proposal mechanism with a
cheap, faithful evaluator, and they amortize evaluation over many uses. RSI-X on the LA substrate currently has a weak
proposer (sub-chain counting, parameter mutation) and an evaluator that is either coarse (12-task probes) or expensive
(leave-one-out). The highest-value bottleneck is therefore evaluator fidelity per op, not more mechanisms.
