"""Stage-2 diagnostic on ITI-1 pilot logs (development tasks only; no held-out data).
Why does the improver accept almost nothing? Competing explanations:
 (a) proposals are bad: prop_gain <= 0 for most;
 (b) proposal-split gains do not replicate on the acceptance split (noisy evaluation);
 (c) margin too strict: acc solve gain > 0 but < margin."""
import json, glob, sys, collections, statistics as st
rows = []
for f in glob.glob(sys.argv[1] + "/L*/log_*.jsonl"):
    arm = f.rsplit("log_", 1)[1][:-6]
    for l in open(f):
        r = json.loads(l)
        if "prop_gain" in r and "operator_invention" not in r:
            r["arm"] = arm; rows.append(r)
n = len(rows); pos = [r for r in rows if r["prop_gain"] > 0]
tested = [r for r in pos if "acc_gain" in r]
acc_pos = [r for r in tested if r["acc_gain"] > 0]
acc_margin = [r for r in tested if r["acc_gain"] >= 0.02]
accepted = [r for r in rows if r.get("accepted")]
print(f"S-edit proposals: {n}; prop_gain>0: {len(pos)} ({len(pos)/n:.1%}); tested on acceptance split: {len(tested)}")
print(f"  of tested: acc solve gain >0: {len(acc_pos)}; >=0.02 (margin): {len(acc_margin)}; accepted: {len(accepted)}")
print(f"  acc_gain values of tested: {collections.Counter(round(r['acc_gain'],3) for r in tested).most_common(8)}")
pg = [r["prop_gain"] for r in tested]; ag = [r["acc_gain"] for r in tested]
if len(tested) > 2:
    print(f"  corr(prop_gain score, acc solve gain) = {st.correlation(pg, ag):+.2f}  (n={len(tested)})")
print(f"  prop_gain distribution of all proposals: zero {sum(r['prop_gain']==0 for r in rows)}, "
      f"negative {sum(r['prop_gain']<0 for r in rows)}, positive {len(pos)}")
by = collections.Counter(r["edits"][0][0] for r in rows); byp = collections.Counter(r["edits"][0][0] for r in pos)
print("  edit type: proposals / prop_gain>0:", {k: f"{v}/{byp.get(k,0)}" for k, v in by.most_common()})
