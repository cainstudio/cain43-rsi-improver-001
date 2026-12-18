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


def decide(y_cand, y_parent, delta):
    """The pinned decision rule (same as campaign.make_yield_gate): mean paired difference >= delta and no
    rep with a loss."""
    diffs = [a - b for a, b in zip(y_cand, y_parent)]
    m = sum(diffs) / len(diffs)
    return {"accept": m >= delta and min(diffs) >= 0, "mean_diff": m, "diffs": diffs, "delta": delta}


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
                open(p, "w").write(canon(S))
            pr[role].append(h)
    req = {"gen": g, "parent_id": sid(parent)[:16], "candidate_id": sid(cand)[:16], "reps": len(pr["parent"]), "products": pr}
    if extra:
        req.update(extra)
    body = canon(req)
    open(os.path.join(gd, "request.json"), "w").write(body)
    rs = hashlib.sha256(body.encode()).hexdigest()
    open(os.path.join(gd, "request.sha256"), "w").write(rs + "\n")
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


def make_split_gate(req_dir, reps, stream_of, produce_fn, poll_s=30, timeout_s=None):
    """Gate for campaign.run_lineage: produces products locally, then waits for the external decision.
    produce_fn(I, stream) -> (product, ops). Returns gate(C, P, g, S_g) -> {"accept", "evidence"}."""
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
        rs = write_request(req_dir, g, P, C, {"parent": prods(P, g), "candidate": prods(C, g)})
        d = wait_decision(req_dir, g, rs, poll_s, timeout_s)
        return {"accept": bool(d["accept"]), "evidence": {"request_sha256": rs, **d.get("evidence", {})}}
    return gate


def evaluate_request(req_dir, g, solve_fn, delta, S0):
    """Origin-server side: solve_fn(strategy, rep) -> solve rate on sealed batch g (instances fixed by rep).
    Writes decision.json bound to the request hash."""
    gd = os.path.join(req_dir, f"G{g}")
    body = open(os.path.join(gd, "request.json")).read()
    rs = hashlib.sha256(body.encode()).hexdigest()
    if open(os.path.join(gd, "request.sha256")).read().strip() != rs:
        raise ValueError("request.json does not match its committed hash")
    req = json.loads(body)
    load = lambda h: json.loads(open(os.path.join(req_dir, "products", f"{h}.json")).read())
    for h in req["products"]["parent"] + req["products"]["candidate"]:
        if sid(load(h)) != h:
            raise ValueError(f"product {h} does not match its hash")
    base = [solve_fn(S0, r) for r in range(req["reps"])]
    yp = [solve_fn(load(h), r) - base[r] for r, h in enumerate(req["products"]["parent"])]
    yc = [solve_fn(load(h), r) - base[r] for r, h in enumerate(req["products"]["candidate"])]
    dec = decide(yc, yp, delta)
    out = {"request_sha256": rs, "accept": dec["accept"],
           "evidence": {"Y_candidate": yc, "Y_parent": yp, "mean_diff": dec["mean_diff"], "delta": delta, "reps": req["reps"]}}
    open(os.path.join(gd, "decision.json"), "w").write(json.dumps(out, indent=1))
    return out
