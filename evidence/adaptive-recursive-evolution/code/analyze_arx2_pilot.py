#!/usr/bin/env python3
"""Descriptive summary of ARX-2 worlds (dev pilot only). Usage: analyze_arx2_pilot.py world_*.json"""
import json, statistics as S, sys
W = []
for f in sys.argv[1:]:
    try:
        W.append(json.load(open(f)))
    except Exception:
        pass
G = len(W[0]["generations"])
def rate(w, g, arm):
    r = [x for s in ("unseen", "struct") for x in w["generations"][g]["arms"][arm]["tests"][s]]; return sum(x[0] for x in r) / len(r)
print("worlds", len(W))
for arm in W[0]["generations"][0]["arms"]:
    print(f"UNF {arm:18s}", [round(S.mean(rate(w, g, arm) for w in W), 3) for g in range(G)])
print("theta GEN final", [w["generations"][-1]["theta"]["GEN"] for w in W])
print("sigma GEN final", [round(w["generations"][-1]["sigma"]["GEN"], 2) for w in W])
print("improvement ops final", {k: S.mean(w["generations"][-1]["improvement_ops_cum"][k] for w in W) for k in W[0]["generations"][-1]["improvement_ops_cum"]})
print("MATCHED budget final", S.mean(w["generations"][-1]["arms"]["MATCHED"]["budget"] for w in W))
for k in ("THETA0", "GEN_FINAL", "GEN_FIXED_SIGMA_FINAL", "GEN_RANDOM_FINAL", "BASE"):
    t = [w["transplant"][k] for w in W]
    print(f"transplant {k:22s} unf {S.mean(x['unf_rate'] for x in t):.3f} matched {S.mean(x.get('matched_unf_rate', 0) for x in t):.3f} ops {S.mean(x.get('improve_ops', 0) for x in t):.0f}")
adopt = sum(1 for w in W for g in w["generations"] if any(t["origin"] == "MUTANT" and t["theta"] == g["theta"]["GEN"] for t in g["meta_trials"]["GEN"]) and not any(t["origin"] == "PARENT" and t["theta"] == g["theta"]["GEN"] for t in g["meta_trials"]["GEN"]))
print("generations where GEN adopted a machine-generated mutant:", adopt, "of", len(W) * G)
