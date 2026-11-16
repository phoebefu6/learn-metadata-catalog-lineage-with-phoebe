"""Insert window.MINDMAP_DATA into index.html with json.dumps (never an f-string).
Run once; re-running replaces the previous data block."""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, "..", "index.html")
S = [
    ("01-why-nobody-trusts-the-numbers.html", "Why nobody\ntrusts it", "#34D399",
     ["Three kinds of metadata", "Can I use this number?", "The ownership map"]),
    ("02-owners-stewards-and-a-glossary.html", "Owners and\na glossary", "#34D399",
     ["Owners and stewards", "Terms bound to columns", "Central vs federated"]),
    ("03-lineage-the-graph-behind-the-dashboard.html", "Lineage,\nthe graph", "#FBBF24",
     ["Table vs column lineage", "Parsed, emitted, manual", "OpenLineage run events"]),
    ("04-the-blast-radius-bench.html", "Blast radius\nbench", "#FB923C",
     ["Two walks, one graph", "The lineage ladder", "Two opposite traps"]),
    ("05-openmetadata-vs-datahub.html", "OpenMetadata\nvs DataHub", "#FB923C",
     ["Two architectures", "Score the checklist", "When to buy"]),
    ("06-the-first-place-people-look.html", "The first\nplace to look", "#F87171",
     ["A catalog with users", "Embed where they work", "The 90-day plan"]),
]
data = {"title": "Metadata,\nCatalog & Lineage", "centerColor": "#3A062C", "sessions": [
    {"label": lab, "href": "courses/" + f, "color": col,
     "concepts": [{"label": c, "href": "courses/" + f} for c in cs]} for f, lab, col, cs in S]}
for f, lab, col, cs in S:
    for c in cs:
        assert len(c) <= 24, c
s = open(P).read()
blob = json.dumps(data, indent=2, ensure_ascii=False)
s = re.sub(r"window\.MINDMAP_DATA = .*?;\n</script>", lambda m: "window.MINDMAP_DATA = " + blob + ";\n</script>", s, flags=re.S)
open(P, "w").write(s)
print("mindmap nodes", 1 + len(S) + sum(len(x[3]) for x in S))
