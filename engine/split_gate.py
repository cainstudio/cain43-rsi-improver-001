"""Split yield gate: improvement on the run host, sealed evaluation on the origin server.

Y(I, g, r) = solve(product) - solve(S0) on gate batch g, rep r, where product = improve2 from the fixed S0
with budget B_IMP on a DEVELOPMENT stream (no sealed data needed). So the expensive, non-sealed half runs on
the cloud run host, and only the evaluation of finished product strategies touches the sealed batch.

Protocol for generation g (one lineage, one arm):
  1. run host: for parent P and candidate C, reps r: product = produce(I, stream(g, r)).
     Writes REQ_DIR/G<g>/request.json: {gen, parent_id, candidate_id, reps, products: {id: {r: sha}}}
     and products/<sha>.json. The request's sha256 is written to request.sha256 BEFORE the batch is opened.
  2. origin server (gate operator, 0aa395): evaluates each product and S0 on sealed batch g, rep r
     (instances fixed by the batch and r), computes Y and the decision with the pinned rule
     (decide(), below), writes REQ_DIR/G<g>/decision.json: {request_sha256, accept, evidence}.
  3. run host: generation g+1 starts only from decision.json whose request_sha256 matches.
The run host never sees sealed tasks; the origin server never runs the improver.
"""
from __future__ import annotations
import copy, hashlib, json, os, random, time


def put(path, text):
    """Atomic write: readers polling for `path` never see a partial file (write tmp, fsync, rename)."""
    tmp = f"{path}.tmp.{os.getpid()}"
    with open(tmp, "w") as fh:
        fh.write(text); fh.flush(); os.fsync(fh.fileno())
    os.replace(tmp, path)


