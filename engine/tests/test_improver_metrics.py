"""improver_metrics on a hand-built log whose every metric is known in advance."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import improver_metrics as IM
E = lambda *e: [list(x) for x in e]
rows = [
 {"tag": "G1", "diagnosis": [["frac_budget", ">", 0.5]]},
 {"tag": "G1", "edits": E(("a", 1)), "prop_gain": 0.10, "acc_gain": 0.10, "accepted": True,  "ops_total_round": 100},
 {"tag": "G1", "edits": E(("b", 1)), "prop_gain": 0.00, "accepted": False, "ops_total_round": 200},
 {"tag": "G1", "edits": E(("c", 1)), "prop_gain": 0.20, "acc_gain": 0.00, "accepted": False, "ops_total_round": 300},
 {"tag": "G1", "edits": E(("b", 1)), "prop_gain": -0.1, "accepted": False, "ops_total_round": 400},          # repeat of a rejected edit
 {"tag": "G2", "edits": E(("d", 1)), "prop_gain": 0.05, "acc_gain": 0.02, "accepted": False, "ops_total_round": 50},
 {"tag": "G2", "edits": E(("e", 1)), "prop_gain": 0.00, "accepted": False, "ops_total_round": 100},
 {"tag": "G2", "operator_invention": "m0", "edits": [], "acc_gain": 0.06, "accepted": True, "ops_total_round": 600},
 {"tag": "G2", "operator_invention": "m1", "edits": [], "result": "not applicable", "accepted": False, "ops_total_round": 600},
 {"tag": "G2meta", "meta_round": [{"accepted": True}, {"accepted": False}, {"accepted": False}, {"accepted": False}], "I_out": {}},
]
m = IM.metrics([json.dumps(r) for r in rows], margin=0.05)
want = {"proposals": 6, "screened": 3, "accepted": 2, "ops": 1000,
        "hit_rate": 3 / 6, "true_hit_rate": 1 / 6, "screen_precision": 2 / 3,
        "optimism": ((0.10 - 0.10) + (0.20 - 0.0) + (0.05 - 0.02)) / 3,
        "diagnosis_lift": 2 / 4 - 1 / 2, "repeat_failure_rate": 1 / 6,
        "invention_success": 1.0, "invented_tried": 1, "ops_per_accept": 500.0,
        "gain_per_Mops": (0.10 + 0.06) * 1e6 / 1000, "selfmod_accept_rate": 0.25, "selfmod_tried": 4}
bad = [k for k in want if not (abs(m[k] - want[k]) < 1e-9 if isinstance(want[k], float) else m[k] == want[k])]
for k in want:
    print(("FAIL " if k in bad else "PASS ") + k, m[k])
e = IM.metrics([])
ok_empty = e["proposals"] == 0 and e["hit_rate"] is None and e["ops_per_accept"] is None
print(("PASS" if ok_empty else "FAIL") + " empty log gives None, not division errors")
print("ALL PASS" if not bad and ok_empty else "FAILURES"); sys.exit(1 if bad or not ok_empty else 0)
