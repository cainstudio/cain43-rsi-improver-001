#!/usr/bin/env python3
"""LIB-1 analysis. Usage: analyze.py OUT.json world_*.json
Unit of analysis = lineage replicate (world). Lineage bootstrap (10,000 resamples, seed 0) of mean differences.
Primary split: test_motif, tasks of depth >= 4, at the final generation."""
import json, random, statistics, sys

files = sys.argv[2:]
W = [json.load(open(f)) for f in files]
ARMS = ("BASE", "MATCHED", "LIB_INHERIT", "LIB_RANDOM", "FRAGMENT_CACHE", "FRESH_LINEAGE")


def rate(world, gen, arm, split, min_depth=0):
    rows = [r for r in world["generations"][gen]["arms"][arm]["tests"][split] if r[2] >= min_depth]
    return sum(r[0] for r in rows) / len(rows) if rows else float("nan")


def ops(world, gen, arm, split):
    return sum(r[1] for r in world["generations"][gen]["arms"][arm]["tests"][split])


def boot(xs, n=10_000, seed=0):
    rng = random.Random(seed); m = len(xs)
    means = sorted(sum(rng.choice(xs) for _ in range(m)) / m for _ in range(n))
    global _last_p
    _last_p = sum(v <= 0 for v in means) / n  # one-sided bootstrap p for "mean > 0"
    return statistics.mean(xs), means[int(0.025 * n)], means[int(0.975 * n) - 1], means[int(0.05 * n)]


_last_p = None


G = len(W[0]["generations"]) - 1
out = {"n_worlds": len(W), "final_gen": G, "seeds": [w["seed"] for w in W], "rates": {}, "contrasts": {}}
for split, md in (("test_motif", 4), ("test_motif_all", 0), ("test_unseen", 4), ("test_struct", 0)):
    sp = "test_motif" if split.startswith("test_motif") else split
    out["rates"][split] = {a: [statistics.mean(rate(w, g, a, sp, md) for w in W) for g in range(G + 1)] for a in ARMS}


def contrast(name, a, b, split="test_motif", md=4, gen=None):
    g = G if gen is None else gen
    d = [rate(w, g, a, split, md) - rate(w, g, b, split, md) for w in W]
    mean, lo, hi, lo90 = boot(d)
    out["contrasts"][name] = {"a": a, "b": b, "split": split, "min_depth": md, "gen": g, "mean": mean,
                              "ci95": [lo, hi], "one_sided_lcb95": lo90, "p_boot": _last_p, "wins": sum(x > 0 for x in d),
                              "ties": sum(x == 0 for x in d), "n": len(d), "per_world": d}


contrast("H1_inherit_vs_matched", "LIB_INHERIT", "MATCHED")
contrast("H2_inherit_vs_random_lib", "LIB_INHERIT", "LIB_RANDOM")
contrast("H3_inherit_vs_fragment_cache", "LIB_INHERIT", "FRAGMENT_CACHE")
contrast("H4_inherit_vs_fresh_lineage", "LIB_INHERIT", "FRESH_LINEAGE")
contrast("H6_unseen_motif_transfer", "LIB_INHERIT", "MATCHED", split="test_unseen", md=4)
contrast("H7_struct_noninferiority", "LIB_INHERIT", "BASE", split="test_struct", md=0)
# H5 compounding: growth of the H1 gap from generation 1 to the final generation
d5 = [(rate(w, G, "LIB_INHERIT", "test_motif", 4) - rate(w, G, "MATCHED", "test_motif", 4))
      - (rate(w, 1, "LIB_INHERIT", "test_motif", 4) - rate(w, 1, "MATCHED", "test_motif", 4)) for w in W]
m, lo, hi, lo90 = boot(d5)
out["contrasts"]["H5_gap_growth_g1_to_final"] = {"mean": m, "ci95": [lo, hi], "one_sided_lcb95": lo90,
                                                 "wins": sum(x > 0 for x in d5), "n": len(d5), "per_world": d5}
