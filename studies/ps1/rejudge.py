#!/usr/bin/env python3
"""PS1 calibration follow-up R1 (development, b731b1): why did 11 inner-judge winners all fail the outer gate?
For each winner (incumbent P -> candidate C) recorded in the calibration meta3 logs, rebuild both improvers from the
logged edits, then measure C - P on N fresh paired seeds under two settings:
  J  judge-like : improve2 from S0, cap META_ROUND_CAP (250k), 12 fresh instances; solve rate and judge score
  G  gate-like  : exp1.Y (cap ROUND_CAP 400k, 48 fresh IN instances); solve rate
Lineage ids are 'rj-*' (new, never confirmatory). Nothing reads HELDOUT.
    python3 -I -B rejudge.py CALIB_JSON [CALIB_JSON ...] --out OUT.json [--seeds 16] [--workers 2]"""
import copy, io, itertools, json, os, random, statistics, sys
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(ROOT, "engine")); sys.path.insert(0, HERE)
import ps1, improver2 as I2, improver3 as I3, exp1

R, MT, ST, CFG = ps1.R, ps1.MT, ps1.ST, exp1.CFG


def pairs_from(path):
    """Rebuild (incumbent, winner) improver pairs from one calibration record. Self-check: replaying all logged
    accepted edits must reproduce the recorded candidate's behaviour hash."""
    r = json.load(open(path)); snaps = r["snapshots"]; out = []
    for arm in ("HYP_FROZEN", "HYP_LEARN"):
        for g in r["generations"][arm]:
            mr = g.get("meta_record") or {}
            if not mr.get("meta3_round"): continue
            best = copy.deepcopy(snaps[g["improver_before"]]); best.setdefault("H", I3.H0(MT))
            for i, h in enumerate(mr["meta3_round"]):
                if "accepted" not in h: continue
                kind, e = h["edit"]
                if h["hypothesis"] == "RANDOM_FILL":
                    C = (I2.apply_struct_edit(best, e, MT) if kind == "struct" else
                         (lambda Mc: None if Mc is None else {**copy.deepcopy(best), "M": Mc})(MT.apply_meta_edit(best["M"], e)))
                else:
                    C = I3._apply(best, kind, e, MT)
                if C is None: raise SystemExit(f"cannot rebuild {path} {arm} g{g['gen']} #{i}")
                if h["accepted"]:
                    out.append({"source": os.path.basename(path), "arm": arm, "gen": g["gen"], "idx": i, "hypothesis": h["hypothesis"],
                                "edit": h["edit"], "judge_recorded": [h["score"], h["vs"]], "P": copy.deepcopy(best), "C": C,
                                "gate_recorded": g["gate"].get("mean_diff"), "lineage": r["lineage"]})
                    best = C
            want = exp1.bhash(snaps[g["candidate"]])
            if exp1.bhash(best) != want: raise SystemExit(f"replay mismatch {path} {arm} g{g['gen']}")
    return out


def J(L, I, s):
    ctx = ps1.Ctx(L, io.StringIO()); ctx.ctr = 0
    S, _, o = I2.improve2(ctx, ps1.S0, copy.deepcopy(I), {}, random.Random(f"{L}|J|{s}"), CFG["META_ROUND_CAP"], f"J:{s}", R, MT, itag=f"J:{s}")
    ev = ps1.Ctx(L, io.StringIO()); ev.ctr = 0
    sc = I2.run_seq2(ev, S, ev.instances(f"JUDGE:{s}", CFG["N_JUDGE"]), CFG["B_DEV"])
    return {"solve": sc["solve"], "score": sc["score"], "ops": o + sc["ops"]}


def job(a):
    k, L, which, I, s = a
    if which == "J": return k, which, s, J(L, I, s)
    y = exp1.Y(L, I, f"RG{s}|x", "IN"); return k, which, s, {"solve": y["solve"], "ops": y["improve_ops"] + y["eval_ops"]}


def mci(d):
    m = statistics.fmean(d); n = len(d)
    if n < 2: return m, None
    se = statistics.stdev(d) / n ** 0.5; return m, [m - 2.131 * se, m + 2.131 * se] if n == 16 else ([m - 2.040 * se, m + 2.040 * se] if n == 32 else [m - 2 * se, m + 2 * se])


