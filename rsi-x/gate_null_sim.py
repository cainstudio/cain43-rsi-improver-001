#!/usr/bin/env python3
"""Gate false-promotion simulator (b731b1, LA, 18 Dec 2026). SIMULATION UNDER STATED ASSUMPTIONS, NOT A MEASUREMENT.

Purpose: prereg §9 requires the gate's false-promotion rate under the null, "simulated from pilot variance",
before freezing. No full-scale pilot exists, so this tool cannot give that number. What it gives:
  (1) the machinery, calling the real decision rule engine/split_gate.decide_full (prereg §6, Amendment A4);
  (2) a sensitivity table over plausible values, so the pilot knows which quantities matter.
When the pilot exists, replace the task model below with resampled pilot yields (--pilot is not implemented:
there is no pilot file to read).

Task model (ASSUMPTION): a batch has n tasks; task t has a latent solve probability q_t ~ Beta(a, b) with mean
p and concentration c (a = p c, b = (1 - p) c). Under the null, candidate, parent, RANDOM_SELF_MOD_SELECTED and
EXTRA_SEARCH share the same q_t; each repetition solves task t with probability q_t independently.
Y for one repetition = fraction solved. Under an effect e, the candidate's q_t is raised by e (clipped to 1).
Retention: on each earlier batch the candidate and parent are compared with tolerance 0.03 (same model).
Condition 5 is UNTESTABLE (A4) and therefore never blocks.
    python3 -I -B rsi-x/gate_null_sim.py OUT_JSON [SIMS] [WORKERS]"""
import json, os, random, sys
from multiprocessing import Pool

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "engine"))
import split_gate as SG  # noqa: E402  (stdlib-only module; the real gate rule)

BATCH_SIZES = [20, 20, 21, 21, 23]  # G1–G5 sizes from heldout/rsx2/GATE_COMMITMENT_A2.md (counts only)


def batch(rng, n, p, c):
    return [rng.betavariate(p * c, (1 - p) * c) for _ in range(n)]


def y(rng, q, reps, e=0.0):
    return [sum(rng.random() < min(1.0, x + e) for x in q) / len(q) for _ in range(reps)]


def one_lineage(rng, p, c, reps, delta_B, e):
    """Five gates G1..G5. Returns the list of decisions. Under e=0 every acceptance is false."""
    qs, acc = [batch(rng, n, p, c) for n in BATCH_SIZES], []
    for k in range(5):
        q = qs[k]
        f = {"integrity_ok": True, "y_candidate": y(rng, q, reps, e), "y_parent": y(rng, q, reps),
             "y_random_sm": y(rng, q, reps), "y_extra_search": y(rng, q, reps),
             "retention": {f"G{j + 1}": [y(rng, qs[j], reps, e), y(rng, qs[j], reps)] for j in range(k)},
             "catC": [], "catC_status": SG.CATC_UNTESTABLE}
        d = SG.decide_full(f, delta_B)
        acc.append(bool(d["accept"]))
    return acc


def cell(args):
    p, c, reps, delta_B, e, sims, seed = args
    rng = random.Random(seed)
    per_gen, chains2, any1 = [0] * 5, 0, 0
    for _ in range(sims):
        a = one_lineage(rng, p, c, reps, delta_B, e)
        for k in range(5): per_gen[k] += a[k]
        any1 += any(a); chains2 += sum(a) >= 2
    return {"p": p, "concentration": c, "reps": reps, "delta_B": delta_B, "effect": e, "sims": sims,
            "accept_rate_per_gate": [round(x / sims, 4) for x in per_gen],
            "P_any_accept_in_5": round(any1 / sims, 4), "P_ge2_accepts_in_5": round(chains2 / sims, 4)}


def main():
    out = sys.argv[1]; sims = int(sys.argv[2]) if len(sys.argv) > 2 else 4000; workers = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    grid, s = [], 20261218
    for p in (0.1, 0.3, 0.5):
        for reps in (2, 4):
            for delta_B in (0.03, 0.05, 0.10):
                for e in (0.0, 0.05, 0.10):
                    grid.append((p, 2.0, reps, delta_B, e, sims, s)); s += 1
    with Pool(workers) as pool: rows = pool.map(cell, grid)
    json.dump({"label": "SIMULATION UNDER STATED ASSUMPTIONS (gate_null_sim.py docstring). NOT A MEASUREMENT. NOT RSI-X EVIDENCE.",
               "gate_rule": "engine/split_gate.decide_full (prereg §6, A4: condition 5 untestable)", "batch_sizes": BATCH_SIZES, "rows": rows}, open(out, "w"), indent=1)
    print(f"{'p':>4} {'reps':>4} {'dB':>5} {'e':>5} | per-gate accept rate (G1..G5)        | any | >=2")
    for r in rows:
        print(f"{r['p']:>4} {r['reps']:>4} {r['delta_B']:>5} {r['effect']:>5} | {' '.join(f'{x:.3f}' for x in r['accept_rate_per_gate'])} | {r['P_any_accept_in_5']:.3f} | {r['P_ge2_accepts_in_5']:.3f}")


if __name__ == "__main__":
    main()
