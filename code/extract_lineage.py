#!/usr/bin/env python3
"""Derive GENERATION_LINEAGE.json from the raw world files (no new computation, no judgement).
Usage: extract_lineage.py OUT.json confirm/world_*.json"""
import json, sys
out = []
for f in sys.argv[2:]:
    w = json.load(open(f)); gens = []
    for g in w["generations"]:
        gens.append({"generation": f"G{g['gen']}", "parent": f"G{g['gen']-1}" if g["gen"] else None,
                     "inherited_library": g["arms"]["LIB_INHERIT"]["lib"],
                     "candidates": g["promotion_log"],
                     "promoted": [p["cand"] for p in g["promotion_log"] if p["promoted"]],
                     "rejected": [p["cand"] for p in g["promotion_log"] if not p["promoted"]],
                     "dev_solved": g["dev_solved_E"], "dev_n": g["dev_n"],
                     "invention_ops_cumulative": g["inv_ops_E_cum"],
                     "true_motifs_in_library": sum(m in w["motifs"] for m in g["lib_E"])})
    out.append({"world_seed": w["seed"], "code_sha256": w["code_sha256"], "latent_motifs": w["motifs"], "lineage": gens})
json.dump(out, open(sys.argv[1], "w"), indent=1)
print(len(out), "lineages,", sum(len(x["lineage"]) for x in out), "generation records")
