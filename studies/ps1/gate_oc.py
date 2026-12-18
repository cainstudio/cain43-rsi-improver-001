#!/usr/bin/env python3
"""PS1 gate operating characteristics (SIMULATION on measured noise; development, b731b1).
Noise model: the pooled PAIRED per-seed residuals measured in R1 (4 improver pairs) and R2 (POS, NEG), each pair's
residuals centred at 0, then resampled with replacement and shifted to a chosen true effect mu. PLACEBO (unpaired) and
SMALL (degenerate, all zero) are excluded from the paired noise pool.
Gates compared:
  GATE_2      the PS1-EXP1 gate: 2 paired seeds, accept iff mean >= 0.03
  FIXED_n     n paired seeds, accept iff mean >= 0.03
  SEQ         group-sequential paired test, looks at 8/16/32 seeds: accept iff mean - z*se > 0 and mean >= 0.02,
              stop for futility iff mean + z*se < 0.03; z = 2.289 (Pocock, 3 looks, one-sided alpha 0.025)
Reports P(accept) and mean seeds used, for mu in a grid. Pure computation; no new task runs.
    python3 -I -B gate_oc.py R1.json R2.json OUT.json"""
import json, random, statistics, sys

R1, R2, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
res = []
for p in json.load(open(R1))["pairs"]:
    d = p["G_diff_solve"]["per_seed"]; m = statistics.fmean(d); res += [x - m for x in d]
for k in ("POS", "NEG"):
    d = json.load(open(R2))["controls"][k]["per_seed"]; m = statistics.fmean(d); res += [x - m for x in d]
SD = statistics.pstdev(res)
DELTA, Z, LOOKS = 0.03, 2.289, (8, 16, 32)


def draw(rng, mu, n): return [mu + rng.choice(res) for _ in range(n)]


def gate_fixed(rng, mu, n):
    return statistics.fmean(draw(rng, mu, n)) >= DELTA - 1e-12, n


def gate_seq(rng, mu):
    xs = []
    for n in LOOKS:
        xs += draw(rng, mu, n - len(xs)); m = statistics.fmean(xs); se = statistics.stdev(xs) / n ** 0.5
        if m - Z * se > 0 and m >= 0.02: return True, n
        if m + Z * se < DELTA: return False, n
    return False, LOOKS[-1]


rng = random.Random("ps1-gate-oc"); SIMS = 4000
grid = [-0.06, -0.03, 0.0, 0.015, 0.03, 0.043, 0.06, 0.1]
out = {"kind": "SIMULATION on measured paired noise (R1+R2); development", "noise_pool_n": len(res), "noise_sd": round(SD, 4),
       "sims_per_cell": SIMS, "gates": {}}
for name, f in (("GATE_2", lambda mu: gate_fixed(rng, mu, 2)), ("FIXED_8", lambda mu: gate_fixed(rng, mu, 8)),
                ("FIXED_32", lambda mu: gate_fixed(rng, mu, 32)), ("SEQ_8_16_32", lambda mu: gate_seq(rng, mu))):
    rows = {}
    for mu in grid:
        r = [f(mu) for _ in range(SIMS)]
        rows[str(mu)] = {"p_accept": round(sum(a for a, _ in r) / SIMS, 4), "mean_seeds": round(statistics.fmean(n for _, n in r), 2)}
    out["gates"][name] = rows
json.dump(out, open(OUT, "w"), indent=1)
print("noise sd", round(SD, 4), "n", len(res))
for g, rows in out["gates"].items():
    print(f"{g:12s}", "  ".join(f"mu={k}:{v['p_accept']:.3f}/{v['mean_seeds']}" for k, v in rows.items()))
