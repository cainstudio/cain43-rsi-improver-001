"""Self-test specs for dev_equiv.py: two copies of dev tasks (must be true) and two non-dev targets (false)."""
from cain.ksr81r import domains as D
_seq = [t for t, v in D.TASKS_BY_ID.items() if v["domain"] == "sequential" and not t.startswith("inf_")][:2]
SPECS = [{"id": "eqtest_copy_" + t, "family": "t", "category": "B", "domain": "sequential", "tier": 4,
          "out_type": D.TASKS_BY_ID[t]["out_type"], "fn": D.TASKS_BY_ID[t]["fn"]} for t in _seq]
SPECS += [{"id": "eqtest_new_sumsq", "family": "t", "category": "B", "domain": "sequential", "tier": 4, "out_type": "int",
           "fn": lambda inp: sum(x * x * 3 + 7 for x in inp[0]) - 11},
          {"id": "eqtest_new_rev3", "family": "t", "category": "B", "domain": "sequential", "tier": 4, "out_type": "list",
           "fn": lambda inp: [x * 3 - 1 for x in inp[0][::-1]]}]
