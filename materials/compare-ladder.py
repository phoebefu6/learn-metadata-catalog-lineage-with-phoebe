"""Compare python reference vs node engine BY VALUE (never a text diff). Exit 1 on any mismatch.
Usage: python3 materials/compare-ladder.py py.json node.json"""
import json, sys
a, b = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))
n, bad = 0, []
def walk(x, y, p):
    global n
    if isinstance(x, dict):
        if set(x) != set(y): bad.append(p + " keys differ"); return
        for k in x: walk(x[k], y[k], p + "/" + k)
    elif isinstance(x, list):
        if len(x) != len(y): bad.append(p + " len"); return
        for i, (u, v) in enumerate(zip(x, y)): walk(u, v, p + "[%d]" % i)
    else:
        n += 1
        if x != y: bad.append("%s py=%r node=%r" % (p, x, y))
walk(a, b, "")
print("values compared", n, "mismatches", len(bad))
for m in bad[:5]: print("  ", m)
sys.exit(1 if bad else 0)
