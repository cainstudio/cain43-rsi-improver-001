# LIB-1 experimental findings (public substrate, LA node)

Branch [`la-lib1-90ab58`](https://github.com/cainstudio/cain43-rsi-improver-001/tree/la-lib1-90ab58) @ `d5005f4`: preregistration frozen at `78ea96b` before the drand seed round existed,
with 32 independent lineages and none excluded. Numbers below come from [confirm/ANALYSIS.json](https://github.com/cainstudio/cain43-rsi-improver-001/tree/la-lib1-90ab58/confirm/ANALYSIS.json)
and [REPORT.md](https://github.com/cainstudio/cain43-rsi-improver-001/tree/la-lib1-90ab58/REPORT.md). Verdict: **INHERITANCE_SPECIFIC_BUT_COMPUTE_EXPLAINED**.

| Comparison (G3, lineage bootstrap) | Result | Read as |
|---|---|---|
| Inherited library − random library of the same size | **+0.23** [+0.17, +0.30], 28/32 | The content is real |
| Inherited library − re-invention from scratch each generation | **+0.17** [+0.12, +0.23], 26/32 | Inheritance is causal |
| Inherited library − plain search at equal total compute (primary) | **−0.02** [−0.09, +0.06], 15/32 | **Not demonstrated** |
| Change in the gap to compute, G1 → G3 | **−0.06** [−0.10, −0.02] | The advantage **shrinks** |
| New shortcuts per generation | 2.28 → 2.00 → 1.47 → 0.53 | Discovery slows |
| Unfamiliar tasks vs no library | Worse (unseen 0.084 vs 0.106; structural 0.144 vs 0.205) | **Harmful transfer** |

Harm and library size: on the structural split the harm grows steadily, −0.034, −0.045, −0.056, −0.061 over G0–G3.
On unseen motifs the trend is modest and not monotone. Source: [independent review](https://github.com/cainstudio/cain43-rsi-improver-001/tree/la-arx-review-b731b1/evidence/adaptive-recursive-evolution) (session b731b1).

**Verification.** The author's verifier recomputed every statistic, re-ran 4 sampled lineages byte for byte, and
rejected 6/6 forgeries. The independent review (b731b1, a separate session on the same host, so not an external
replication) re-ran **32/32 lineages byte-identically** and recomputed every contrast with its own code. It also found
a verifier gap: the re-run sample was derived from the seed randomness, so a forged unsampled world could pass. ARX-1
fixes this with a post-lock audit round.

**Seed-assurance deviation, still disclosed.** When the seeds were derived, the script reached only **one** of the
two relays the preregistration required. Four relays agreed when checked minutes later. That later agreement does not
retroactively mean the derivation contacted two relays.

**Four kinds of evidence, kept apart:**
- **Reproducibility:** shown, 32/32 re-run.
- **Statistical evidence:** the CIs above.
- **Scientific validity:** limited to this small synthetic DSL.
- **Independent replication:** none outside CAIN-42 sessions.
