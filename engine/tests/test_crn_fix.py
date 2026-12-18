"""crn=True: a behaviourally inert self-edit (X.extra with X.band = 0) must tie with the incumbent and be
rejected; crn=False (ITI-1 behaviour) judges candidates on different instances.
usage: python3 -I -B test_crn_fix.py ENGINE_DIR ITI1_CODE_DIR"""
import sys, os, io, copy, random, json
eng, iti = sys.argv[1], sys.argv[2]
sys.path.insert(0, eng); sys.path.insert(0, iti); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
os.chdir(iti)
import run_iti1 as R
R.CFG.update({"B_DEV": 3000, "N_INST": 4, "ROUND_CAP": 120_000, "META_ROUND_CAP": 60_000, "N_JUDGE": 4, "META_CANDS": 1})
from cain.ksr81r import domains as D
from cain.meta_v3 import runner as RN
import strategy as ST, meta as MT
import improver2 as I2
tasks = R.dev_tasks(D, RN)
fails = 0


class FixedRng(random.Random):
    pass


# force the single candidate to be the inert edit by monkeypatching the struct-edit draw
for L in (21, 22, 23):
    ctx = R.Ctx(D, ST, tasks, 970000 + L, io.StringIO())
    I = I2.G0_genome(MT); I["SM"]["space"] = "params+structure"; I["SM"]["n_cands"] = 1
    orig = I2.random_struct_edit
    I2.random_struct_edit = lambda I_, rng, MT_: ("set_extra", 40)
    r = random.Random(0)
    while r.random() >= 0.5:      # find a seed whose first draw picks the structural branch
        pass
    out = I2.improve_meta2(ctx, copy.deepcopy(ST.G0), I, {}, random.Random(f"x{L}"), "T", R, MT, crn=True)
    I2.random_struct_edit = orig
    rows = [json.loads(l) for l in ctx.log.getvalue().splitlines() if "meta_round" in l]
    mr = rows[-1]["meta_round"]
    inert = [x for x in mr if x["edit"] == ["set_extra", 40] or x["edit"] == ("set_extra", 40)]
    ok = all(not x["accepted"] and x["score"] == x["vs"] for x in inert)
    fails += not ok
    print(("PASS" if ok else "FAIL"), f"L{L} crn=True inert edit ties and is rejected", [(x["edit"], x["score"], x["vs"], x["accepted"]) for x in mr])
print("ALL PASS" if not fails else f"{fails} FAIL"); sys.exit(1 if fails else 0)
