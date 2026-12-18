"""Improver capability metrics, computed from the improver's own run log (never from its self-assessment).

These measure HOW an improver works, generation by generation. They are SECONDARY endpoints: the primary
measure of "a better improver" stays the yield Y(I) on gate / confirmation data (prereg §5, §8d). A rise in any
metric below is not by itself evidence for L2-L6; it helps explain a yield difference or its absence.

Capability (user's list)      Metric                       Definition (per improver, over its logged rounds)
----------------------------- ---------------------------- ----------------------------------------------------
Hypothesis generation         hit_rate                     proposals with prop_gain > 0 / proposals
                              true_hit_rate                proposals with acc_gain >= margin / proposals
Evaluation accuracy           screen_precision             screened (prop_gain > 0) that also gain on the fresh
                                                           acceptance split (acc_gain > 0) / screened
                              optimism                     mean(prop_gain of screened, rescaled) - mean(acc_gain)
                                                           (> 0 means the screen over-estimates gains)
Failure diagnosis             diagnosis_lift               hit_rate in rounds where a diagnosis rule fired
                                                           minus hit_rate in rounds where none fired
Learning from failures        repeat_failure_rate          proposals identical to an edit list already rejected
                                                           earlier in the run / proposals
Algorithm invention           invention_success            invented operators accepted / invented operators tried
Experiment selection /        ops_per_accept, gain_per_Mops ops spent per accepted edit; summed acc_gain of
efficiency                                                 accepted edits per million ops
Self-modification             selfmod_accept_rate          successor improvers accepted in self-modification
                                                           rounds / candidates tried (pre-gate)
The gate's own decision (independent of the improver) is in the generation register, not here.
"""
from __future__ import annotations
import json, sys
from collections import defaultdict


def _rows(lines):
    for l in lines:
        l = l.strip()
        if l:
            yield json.loads(l)


def metrics(lines, margin=0.05, prop_scale=1.0):
    """lines: iterable of JSONL strings from one improver's log (improve2/improve_meta2 format).
    prop_gain is on the score scale (solve fraction plus tie-break terms); prop_scale converts it for 'optimism'."""
    P = scr = scr_pos = acc_n = 0
    true_hit = 0
    acc_gain_sum = 0.0
    opt = []
    rejected = set(); repeats = 0
    inv_try = inv_acc = 0
    sm_try = sm_acc = 0
    diag_tags = set(); by_diag = defaultdict(lambda: [0, 0])
    ops_by_tag = {}
    for r in _rows(lines):
        tag = r.get("tag", "")
        if "diagnosis" in r:
            diag_tags.add(tag); continue
        if "meta_round" in r:
            for c in r["meta_round"]:
                sm_try += 1; sm_acc += bool(c.get("accepted"))
            continue
        if "operator_invention" in r:
            if r.get("result") != "not applicable":
                inv_try += 1; inv_acc += bool(r.get("accepted"))
            if "ops_total_round" in r:
                ops_by_tag[tag] = max(ops_by_tag.get(tag, 0), r["ops_total_round"])
            if r.get("accepted"):
                acc_n += 1; acc_gain_sum += max(0.0, r.get("acc_gain", 0.0))
            continue
        if "edits" not in r or "prop_gain" not in r:
            continue
        P += 1
        key = json.dumps(r["edits"], sort_keys=True)
        repeats += key in rejected
        g = r["prop_gain"]
        by_diag[tag in diag_tags][0] += 1
        if g > 0:
            scr += 1; by_diag[tag in diag_tags][1] += 1
            a = r.get("acc_gain", 0.0)
            scr_pos += a > 0
            true_hit += a >= margin
            opt.append(g * prop_scale - a)
        if r.get("accepted"):
            acc_n += 1; acc_gain_sum += max(0.0, r.get("acc_gain", 0.0))
        else:
            rejected.add(key)
        if "ops_total_round" in r:
            ops_by_tag[tag] = max(ops_by_tag.get(tag, 0), r["ops_total_round"])
    ops = sum(ops_by_tag.values())
    div = lambda a, b: (a / b) if b else None
    hr = lambda k: div(by_diag[k][1], by_diag[k][0])
    lift = (hr(True) - hr(False)) if hr(True) is not None and hr(False) is not None else None
    return {
        "proposals": P, "screened": scr, "accepted": acc_n, "ops": ops,
        "hit_rate": div(scr, P), "true_hit_rate": div(true_hit, P),
        "screen_precision": div(scr_pos, scr), "optimism": div(sum(opt), len(opt)),
        "diagnosis_lift": lift, "repeat_failure_rate": div(repeats, P),
        "invention_success": div(inv_acc, inv_try), "invented_tried": inv_try,
        "ops_per_accept": div(ops, acc_n), "gain_per_Mops": div(acc_gain_sum * 1e6, ops),
        "selfmod_accept_rate": div(sm_acc, sm_try), "selfmod_tried": sm_try,
    }


if __name__ == "__main__":
    print(json.dumps(metrics(open(sys.argv[1])), indent=1))
