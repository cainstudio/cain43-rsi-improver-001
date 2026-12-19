#!/usr/bin/env python3
"""Derive ARX-1 machine-readable records from confirm/world_*.json (run after the raw lock; descriptive only).
Writes CAPABILITY_REGISTRY.json, CAPABILITY_SELECTION_RESULTS.json, CAPABILITY_RETIREMENT_RESULTS.json,
GENERATION_LINEAGE.json, IMPROVEMENT_PROVENANCE.json, RECURSIVE_CAUSAL_CHAIN.json."""
import glob, json, statistics as S
W = [json.load(open(f)) for f in sorted(glob.glob("confirm/world_*.json"))]
A = json.load(open("confirm/ANALYSIS.json"))
reg = []
for w in W:
    last = w["generations"][-1]
    for arm, caps in last["capabilities"].items():
        for c in caps:
            reg.append({"world": w["seed"], "lineage_arm": arm, **c})
json.dump({"note": "every capability ever created in every lineage arm, final state; RETIRED records keep their evidence",
           "n": len(reg), "capabilities": reg}, open("CAPABILITY_REGISTRY.json", "w"), indent=0)
sel = {"strategy_choices_META_per_gen": A["descriptive"]["strategy_choice_counts_per_gen"],
       "meta_lite_trigger_rate_per_gen": A["descriptive"]["meta_lite_trigger_rate_per_gen"],
       "fallback_first_activation": {"arms_with_f_gt_0": "ADAPT_FIXED always (f=0.5); META/META_LITE when S3/S4 chosen",
                                     "rows_solved_in_plain_phase_ADAPT_FIXED_final": S.mean(
            sum(1 for s in ("unseen", "struct", "motif") for r in w["generations"][-1]["arms"]["ADAPT_FIXED"]["tests"][s] if r[0] and not r[2])
            for w in W)},
       "contrasts": {k: {x: A["contrasts"][k][x] for x in ("mean", "ci95", "wins", "n")} for k in A["contrasts"]},
       "supported": A["supported"]}
json.dump(sel, open("CAPABILITY_SELECTION_RESULTS.json", "w"), indent=1)
ret = {"retired_per_gen": A["descriptive"]["retired_per_gen"], "active_size_per_gen": A["descriptive"]["active_size_per_gen"],
       "promoted_per_gen": A["descriptive"]["promoted_per_gen"],
       "retirements": [{"world": r["world"], "arm": r["lineage_arm"], "id": r["id"], "chain": r["chain"], "retired_gen": r.get("retired_gen"),
                        "loo": [e for e in r["evidence"] if "loo_with" in e]} for r in reg if r["status"] == "RETIRED"]}
json.dump(ret, open("CAPABILITY_RETIREMENT_RESULTS.json", "w"), indent=0)
lin = []
for w in W:
    for g in w["generations"]:
        lin.append({"world": w["seed"], "gen": g["gen"], "parent": (g["gen"] - 1) if g["gen"] else None,
                    "strategy": g["strategy"], "improvement_ops_cum": g["inv_ops_cum"],
                    "active": {a: [c["id"] for c in caps if c["status"] == "ACTIVE"] for a, caps in g["capabilities"].items()},
                    "retired": {a: [c["id"] for c in caps if c["status"] == "RETIRED"] for a, caps in g["capabilities"].items()}})
json.dump({"code_commit_frozen": "4ef038d", "lineage": lin}, open("GENERATION_LINEAGE.json", "w"), indent=0)
json.dump({"HUMAN_DESIGNED": ["strategies S0-S4", "cost gate", "leave-one-out retirement", "fallback-first activation",
                              "META argmax-over-menu rule", "META_LITE regression trigger", "meta-probe construction", "LIB-1 substrate"],
           "MACHINE_CHOSEN": ["META/META_LITE strategy choice per world and generation (counts in CAPABILITY_SELECTION_RESULTS.json)"],
           "MACHINE_GENERATED": ["library entries (LIB-1 compression of solved programs), with ids and provenance in CAPABILITY_REGISTRY.json"],
           "MACHINE_INVENTED_MECHANISMS": [],
           "note": "No mechanism in ARX-1 was invented by the system. Strategy choice was a tie-break toward S0 in most generations (dev audit 8/8; confirm: S0 chosen 105/128)."},
          open("IMPROVEMENT_PROVENANCE.json", "w"), indent=1)
json.dump({"claimed_chain": "better promotion strategy (META) -> better library -> better unfamiliar performance",
           "links": [{"link": "META strategy selection beats fixed human combination (ALL tasks)", "test": "H5", "supported": A["supported"]["H5_META_vs_ADAPT_FIXED_all"],
                      "mean": A["contrasts"]["H5_META_vs_ADAPT_FIXED_all"]["mean"]},
                     {"link": "META beats random strategy choice", "test": "H6", "supported": A["supported"]["H6_META_vs_RANDOM_STRATEGY_all"],
                      "mean": A["contrasts"]["H6_META_vs_RANDOM_STRATEGY_all"]["mean"]},
                     {"link": "META's library beats LIB-1's on unfamiliar tasks", "test": "H2", "supported": A["supported"]["H2_META_vs_LIB1_unfamiliar"],
                      "mean": A["contrasts"]["H2_META_vs_LIB1_unfamiliar"]["mean"]},
                     {"link": "net gain at matched compute on unfamiliar tasks", "test": "H1", "supported": A["supported"]["H1_META_vs_MATCHED_unfamiliar"],
                      "mean": A["contrasts"]["H1_META_vs_MATCHED_unfamiliar"]["mean"]}],
           "conclusion": "CHAIN BROKEN: no recursive causal improvement. H5 holds only because ADAPT_FIXED's near-empty library loses familiar-motif solves; META itself mostly reproduces LIB-1."},
          open("RECURSIVE_CAUSAL_CHAIN.json", "w"), indent=1)
print("records written", len(reg), "capabilities;", sum(r["status"] == "RETIRED" for r in reg), "retired")