def main():
    a = sys.argv[1:]; out = a[a.index("--out") + 1]; N = int(a[a.index("--seeds") + 1]) if "--seeds" in a else 16
    W = int(a[a.index("--workers") + 1]) if "--workers" in a else 2
    srcs = [x for x in a if x.endswith(".json") and x != out]
    P_all = [p for s in srcs for p in pairs_from(s)]
    P, dup = [], {}
    for p in P_all:                                   # identical (incumbent, candidate) behaviour pairs are measured once
        key = (exp1.bhash(p["P"]), exp1.bhash(p["C"]))
        if key in dup: dup[key]["also_recorded_as"].append(f"{p['source']}:{p['arm']}:g{p['gen']}:#{p['idx']}"); continue
        p["also_recorded_as"] = []; dup[key] = p; P.append(p)
    print(f"rebuilt {len(P_all)} winner records -> {len(P)} distinct pairs (replay self-check passed)", flush=True)
    jobs = []
    for k, p in enumerate(P):
        L = f"rj-{p['lineage']}-{p['arm']}-g{p['gen']}"
        for s in range(N):
            for role in ("P", "C"):
                for which in ("J", "G"):
                    jobs.append(((k, role), L, which, p[role], s))
    res = {}
    os.nice(15)
    with Pool(W) as pool:
        for n, ((k, role), which, s, v) in enumerate(pool.imap_unordered(job, jobs, chunksize=2)):
            res[(k, role, which, s)] = v
            if n % 50 == 0: print(f"{n}/{len(jobs)}", flush=True)
    rows = []
    for k, p in enumerate(P):
        row = {x: p[x] for x in ("source", "arm", "gen", "idx", "hypothesis", "edit", "judge_recorded", "gate_recorded", "also_recorded_as")}
        row["P_bhash"], row["C_bhash"] = exp1.bhash(p["P"]), exp1.bhash(p["C"])
        for which in ("J", "G"):
            d = [res[(k, "C", which, s)]["solve"] - res[(k, "P", which, s)]["solve"] for s in range(N)]
            m, ci = mci(d); row[f"{which}_diff_solve"] = {"mean": round(m, 4), "ci95": [round(x, 4) for x in ci], "per_seed": [round(x, 4) for x in d]}
            row[f"{which}_ops_ratio"] = round(statistics.fmean(res[(k, "C", which, s)]["ops"] for s in range(N)) /
                                              statistics.fmean(res[(k, "P", which, s)]["ops"] for s in range(N)), 4)
        dj = [res[(k, "C", "J", s)]["score"] - res[(k, "P", "J", s)]["score"] for s in range(N)]
        row["J_diff_score"] = {"mean": round(statistics.fmean(dj), 4), "share_positive": round(sum(x > 0 for x in dj) / N, 4)}
        g = row["G_diff_solve"]["per_seed"]       # gate operating characteristic from these seeds: all 2-seed means
        two = [(x + y) / 2 for x, y in itertools.combinations(g, 2)]
        row["gate_accept_rate_est"] = round(sum(t >= exp1.DELTA_G - 1e-12 for t in two) / len(two), 4)
        rows.append(row)
    summ = {"kind": "DEVELOPMENT follow-up R1 (not confirmatory); lineage ids rj-*", "n_winner_records": len(P_all), "n_pairs": len(rows), "seeds_per_pair": N,
            "pooled_J_diff_solve": round(statistics.fmean(r["J_diff_solve"]["mean"] for r in rows), 4),
            "pooled_G_diff_solve": round(statistics.fmean(r["G_diff_solve"]["mean"] for r in rows), 4),
            "pairs_J_ci_above_0": sum(r["J_diff_solve"]["ci95"][0] > 0 for r in rows),
            "pairs_G_ci_above_0": sum(r["G_diff_solve"]["ci95"][0] > 0 for r in rows),
            "pairs_G_ci_below_0": sum(r["G_diff_solve"]["ci95"][1] < 0 for r in rows),
            "per_seed_sd_G_pooled": round(statistics.fmean(statistics.stdev(r["G_diff_solve"]["per_seed"]) for r in rows), 4)}
    json.dump({"summary": summ, "pairs": rows, "cfg": {"seeds": N, "delta_G": exp1.DELTA_G, "META_ROUND_CAP": CFG["META_ROUND_CAP"],
               "ROUND_CAP": CFG["ROUND_CAP"], "N_JUDGE": CFG["N_JUDGE"], "N_EVAL": exp1.N_EVAL}}, open(out, "w"), indent=1)
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
