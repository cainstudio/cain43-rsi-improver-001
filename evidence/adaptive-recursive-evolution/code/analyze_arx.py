#!/usr/bin/env python3
"""ARX analysis (frozen with the preregistration). Usage: analyze_arx.py OUT.json world_*.json
Unit = world (lineage). One-sided lineage bootstrap (10,000 resamples, seed 0). delta = 0.05.
Task sets: UNF = test_unseen + test_struct (all depths); MOTIF4 = test_motif depth >= 4; ALL = MOTIF4 + UNF."""
import json, random, statistics, sys

W = [json.load(open(f)) for f in sys.argv[2:]]
G = len(W[0]["generations"]) - 1
DELTA = 0.05
ARMS = ("BASE", "MATCHED", "LIB1", "ADAPT_FIXED", "META", "RANDOM_STRATEGY", "FRESH_META", "LIB_RANDOM", "META_LITE", "MATCHED_LITE")


def rows(w, g, arm, tset):
    T = w["generations"][g]["arms"][arm]["tests"]
    if tset == "UNF":
        return T["unseen"] + T["struct"]
    if tset == "MOTIF4":
        return [r for r in T["motif"] if r[3] >= 4]
    return [r for r in T["motif"] if r[3] >= 4] + T["unseen"] + T["struct"]


def rate(w, g, arm, tset):
    r = rows(w, g, arm, tset); return sum(x[0] for x in r) / len(r)


def boot(xs, n=10_000):
    rng = random.Random(0); m = len(xs)
    mu = sorted(sum(rng.choice(xs) for _ in range(m)) / m for _ in range(n))
    return {"mean": statistics.mean(xs), "ci95": [mu[int(.025 * n)], mu[int(.975 * n) - 1]],
            "lcb95_one_sided": mu[int(.05 * n)], "p_boot": sum(v <= 0 for v in mu) / n,
            "wins": sum(x > 0 for x in xs), "ties": sum(x == 0 for x in xs), "n": m, "per_world": xs}


C = {}
def con(name, a, b, tset, g=G):
    C[name] = dict(boot([rate(w, g, a, tset) - rate(w, g, b, tset) for w in W]), a=a, b=b, tasks=tset, gen=g)

con("H1_META_vs_MATCHED_unfamiliar", "META", "MATCHED", "UNF")          # primary (E1/E2 vs compute)
con("H1b_META_LITE_vs_MATCHED_LITE_unfamiliar", "META_LITE", "MATCHED_LITE", "UNF")  # co-primary
con("H11_META_LITE_vs_META_all", "META_LITE", "META", "ALL")              # descriptive-only (different compute)
con("H2_META_vs_LIB1_unfamiliar", "META", "LIB1", "UNF")                # harm removal
con("H4_META_vs_MATCHED_motif4", "META", "MATCHED", "MOTIF4")
con("H5_META_vs_ADAPT_FIXED_all", "META", "ADAPT_FIXED", "ALL")         # E3: learned vs fixed human combination
con("H6_META_vs_RANDOM_STRATEGY_all", "META", "RANDOM_STRATEGY", "ALL") # E3: selection vs random choice
con("H7_META_vs_FRESH_META_all", "META", "FRESH_META", "ALL")           # inheritance
con("H8_META_vs_LIB_RANDOM_all", "META", "LIB_RANDOM", "ALL")           # specificity
con("H10_META_vs_LIB1_motif4", "META", "LIB1", "MOTIF4")                # E4: better promotion -> better library
con("H3_META_vs_BASE_unfamiliar_NI", "META", "BASE", "UNF")             # non-inferiority, margin -delta
con("H2b_ADAPT_FIXED_vs_LIB1_unfamiliar", "ADAPT_FIXED", "LIB1", "UNF")  # harm removal by the fixed human combination
con("H3b_ADAPT_FIXED_vs_BASE_unfamiliar_NI", "ADAPT_FIXED", "BASE", "UNF")
d9 = [(rate(w, G, "META", "ALL") - rate(w, G, "MATCHED", "ALL")) - (rate(w, 1, "META", "ALL") - rate(w, 1, "MATCHED", "ALL")) for w in W]
C["H9_gap_growth_G1_to_G3"] = boot(d9)

fam = ["H1_META_vs_MATCHED_unfamiliar", "H1b_META_LITE_vs_MATCHED_LITE_unfamiliar", "H2_META_vs_LIB1_unfamiliar", "H2b_ADAPT_FIXED_vs_LIB1_unfamiliar", "H4_META_vs_MATCHED_motif4", "H5_META_vs_ADAPT_FIXED_all",
       "H6_META_vs_RANDOM_STRATEGY_all", "H7_META_vs_FRESH_META_all", "H8_META_vs_LIB_RANDOM_all", "H10_META_vs_LIB1_motif4"]
order = sorted(fam, key=lambda k: C[k]["p_boot"]); holm = {}; stop = False
for i, k in enumerate(order):
    ok = (not stop) and C[k]["p_boot"] <= 0.05 / (len(fam) - i); stop = stop or not ok; holm[k] = ok
