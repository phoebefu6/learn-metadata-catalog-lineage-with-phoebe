"""Python reference for the blast-radius bench (assets/mcl-live.js must agree by value).

Reads assets/mcl-sample.js (the Constructed Ferngrove graph), computes the TRUE blast radius
(column level over every edge, including edges no tool captured) and the REPORTED blast radius
(only the edges the chosen capture methods see, column level only where that capture carries
column detail), then prints the canon ladder and writes every scenario to a JSON file for
materials/compare-ladder.py.

Run: python3 materials/mcl_reference.py [out.json]
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SAMPLE = os.path.join(HERE, "..", "assets", "mcl-sample.js")


def load():
    s = open(SAMPLE).read()
    a = s.index("window.MCL_DATA = ") + len("window.MCL_DATA = ")
    b = s.index(";\nif (typeof module")
    return json.loads(s[a:b])


DATA = load()
NODES, EDGES = DATA["nodes"], DATA["edges"]
OUT = [[] for _ in NODES]
for ei, e in enumerate(EDGES):
    OUT[e["f"]].append(ei)

TYPES = ["rename", "drop", "type", "semantic", "freshness"]
CHANGE = {"node": "raw.pos_line_items", "col": "net_amount", "type": "rename"}

# rung: cov (0 none, 1 parsed, 2 +emitted, 3 +manual), col (column level on), own (0 found, 1 after),
#       cert (0 found, 1 after)
LADDER = [
    ("r0", "As found", dict(cov=0, col=0, own=0, cert=0)),
    ("r1", "Owners assigned", dict(cov=0, col=0, own=1, cert=0)),
    ("r2", "Parsed lineage", dict(cov=1, col=0, own=1, cert=0)),
    ("r3", "+ emitted lineage", dict(cov=2, col=0, own=1, cert=0)),
    ("r4", "+ column level", dict(cov=2, col=1, own=1, cert=0)),
    ("r5", "Certified paths", dict(cov=3, col=1, own=1, cert=1)),
]
TRAPS = [
    ("t1", "Trust parsed lineage only", dict(cov=1, col=1, own=1, cert=1)),
    ("t2", "Trust table level only", dict(cov=3, col=0, own=1, cert=1)),
]


def pct(a, b):
    """Integer percent, half rounds up; identical in JS. None when b == 0."""
    if b == 0:
        return None
    return (200 * a + b) // (2 * b)


def propagate(start_node, start_cols, edge_ok, use_col):
    hit = {start_node: set(start_cols)}
    work = [(start_node, c) for c in start_cols]
    fallback = set()
    full = set()
    while work:
        n, c = work.pop()
        for ei in OUT[n]:
            e = EDGES[ei]
            if not edge_ok(e):
                continue
            t = e["t"]
            if use_col and e["k"]:
                for fc, tc in e["p"]:
                    if fc == c and tc not in hit.setdefault(t, set()):
                        hit[t].add(tc)
                        work.append((t, tc))
            else:
                if use_col:
                    fallback.add(ei)
                if t in full:
                    continue
                full.add(t)
                cur = hit.setdefault(t, set())
                for tc in range(len(NODES[t]["c"])):
                    if tc not in cur:
                        cur.add(tc)
                        work.append((t, tc))
    nodes = sorted(k for k, v in hit.items() if v and k != start_node)
    return nodes, fallback


def compute(node_i, col_i, ctype, s):
    if ctype == "freshness" or col_i < 0:
        start = list(range(len(NODES[node_i]["c"])))
    else:
        start = [col_i]
    # a delay is a whole-table event: a late input delays every downstream job, so both walks
    # run at table level for freshness, whatever the column setting
    grain = ctype != "freshness"
    truth, _ = propagate(node_i, start, lambda e: True, grain)
    rep, fb = propagate(node_i, start, lambda e: e["m"] < s["cov"], bool(s["col"]) and grain)
    if s["cov"] == 0:
        rep, fb = [], set()
    T, R = set(truth), set(rep)
    both = T & R
    own = (lambda n: NODES[n]["oa"]) if s["own"] else (lambda n: NODES[n]["of"])
    cert = (lambda n: NODES[n]["ca"]) if s["cert"] else (lambda n: NODES[n]["cf"])
    dash = lambda ns: [n for n in ns if NODES[n]["k"] == "dashboard"]
    cons = lambda ns: sorted({u for n in ns for u in NODES[n]["u"]})
    owners = lambda ns: sorted({own(n) for n in ns if own(n) >= 0})
    unowned = [n for n in truth if own(n) < 0]
    uncert = [n for n in truth if not cert(n)]
    r = {
        "trueN": len(T), "repN": len(R), "missed": len(T - R), "falseAlarms": len(R - T),
        "trueDash": len(dash(T)), "repDashHit": len(dash(both)), "falseDash": len(dash(R - T)),
        "trueCons": len(cons(T)), "warnedCons": len(cons(both)),
        "ownersNeeded": len(owners(T)), "ownersNotified": len(owners(R)), "ownersRight": len(owners(both)),
        "unownedTrue": len(unowned), "uncertTrue": len(uncert), "fallback": len(fb),
        "pctSeen": pct(len(both), len(T)), "pctUnowned": pct(len(unowned), len(T)),
        "pctUncert": pct(len(uncert), len(T)),
        "missedIds": sorted(T - R), "falseIds": sorted(R - T),
    }
    return r


def find(nid, col=None):
    i = [n["id"] for n in NODES].index(nid)
    j = NODES[i]["c"].index(col) if col else -1
    return i, j


def all_scenarios():
    """Every node x first column and whole-table x every type x every rung/trap setting."""
    out = {}
    settings = LADDER + TRAPS
    for i, n in enumerate(NODES):
        cols = [-1, 0] + ([len(n["c"]) - 1] if len(n["c"]) > 1 else [])
        for j in cols:
            for ty in TYPES:
                for sid, _, s in settings:
                    out["%d|%d|%s|%s" % (i, j, ty, sid)] = compute(i, j, ty, s)
    return out


if __name__ == "__main__":
    ci, cj = find(CHANGE["node"], CHANGE["col"])
    print("Change: %s %s.%s" % (CHANGE["type"], CHANGE["node"], CHANGE["col"]))
    keys = ["trueN", "repN", "missed", "falseAlarms", "trueDash", "repDashHit", "trueCons", "warnedCons",
            "ownersNeeded", "ownersNotified", "ownersRight", "unownedTrue", "uncertTrue", "fallback",
            "pctSeen", "pctUnowned", "pctUncert"]
    print("rung " + " ".join(k for k in keys))
    canon = {}
    for sid, label, s in LADDER + TRAPS:
        r = compute(ci, cj, CHANGE["type"], s)
        canon[sid] = r
        print(sid, label.ljust(26), " ".join("%s=%s" % (k, r[k]) for k in keys))
        print("    missed:", [NODES[n]["id"] for n in r["missedIds"]])
    if len(sys.argv) > 1:
        json.dump({"canon": canon, "all": all_scenarios()}, open(sys.argv[1], "w"), sort_keys=True)
        print("wrote", sys.argv[1])
