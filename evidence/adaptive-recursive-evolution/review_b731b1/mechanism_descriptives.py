#!/usr/bin/env python3
"""Descriptive failure-mechanism measurements from LIB-1's published raw records (no new runs).
Usage: python3 -I mechanism_descriptives.py LIB1_CLONE OUT_JSON"""
import glob, json, os, statistics as st, sys
C, OUT = sys.argv[1], sys.argv[2]
W = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(C, "confirm", "world_*.json")))]
G = len(W[0]["generations"]) - 1
R = {"n_worlds": len(W), "source": "la-lib1-90ab58 @ d5005f4 confirm/world_*.json", "kind": "DESCRIPTIVE (observational on published raw; not a controlled experiment)"}
# M1 gate: promotions with zero dev2 gain (ties pass the batch gate: s >= base)
ent = [e for w in W for g in w["generations"] for e in g["promotion_log"]]
pro = [e for e in ent if e["promoted"]]
R["M1_gate"] = {"candidates_logged": len(ent), "promoted": len(pro),
                "promoted_with_zero_dev2_gain": sum(e["dev2_after"] == e["dev2_before"] for e in pro),
                "promoted_with_positive_gain": sum(e["dev2_after"] > e["dev2_before"] for e in pro),
                "rejected": len(ent) - len(pro),
                "gate_rule": "promote_batch: top-3 added together, kept iff dev2 solves do not drop (s >= base); dev2 = motif tasks only; no cost or unfamiliar-task term"}
B = W[0]["generations"][0]["arms"]["BASE"]["budget"]
# M2 budget exhaustion on unfamiliar tasks: tasks BASE solves but LIB_INHERIT fails, and LIB's ops on those
def pairs(split):
    lost = gained = 0; lost_at_budget = 0; ops_ratio_both = []
    per_gen = []
    for g in range(G + 1):
        lg = gg = 0
        for w in W:
            b = w["generations"][g]["arms"]["BASE"]["tests"][split]; l = w["generations"][g]["arms"]["LIB_INHERIT"]["tests"][split]
            for rb, rl in zip(b, l):
                if rb[0] and not rl[0]:
                    lost += 1; lg += 1; lost_at_budget += rl[1] >= B
                if rl[0] and not rb[0]:
                    gained += 1; gg += 1
                if rb[0] and rl[0] and rb[1] > 0:
                    ops_ratio_both.append(rl[1] / rb[1])
        per_gen.append({"gen": g, "lost_vs_BASE": lg, "gained_vs_BASE": gg})
    return {"tasks_BASE_solves_LIB_fails": lost, "of_which_LIB_hit_budget": lost_at_budget, "tasks_LIB_solves_BASE_fails": gained,
            "median_ops_ratio_LIB_over_BASE_when_both_solve": round(st.median(ops_ratio_both), 3) if ops_ratio_both else None,
            "share_both_solved_where_LIB_costs_more": round(sum(x > 1 for x in ops_ratio_both) / len(ops_ratio_both), 3) if ops_ratio_both else None,
            "per_generation": per_gen}
R["M2_unfamiliar_budget_exhaustion"] = {s: pairs(s) for s in ("test_unseen", "test_struct", "test_motif")}
R["M3_library"] = {"mean_size_per_gen": [round(st.fmean(len(w["generations"][g]["lib_E"]) for w in W), 2) for g in range(G + 1)],
                   "dev_solve_rate_E_per_gen": [round(st.fmean(w["generations"][g]["dev_solved_E"] / w["generations"][g]["dev_n"] for w in W), 3) for g in range(G + 1)]}
json.dump(R, open(OUT, "w"), indent=1); print(json.dumps(R, indent=1))