S = {k: bool(holm[k] and C[k]["mean"] >= DELTA) for k in fam}
S["H3_META_vs_BASE_unfamiliar_NI"] = bool(C["H3_META_vs_BASE_unfamiliar_NI"]["lcb95_one_sided"] > -DELTA)
S["H3b_ADAPT_FIXED_vs_BASE_unfamiliar_NI"] = bool(C["H3b_ADAPT_FIXED_vs_BASE_unfamiliar_NI"]["lcb95_one_sided"] > -DELTA)
S["H9_gap_growth_G1_to_G3"] = bool(C["H9_gap_growth_G1_to_G3"]["lcb95_one_sided"] > 0)
if S["H1_META_vs_MATCHED_unfamiliar"] or S["H1b_META_LITE_vs_MATCHED_LITE_unfamiliar"]:
    verdict = "ADAPTIVE_BEATS_MATCHED_COMPUTE_ON_UNFAMILIAR"
elif (S["H2_META_vs_LIB1_unfamiliar"] and S["H3_META_vs_BASE_unfamiliar_NI"]) or \
        (S["H2b_ADAPT_FIXED_vs_LIB1_unfamiliar"] and S["H3b_ADAPT_FIXED_vs_BASE_unfamiliar_NI"]):
    verdict = "HARM_REMOVED_BUT_COMPUTE_EXPLAINED"
elif S["H2_META_vs_LIB1_unfamiliar"] or S["H2b_ADAPT_FIXED_vs_LIB1_unfamiliar"]:
    verdict = "HARM_REDUCED_NOT_REMOVED"
else:
    verdict = "NO_EFFECT"

# descriptive (preregistered as descriptive, no test): strategy choices, capability decisions, novelty vs LIB1
desc = {"strategy_choice_counts_per_gen": [], "promoted_per_gen": {}, "retired_per_gen": {}, "active_size_per_gen": {},
        "META_caps_never_promoted_by_LIB1_final": statistics.mean(
            len({tuple(c["chain"]) for c in w["generations"][G]["capabilities"]["META"] if c["status"] == "ACTIVE"}
                - {tuple(c["chain"]) for c in w["generations"][G]["capabilities"]["LIB1"]}) for w in W)}
for g in range(G + 1):
    cnt = {}
    for w in W:
        s = w["generations"][g]["strategy"]["META"]; cnt[s] = cnt.get(s, 0) + 1
    desc["strategy_choice_counts_per_gen"].append(cnt)
desc["meta_lite_trigger_rate_per_gen"] = [statistics.mean(w["generations"][G]["meta_lite_events"][g]["meta_search_triggered"] for w in W) for g in range(G + 1)]
for arm in ("LIB1", "ADAPT_FIXED", "META", "META_LITE"):
    desc["promoted_per_gen"][arm] = [statistics.mean(sum(e["op"] == "promote" for e in w["generations"][g]["decision_logs"].get(arm, [])) for w in W) for g in range(G + 1)]
    desc["retired_per_gen"][arm] = [statistics.mean(sum(e["op"] == "retire" for e in w["generations"][g]["decision_logs"].get(arm, [])) for w in W) for g in range(G + 1)]
    desc["active_size_per_gen"][arm] = [statistics.mean(len(w["generations"][g]["arms"][arm]["lib"]) for w in W) for g in range(G + 1)]
rates = {t: {a: [statistics.mean(rate(w, g, a, t) for w in W) for g in range(G + 1)] for a in ARMS} for t in ("UNF", "MOTIF4", "ALL")}
compute = {a: statistics.mean(sum(x[1] for g in range(G + 1) for x in rows(w, g, a, "ALL") + [r for r in w["generations"][g]["arms"][a]["tests"]["motif"] if r[3] < 4]) for w in W) for a in ARMS}
compute["improvement_ops_cum_final"] = {k: statistics.mean(w["generations"][G]["inv_ops_cum"][k] for w in W) for k in W[0]["generations"][G]["inv_ops_cum"]}
out = {"n_worlds": len(W), "seeds": [w["seed"] for w in W], "final_gen": G, "contrasts": C, "supported": S, "verdict": verdict,
       "rates": rates, "descriptive": desc, "compute": compute}
json.dump(out, open(sys.argv[1], "w"), indent=1)
for k, v in C.items():
    print(f"{k:34s} {v['mean']:+.4f} [{v['ci95'][0]:+.4f},{v['ci95'][1]:+.4f}] lcb {v['lcb95_one_sided']:+.4f} p {v['p_boot']:.4f} wins {v['wins']}/{v['n']}")
print("SUPPORTED", json.dumps(S)); print("VERDICT", verdict)
for t in ("UNF", "MOTIF4"):
    print(t, {a: [round(x, 3) for x in r] for a, r in rates[t].items()})
print("DESC", json.dumps(desc))