out["library"] = {"size_E_final_mean": statistics.mean(len(w["generations"][G]["lib_E"]) for w in W),
                  "promoted_per_gen_mean": [statistics.mean(sum(p["promoted"] for p in w["generations"][g]["promotion_log"]) for w in W) for g in range(G + 1)],
                  "dev_solve_E_per_gen": [statistics.mean(w["generations"][g]["dev_solved_E"] / w["generations"][g]["dev_n"] for w in W) for g in range(G + 1)],
                  "dev_solve_fresh_per_gen": [statistics.mean(w["generations"][g]["dev_solved_fresh"] / w["generations"][g]["dev_n"] for w in W) for g in range(G + 1)],
                  "motif_recovery_final": statistics.mean(sum(m in w["motifs"] for m in w["generations"][G]["lib_E"]) / max(1, len(w["generations"][G]["lib_E"])) for w in W)}
out["compute"] = {a: statistics.mean(sum(ops(w, g, a, s) for g in range(G + 1) for s in ("test_motif", "test_unseen", "test_struct")) for w in W) for a in ARMS}
out["compute"]["invention_E_cum_final"] = statistics.mean(w["generations"][G]["inv_ops_E_cum"] for w in W)
# ---- preregistered decision rules (frozen with the preregistration)
DELTA = 0.05
fam = ["H1_inherit_vs_matched", "H2_inherit_vs_random_lib", "H3_inherit_vs_fragment_cache", "H4_inherit_vs_fresh_lineage"]
order = sorted(fam, key=lambda k: out["contrasts"][k]["p_boot"]); holm = {}; stop = False
for i, k in enumerate(order):
    thr = 0.05 / (len(fam) - i)
    ok = (not stop) and out["contrasts"][k]["p_boot"] <= thr
    stop = stop or not ok; holm[k] = ok
V = {}
for k in fam:
    c = out["contrasts"][k]; V[k] = bool(holm[k] and c["mean"] >= DELTA)
c = out["contrasts"]["H5_gap_growth_g1_to_final"]; V["H5_gap_growth_g1_to_final"] = bool(c["one_sided_lcb95"] > 0)
c = out["contrasts"]["H6_unseen_motif_transfer"]; V["H6_unseen_motif_transfer"] = bool(c["one_sided_lcb95"] > 0 and c["mean"] >= DELTA)
c = out["contrasts"]["H7_struct_noninferiority"]; V["H7_struct_noninferiority"] = bool(c["one_sided_lcb95"] > -DELTA)
if all(V[k] for k in fam) and V["H5_gap_growth_g1_to_final"]:
    verdict = "LIBRARY_COMPOUNDING_SUPPORTED"
elif V["H1_inherit_vs_matched"] and V["H2_inherit_vs_random_lib"] and V["H4_inherit_vs_fresh_lineage"]:
    verdict = "INHERITED_INVENTION_BEATS_COMPUTE"
elif V["H2_inherit_vs_random_lib"] and V["H4_inherit_vs_fresh_lineage"]:
    verdict = "INHERITANCE_SPECIFIC_BUT_COMPUTE_EXPLAINED"
else:
    verdict = "NO_EFFECT"
out["supported"] = V; out["verdict"] = verdict
json.dump(out, open(sys.argv[1], "w"), indent=1)
print("SUPPORTED:", json.dumps(V)); print("VERDICT:", verdict)
for k, v in out["contrasts"].items():
    print(f"{k:32s} mean {v['mean']:+.4f}  95%CI [{v['ci95'][0]:+.4f},{v['ci95'][1]:+.4f}]  LCB95(1s) {v['one_sided_lcb95']:+.4f}  wins {v['wins']}/{v['n']}")
print("rates test_motif d>=4 per gen:", {a: [round(x, 3) for x in r] for a, r in out["rates"]["test_motif"].items()})
print("library:", json.dumps(out["library"]))
