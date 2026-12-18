"""B1 test (RSI Breakthrough stage 2, development tasks only; no held-out data).
Question: do single-edit effects replicate across independent instance sets of the size the improver uses?
Design: from S0, draw E random single edits (fixed seed). Evaluate S0 and each child on K independent
fresh instance sets of N instances (paired: parent and child see the same instances). For each edit and set,
d = child solve - parent solve. Report:
  - split-half reliability: correlation across edits of d on set 1 v set 2 (what improve() relies on);
  - variance decomposition: between-edit variance of the true mean effect v within-edit (set-to-set) noise;
  - share of edits whose mean effect over all K sets is > 0, and the N needed for a 0.05 effect at that noise.
  python3 -I -B b1_noise_test.py RERUN_DIR ITI1_DIR OUT_JSON [E K N]"""
import sys, os, json, random, statistics as st, time, copy
rerun, iti1, out = sys.argv[1:4]
E, K, N = (int(x) for x in (sys.argv[4:7] if len(sys.argv) > 6 else (16, 4, 20)))
sys.path.insert(0, rerun); sys.path.insert(0, iti1)
os.chdir(iti1)
import run_iti1 as R
from cain.ksr81r import domains as D
from cain.meta_v3 import runner as RN
import strategy as ST, meta as MT
tasks = R.dev_tasks(D, RN)
log = open(os.devnull, "w")
ctx = R.Ctx(D, ST, tasks, 424200, log)         # lineage label outside ITI-1's seed space
rng = random.Random("b1|edits|20261218")
S0 = copy.deepcopy(ST.G0); edits = []
while len(edits) < E:
    e = MT.random_edit(S0, rng, rng.choice(MT.EDIT_TYPES)); c = MT.apply_edit(S0, e)
    if c is not None and ST.shash(c) != ST.shash(S0) and all(ST.shash(c) != ST.shash(x[1]) for x in edits):
        edits.append((e, c))
t0 = time.time(); B = R.CFG["B_DEV"]
d = [[None] * K for _ in range(E)]; parent = []
for k in range(K):
    inst = ctx.instances(f"b1set{k}", N)
    p = ctx.run_seq(S0, inst, B)["solve"]; parent.append(p)
    for i, (e, c) in enumerate(edits):
        d[i][k] = ctx.run_seq(c, inst, B)["solve"] - p
    print(json.dumps({"set": k, "parent_solve": p, "t": round(time.time() - t0)}), flush=True)
means = [st.mean(x) for x in d]
within = st.mean([st.variance(x) for x in d])            # noise variance of one set's d
total_between = st.variance(means)                       # = true var + within/K
true_var = max(0.0, total_between - within / K)
r12 = st.correlation([x[0] for x in d], [x[1] for x in d]) if st.pstdev([x[0] for x in d]) > 0 and st.pstdev([x[1] for x in d]) > 0 else None
res = {"E": E, "K": K, "N": N, "B_DEV": B, "parent_solve_per_set": parent,
       "edits": [{"edit": e, "d_per_set": x, "mean": m} for (e, _), x, m in zip(edits, d, means)],
       "split_half_r_set1_v_set2": r12,
       "noise_sd_one_set": within ** 0.5, "true_effect_sd": true_var ** 0.5,
       "reliability_one_set": (true_var / (true_var + within)) if (true_var + within) > 0 else None,
       "share_mean_gt0": sum(m > 0 for m in means) / E, "share_mean_eq0": sum(m == 0 for m in means) / E,
       "ops": ctx.ops, "wall_s": round(time.time() - t0)}
json.dump(res, open(out, "w"), indent=1, default=str)
print(json.dumps({k: v for k, v in res.items() if k != "edits"}, default=str))
