#!/usr/bin/env python3
"""PS1-EXP1 analysis (b731b1). Pure function of the raw lineage files; deterministic.
    python3 -I -B analyze.py RAW_DIR OUT_JSON [LINEAGE_IDS_FILE]
Every number in the reports is produced here, and the offline verifier recomputes it."""
import json, os, random, sys

ALPHA, BOOT, BOOT_SEED = 0.05, 10_000, "ps1-exp1-bootstrap"
LADDER = {"L2": ["L1"], "L3": ["L2"], "L4": ["L2"], "L5": ["L4"], "L6": ["L4"]}


def load(raw, ids=None):
    fs = sorted(f for f in os.listdir(raw) if f.endswith(".json"))
    recs = [json.load(open(os.path.join(raw, f))) for f in fs]
    if ids is not None:
        got = {r["lineage"] for r in recs}
        if got != set(ids): raise SystemExit(f"lineage set differs from the planned set: missing {sorted(set(ids) - got)}, extra {sorted(got - set(ids))}")
    return sorted(recs, key=lambda r: r["lineage"])


def y(rec, arm, pool):
    v = [c["outcome"] for c in rec["cells"] if c["arm"] == arm and c["pool"] == pool]
    if not v: raise KeyError(f"{rec['lineage']}: no cells for {arm}/{pool}")
    return sum(v) / len(v)


def boot_lb(diffs, seed):
    """One-sided lower bound and bootstrap p (share of resampled means <= 0), lineage-level resampling."""
    rng, n = random.Random(f"{BOOT_SEED}|{seed}"), len(diffs)
    ms = sorted(sum(diffs[rng.randrange(n)] for _ in range(n)) / n for _ in range(BOOT))
    p = sum(m <= 0 for m in ms) / BOOT
    return ms[int(ALPHA * BOOT)], p


def contrast(recs, name, f):
    d = [f(r) for r in recs]
    lb, p = boot_lb(d, name)
    return {"contrast": name, "n": len(d), "mean": round(sum(d) / len(d), 6), "lb95_one_sided": round(lb, 6), "p_boot": p, "per_lineage": [round(x, 6) for x in d]}


def analyze(recs):
    C = {}
    def add(name, f): C[name] = contrast(recs, name, f)
    add("L1:G0-FROZEN_S0", lambda r: y(r, "G0", "IN") - y(r, "FROZEN_S0", "IN"))
    add("L2:HYP_LEARN_G3-G0", lambda r: y(r, "HYP_LEARN_G3", "IN") - y(r, "G0", "IN"))
    add("L2:HYP_LEARN_G3-EXTRA_SEARCH", lambda r: y(r, "HYP_LEARN_G3", "IN") - y(r, "EXTRA_SEARCH", "IN"))
    add("L2:HYP_LEARN_G3-RANDOM_SELF_MOD", lambda r: y(r, "HYP_LEARN_G3", "IN") - y(r, "RANDOM_SELF_MOD", "IN"))
    add("L3:HYP_LEARN_G3-HYP_FROZEN_G3", lambda r: y(r, "HYP_LEARN_G3", "IN") - y(r, "HYP_FROZEN_G3", "IN"))
    add("L4:HYP_LEARN_G3-HYP_LEARN_G1", lambda r: y(r, "HYP_LEARN_G3", "IN") - y(r, "HYP_LEARN_G1", "IN"))
    add("L5:growth(G3-G2)-(G2-G1)", lambda r: (y(r, "HYP_LEARN_G3", "IN") - y(r, "HYP_LEARN_G2", "IN")) - (y(r, "HYP_LEARN_G2", "IN") - y(r, "HYP_LEARN_G1", "IN")))
    add("L5:HYP_LEARN_G3-ONE_SHOT_POOLED", lambda r: y(r, "HYP_LEARN_G3", "IN") - y(r, "ONE_SHOT_POOLED", "IN"))
    add("L6:HYP_LEARN_G3-G0@HELDOUT", lambda r: y(r, "HYP_LEARN_G3", "OUT") - y(r, "G0", "OUT"))
    # secondary (reported, never decide a level)
    S = {}
    def sec(name, f): S[name] = contrast(recs, name, f)
    sec("S:RAND_G3-G0 (original RSI-X meta-improver, L2-type)", lambda r: y(r, "RAND_G3", "IN") - y(r, "G0", "IN"))
    sec("S:HYP_FROZEN_G3-RAND_G3 (human-designed meta change)", lambda r: y(r, "HYP_FROZEN_G3", "IN") - y(r, "RAND_G3", "IN"))
    sec("S:G0-FROZEN_S0@HELDOUT", lambda r: y(r, "G0", "OUT") - y(r, "FROZEN_S0", "OUT"))
    sec("S:EXTRA_SEARCH-G0", lambda r: y(r, "EXTRA_SEARCH", "IN") - y(r, "G0", "IN"))
    sec("S:HYP_LEARN_G2-HYP_LEARN_G1", lambda r: y(r, "HYP_LEARN_G2", "IN") - y(r, "HYP_LEARN_G1", "IN"))
    sec("S:RAND_G3-G0@HELDOUT", lambda r: y(r, "RAND_G3", "OUT") - y(r, "G0", "OUT"))
    sec("S:HYP_FROZEN_G3-G0", lambda r: y(r, "HYP_FROZEN_G3", "IN") - y(r, "G0", "IN"))
    # Holm across the six levels: a level's p = max p over its contrasts (all must hold)
    lv = {}
    for k in ("L1", "L2", "L3", "L4", "L5", "L6"):
        cs = [v for n, v in C.items() if n.startswith(k + ":")]
        lv[k] = {"contrasts": [c["contrast"] for c in cs], "p": max(c["p_boot"] for c in cs), "all_positive_mean": all(c["mean"] > 0 for c in cs)}
    order = sorted(lv, key=lambda k: lv[k]["p"])
    stop = False
    for i, k in enumerate(order):
        thr = ALPHA / (len(order) - i)
        lv[k]["holm_threshold"] = round(thr, 6)
        ok = (not stop) and lv[k]["p"] <= thr and lv[k]["all_positive_mean"]
        if not ok: stop = True
        lv[k]["passes_statistics"] = ok
    for k in ("L1", "L2", "L3", "L4", "L5", "L6"):
        need = LADDER.get(k, [])
        lv[k]["status"] = "SUPPORTED" if lv[k]["passes_statistics"] and all(lv[n]["status"] == "SUPPORTED" for n in need) else (
            "NOT SUPPORTED" if not lv[k]["passes_statistics"] else "NOT SUPPORTED (ladder: requires " + ", ".join(need) + ")")
    return C, S, lv


