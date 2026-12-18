#!/usr/bin/env python3
"""PS2 analysis (b731b1). Unit = lineage. Paired lineage bootstrap (20,000 resamples, fixed seed) for arm contrasts.
System compute charged to an arm = its meta ops + its gate ops (candidate side) + the shared G0 gate ops it needed;
audit ops are measurement, not system compute, and are reported separately.
    python3 -I -B analyze_ps2.py RAW_DIR OUT_JSON"""
import glob, json, os, random, statistics, sys

RAW, OUT = sys.argv[1], sys.argv[2]
W = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(RAW, "*.json")))]
ARMS = [a for a in ("SINGLE", "RECHECK", "SINGLE_2X", "RANDOM_EDIT", "NONE") if a in W[0]["arms"]]
CONTRASTS = [("RECHECK", "SINGLE"), ("SINGLE", "RANDOM_EDIT"), ("RECHECK", "RANDOM_EDIT"), ("SINGLE", "NONE"), ("RECHECK", "NONE"),
             ("SINGLE_2X", "SINGLE"), ("RECHECK", "SINGLE_2X")]


def boot(d, name):
    rng = random.Random(f"ps2-boot|{name}"); n = len(d)
    bs = sorted(statistics.fmean(rng.choices(d, k=n)) for _ in range(20000))
    return {"mean": round(statistics.fmean(d), 5), "ci95": [round(bs[500], 5), round(bs[19499], 5)],
            "p_one_sided_le0": round(sum(b <= 0 for b in bs) / 20000, 5), "n": n, "wins": sum(x > 0 for x in d), "losses": sum(x < 0 for x in d)}


def sys_ops(w, a):
    o = w["ops"]; r = w["arms"][a]
    g = o["gate"].get(a, 0) + (o["gate"].get("G0_shared", 0) if r["changed"] else 0)
    return o["meta"].get(a, 0) + g


out = {"n_lineages": len(W), "lineages": [w["lineage"] for w in W], "arms": {}, "contrasts": {}}
for a in ARMS:
    rows = [w["arms"][a] for w in W]
    vy = [r["validated_yield"] for r in rows]
    ch = [r for r in rows if r["changed"]]
    pro = [r for r in ch if r["promotion"] == "PROMOTED"]
    out["arms"][a] = {
        "validated_yield": boot(vy, f"vy|{a}"),
        "changed": len(ch), "promoted": len(pro),
        "false_promotions_audit_le_0": sum(r["audit_mean_chosen"] <= 0 for r in pro),
        "false_rejections_audit_ge_0.03": sum(r["audit_mean_chosen"] >= 0.03 for r in ch if r["promotion"] != "PROMOTED"),
        "chosen_audit_mean_all_changed": round(statistics.fmean(r["audit_mean_chosen"] for r in ch), 5) if ch else None,
        "chosen_harmful_audit_le_-0.03": sum(r["audit_mean_chosen"] <= -0.03 for r in ch),
        "system_ops_mean": round(statistics.fmean(sys_ops(w, a) for w in W)),
        "validated_yield_per_Mop": round(statistics.fmean(vy) / (statistics.fmean(sys_ops(w, a) for w in W) / 1e6), 6) if statistics.fmean(sys_ops(w, a) for w in W) else None,
        "hypotheses_chosen": [ (r["meta"].get("hypothesis") or [m["hypothesis"] for m in r["meta"].get("meta3_round", []) if m.get("accepted") and m["hypothesis"] != "RECHECK"]) for r in rows]}
for a, b in CONTRASTS:
    if a in ARMS and b in ARMS:
        out["contrasts"][f"{a}-{b}"] = boot([w["arms"][a]["validated_yield"] - w["arms"][b]["validated_yield"] for w in W], f"{a}-{b}")
out["audit_ops_mean"] = round(statistics.fmean(sum(w["ops"]["audit"].values()) for w in W))
json.dump(out, open(OUT, "w"), indent=1)
print(json.dumps({k: out[k] for k in ("n_lineages", "contrasts")}, indent=1))
for a, v in out["arms"].items():
    print(a, {k: v[k] for k in ("validated_yield", "changed", "promoted", "false_promotions_audit_le_0", "false_rejections_audit_ge_0.03", "chosen_harmful_audit_le_-0.03", "system_ops_mean", "validated_yield_per_Mop")})