def canon(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"))


def sid(x):
    return hashlib.sha256(canon(x).encode()).hexdigest()


def produce(I, stream, S0, R, D, SW, tasks, I2, MT, b_imp):
    """Deterministic: the product strategy of improver I from S0 on development stream `stream`."""
    c = R.Ctx(D, SW, tasks, stream, _Null())
    prod, _, ops = I2.improve2(c, copy.deepcopy(S0), copy.deepcopy(I), {}, random.Random(f"y|{stream}"), b_imp, "Y", R, MT)
    return prod, ops


class _Null:
    def write(self, *_):
        pass

    def flush(self):
        pass


TOL = 0.03          # prereg §6.4 and §6.5


def mean(x):
    return sum(x) / len(x)


def decide(y_cand, y_parent, delta):
    """§6.2 alone: mean paired difference >= delta (used by the development pilot's single-condition gate)."""
    diffs = [a - b for a, b in zip(y_cand, y_parent)]
    m = mean(diffs)
    return {"accept": m >= delta, "mean_diff": m, "diffs": diffs, "delta": delta}


def decide_full(f, delta_B, tol=TOL):
    """The full prereg §6 gate, from the numbers alone (the verifier recomputes it the same way).
    f: integrity_ok, y_candidate, y_parent, y_random_sm, y_extra_search (per-rep lists on batch k),
       retention {batch_id: [y_cand_reps, y_parent_reps]} (earlier batches), catC [y_cand_reps, y_parent_reps].
    'beats' in §6.3 is read as: higher mean yield on batch k (flagged for DRAFT v2)."""
    yc, yp = mean(f["y_candidate"]), mean(f["y_parent"])
    c = {"1_integrity": bool(f["integrity_ok"]),
         "2_B_k_ge_delta": yc - yp >= delta_B,
         "3_beats_random_sm": yc > mean(f["y_random_sm"]),
         "3_beats_extra_search": yc > mean(f["y_extra_search"]),
         "4_retention": all(mean(a) - mean(b) >= -tol for a, b in f["retention"].values()),
         "5_category_C": _cond5(f, tol)}
    return {"accept": all(c.values()), "conditions": c, "B_k": yc - yp}


CATC_UNTESTABLE = "UNTESTABLE (Amendment A4: batch has no category-C tasks)"


def _cond5(f, tol):
    """Gate condition 5. Amendment A4 (owner-approved 18 Dec 2026): on a batch with no category-C tasks the condition
    is recorded as UNTESTABLE, explicitly, and does not block promotion. An empty or missing catC without that
    record is an error, never a silent pass."""
    if f.get("catC_status") == CATC_UNTESTABLE:
        if f.get("catC"): raise ValueError("catC values present but condition 5 marked untestable")
        return True
    if not f.get("catC") or not f["catC"][0] or not f["catC"][1]:
        raise ValueError("gate condition 5: no category-C values and no Amendment A4 untestable record")
    return mean(f["catC"][0]) - mean(f["catC"][1]) >= -tol


def write_request(req_dir, g, parent, cand, products, extra=None):
    """products: {"parent": [S_r ...], "candidate": [S_r ...]} -> request.json + products/<sha>.json."""
    gd = os.path.join(req_dir, f"G{g}")
    os.makedirs(os.path.join(req_dir, "products"), exist_ok=True)
    os.makedirs(gd, exist_ok=True)
    pr = {}
    for role, lst in products.items():
        pr[role] = []
        for S in lst:
            h = sid(S)
            p = os.path.join(req_dir, "products", f"{h}.json")
            if not os.path.exists(p):
                put(p, canon(S))
            pr[role].append(h)
    req = {"gen": g, "parent_id": sid(parent)[:16], "candidate_id": sid(cand)[:16], "reps": len(pr["parent"]), "products": pr}
    if extra:
        req.update(extra)
    body = canon(req)
    put(os.path.join(gd, "request.json"), body)
    rs = hashlib.sha256(body.encode()).hexdigest()
    put(os.path.join(gd, "request.sha256"), rs + "\n")       # last: its presence means the request is complete
    return rs


def wait_decision(req_dir, g, request_sha, poll_s=30, timeout_s=None):
    """Blocks until G<g>/decision.json exists; refuses one whose request_sha256 does not match."""
    p = os.path.join(req_dir, f"G{g}", "decision.json")
    t0 = time.time()
    while not os.path.exists(p):
        if timeout_s is not None and time.time() - t0 > timeout_s:
            raise TimeoutError(f"no decision for G{g}")
        time.sleep(poll_s)
    d = json.load(open(p))
    if d.get("request_sha256") != request_sha:
        raise ValueError(f"G{g}: decision is for request {d.get('request_sha256')}, not {request_sha}")
    return d


def make_split_gate(req_dir, reps, stream_of, produce_fn, poll_s=30, timeout_s=None, controls_fn=None):
    """Gate for campaign.run_lineage: produces products locally, then waits for the external decision.
    produce_fn(I, stream) -> (product, ops). controls_fn(P, g) -> control products (random_sm, extra_search)
    for a confirmatory gate. Returns gate(C, P, g, S_g) -> {"accept", "evidence"}."""
    cache = {}

    def prods(I, g):
        out = []
        for r in range(reps):
            k = (canon(I), stream_of(g, r))
            if k not in cache:
                cache[k] = produce_fn(I, stream_of(g, r))[0]
            out.append(cache[k])
        return out

    def gate(C, P, g, S_g):
        roles = {"parent": prods(P, g), "candidate": prods(C, g)}
        if controls_fn:                        # {"random_sm": [...], "extra_search": [...]} products for batch g
            roles.update(controls_fn(P, g))
        rs = write_request(req_dir, g, P, C, roles)
        d = wait_decision(req_dir, g, rs, poll_s, timeout_s)
        return {"accept": bool(d["accept"]), "evidence": {"request_sha256": rs, **d.get("evidence", {})}}
    return gate


def evaluate_request(req_dir, g, solve_fn, delta_B, S0, earlier_batches=(), tol=TOL, catC_untestable=False):
    """Origin-server side (gate operator). solve_fn(strategy, batch_id, rep, category=None) -> solve rate on a
    sealed batch (instances fixed by batch and rep; category "C" = the batch's adversarial subset, None = all).
    Request roles: parent, candidate (required); random_sm, extra_search (required for a confirmatory gate).
    Writes decision.json bound to the request hash, carrying every field the verifier recomputes from."""
    gd = os.path.join(req_dir, f"G{g}")
    body = open(os.path.join(gd, "request.json")).read()
    rs = hashlib.sha256(body.encode()).hexdigest()
    if open(os.path.join(gd, "request.sha256")).read().strip() != rs:
        raise ValueError("request.json does not match its committed hash")
    req = json.loads(body)
    load = lambda h: json.loads(open(os.path.join(req_dir, "products", f"{h}.json")).read())
    integrity = True
    for lst in req["products"].values():
        for h in lst:
            if sid(load(h)) != h:
                raise ValueError(f"product {h} does not match its hash")
    integrity = integrity and req.get("determinism_ok", True)
    n = req["reps"]

    def Y(role, batch, cat=None):
        return [solve_fn(load(h), batch, r, cat) - solve_fn(S0, batch, r, cat) for r, h in enumerate(req["products"][role])]
    f = {"integrity_ok": integrity, "y_candidate": Y("candidate", g), "y_parent": Y("parent", g), "delta_B": delta_B}
    full = "random_sm" in req["products"] and "extra_search" in req["products"]
    if full:
        f["y_random_sm"], f["y_extra_search"] = Y("random_sm", g), Y("extra_search", g)
        f["retention"] = {str(b): [Y("candidate", b), Y("parent", b)] for b in earlier_batches}
        if catC_untestable:
            f["catC"], f["catC_status"] = [], CATC_UNTESTABLE
        else:
            f["catC"] = [Y("candidate", g, "C"), Y("parent", g, "C")]
        d = decide_full(f, delta_B, tol)
    else:
        d = decide(f["y_candidate"], f["y_parent"], delta_B)
    out = {"request_sha256": rs, "accept": d["accept"], "rule": "prereg §6 full" if full else "§6.2 only (development)",
           "evidence": {**f, "mean_diff": mean(f["y_candidate"]) - mean(f["y_parent"]), **{k: v for k, v in d.items() if k != "accept"}}}
    put(os.path.join(gd, "decision.json"), json.dumps(out, indent=1))
    return out