def generations(recs):
    out = {}
    for arm in ("RAND", "HYP_FROZEN", "HYP_LEARN"):
        rows = []
        for k in range(1, recs[0]["gens"] + 1):
            gs = [r["generations"][arm][k - 1] for r in recs]
            rows.append({"gen": k, "accepted": sum(g["decision"] == "ACCEPTED" for g in gs), "rejected": sum(g["decision"] == "REJECTED" for g in gs),
                         "no_change": sum(g["decision"] == "NO_CHANGE" for g in gs), "n": len(gs),
                         "mean_gate_diff": round(sum(g["gate"]["mean_diff"] for g in gs) / len(gs), 6),
                         "mean_selfmod_ops": round(sum(g["meta_ops"] + g["gate_ops"] for g in gs) / len(gs))})
        out[arm] = rows
    return out


def causal_chain(recs):
    """Per HYP_LEARN lineage and generation: which hypothesis produced the accepted change, the weight it had when
    chosen (inherited from earlier generations' outcomes) and whether HYP_FROZEN at the same generation chose it."""
    chains = []
    for r in recs:
        ch = []
        for arm in ("HYP_LEARN", "HYP_FROZEN"):
            for g in r["generations"][arm]:
                mr = g.get("meta_record") or {}
                won = [x for x in mr.get("meta3_round", []) if x.get("accepted")]
                ch.append({"arm": arm, "gen": g["gen"], "decision": g["decision"], "applicable": mr.get("applicable"),
                           "tried": [x.get("hypothesis") for x in mr.get("meta3_round", []) if "accepted" in x],
                           "winning_hypotheses": [x.get("hypothesis") for x in won], "gate_mean_diff": g["gate"]["mean_diff"]})
        chains.append({"lineage": r["lineage"], "steps": ch})
    return chains


def compute(recs):
    arms = {}
    for r in recs:
        for c in r["cells"]:
            if c["pool"] != "IN": continue
            a = arms.setdefault(c["arm"], []); a.append(c["ops"])
    return {"final_cell_ops_mean_IN": {k: round(sum(v) / len(v)) for k, v in arms.items()},
            "selfmod_lineage_ops_mean": {a: round(sum(r["lineage_selfmod_ops"][a] for r in recs) / len(recs)) for a in ("RAND", "HYP_FROZEN", "HYP_LEARN")},
            "extra_search_rounds_mean": round(sum(r["extra_rounds"] for r in recs) / len(recs), 2),
            "cpu_s_total": round(sum(r["cpu_s"] for r in recs), 1), "wall_s_max": max(r["wall_s"] for r in recs)}


def main():
    raw, out = sys.argv[1], sys.argv[2]
    ids = [l.strip() for l in open(sys.argv[3]) if l.strip()] if len(sys.argv) > 3 else None
    recs = load(raw, ids)
    C, S, lv = analyze(recs)
    res = {"n_lineages": len(recs), "levels": lv, "primary": C, "secondary": S, "generations": generations(recs),
           "causal_chain": causal_chain(recs), "compute": compute(recs),
           "mean_Y": {f"{a}@{p}": round(sum(y(r, a, p) for r in recs) / len(recs), 6) for a in sorted({c["arm"] for c in recs[0]["cells"]}) for p in ("IN", "OUT")
                      if any(c["arm"] == a and c["pool"] == p for c in recs[0]["cells"])}}
    json.dump(res, open(out, "w"), indent=1, sort_keys=True)
    for k, v in lv.items(): print(k, v["status"], "p=", v["p"])


if __name__ == "__main__":
    main()
