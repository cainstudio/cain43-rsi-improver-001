#!/usr/bin/env python3
"""PS1 follow-up R2 (development, b731b1): can the outer gate tell positive, null and negative improver changes apart?
Control pairs (parent -> candidate), all HUMAN-CONSTRUCTED controls; their true effect is MEASURED here on N paired seeds
with the gate's own measurement exp1.Y (cap 400k, 48 fresh IN instances), not assumed:
  POS    NULL improver (n_props 0: no proposals, product = S0)  -> G0       (expected positive)
  NEG    G0 -> NULL improver                                     (expected negative)
  SMALL  G0 with n_props 20 -> G0 (n_props 40)                   (unknown sign; measured)
  PLACEBO G0 -> G0, candidate evaluated on independent seeds     (true effect 0 by construction; measures noise)
Gate operating characteristic: for r in R_REPS, the share of r-seed subsamples whose mean difference >= delta_G
(exact over all subsets when small, else 5,000 random subsets, fixed seed). Lineage ids 'gc-*' (never confirmatory).
    python3 -I -B gate_controls.py --out OUT.json [--seeds 32] [--workers 2]"""
import copy, itertools, json, os, random, statistics, sys
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(ROOT, "engine")); sys.path.insert(0, HERE)
import exp1

R_REPS = (2, 4, 8, 16)


def improvers():
    G0 = exp1.G0P()
    NULL = copy.deepcopy(G0); NULL["M"]["n_props"] = 0
    N20 = copy.deepcopy(G0); N20["M"]["n_props"] = 20
    return {"POS": (NULL, G0, 0), "NEG": (G0, NULL, 0), "SMALL": (N20, G0, 0), "PLACEBO": (G0, G0, 10_000)}


def job(a):
    name, role, s = a
    P, C, off = improvers()[name]
    I, seed = (P, s) if role == "P" else (C, s + off)
    y = exp1.Y(f"gc-{name}", I, f"GC{seed}|x", "IN")
    return name, role, s, {"solve": y["solve"], "ops": y["improve_ops"] + y["eval_ops"], "product": y["product"]}


def oc(d, r, delta):
    if r >= len(d): return None
    combos = list(itertools.combinations(range(len(d)), r)) if r <= 2 else None
    if combos is None:
        rng = random.Random(f"gc-oc|{r}"); combos = [tuple(rng.sample(range(len(d)), r)) for _ in range(5000)]
    return round(sum(statistics.fmean(d[i] for i in c) >= delta - 1e-12 for c in combos) / len(combos), 4)


def main():
    a = sys.argv[1:]; out = a[a.index("--out") + 1]
    N = int(a[a.index("--seeds") + 1]) if "--seeds" in a else 32; W = int(a[a.index("--workers") + 1]) if "--workers" in a else 2
    jobs = [(n, role, s) for n in improvers() for s in range(N) for role in ("P", "C")]
    os.nice(15); res = {}
    with Pool(W) as pool:
        for i, (n, role, s, v) in enumerate(pool.imap_unordered(job, jobs, chunksize=2)):
            res[(n, role, s)] = v
            if i % 50 == 0: print(f"{i}/{len(jobs)}", flush=True)
    rows = {}
    for n in improvers():
        d = [res[(n, "C", s)]["solve"] - res[(n, "P", s)]["solve"] for s in range(N)]
        m, sd = statistics.fmean(d), statistics.stdev(d); se = sd / N ** 0.5
        rows[n] = {"mean_diff": round(m, 4), "ci95": [round(m - 2.040 * se, 4), round(m + 2.040 * se, 4)], "sd_per_seed": round(sd, 4),
                   "share_seeds_positive": round(sum(x > 0 for x in d) / N, 4), "per_seed": [round(x, 4) for x in d],
                   "gate_accept_rate_by_reps": {str(r): oc(d, r, exp1.DELTA_G) for r in R_REPS},
                   "mean_solve_P": round(statistics.fmean(res[(n, "P", s)]["solve"] for s in range(N)), 4),
                   "mean_solve_C": round(statistics.fmean(res[(n, "C", s)]["solve"] for s in range(N)), 4)}
    json.dump({"kind": "DEVELOPMENT follow-up R2 (not confirmatory); lineage ids gc-*; controls are human-constructed",
               "delta_G": exp1.DELTA_G, "seeds": N, "controls": rows}, open(out, "w"), indent=1)
    print(json.dumps({k: {x: v[x] for x in ("mean_diff", "ci95", "sd_per_seed", "gate_accept_rate_by_reps")} for k, v in rows.items()}, indent=1))


if __name__ == "__main__":
    main()
