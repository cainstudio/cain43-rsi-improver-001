"""Self-test specs for reach.py (development families only; NOT held-out material)."""
import sys
from cain.ksr81r import domains as D
_dev = [t for t, v in D.TASKS_BY_ID.items() if v["domain"] == "sequential"][:2]
SPECS = []
for t in _dev:
    v = D.TASKS_BY_ID[t]
    SPECS.append({"id": "selftest_plain_" + t, "family": "selftest", "category": "B", "domain": v["domain"],
                  "tier": 4, "out_type": v["out_type"], "fn": v["fn"]})
    SPECS.append({"id": "selftest_starved_" + t, "family": "selftest", "category": "B", "domain": v["domain"],
                  "tier": 4, "out_type": v["out_type"], "fn": v["fn"], "budget_scale": 0.001})
    SPECS.append({"id": "selftest_noisy_" + t, "family": "selftest", "category": "B", "domain": v["domain"],
                  "tier": 4, "out_type": v["out_type"], "fn": v["fn"],
                  "train_override": [((list(range(i, i + 6)), 3), [999] if v["out_type"] == "list" else 999) for i in range(5)]})
