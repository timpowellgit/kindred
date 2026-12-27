import argparse
import json
from pathlib import Path

from changes import apply, extract_changes
from engine import DATA, ROOT, generate, walk

F = []
stack = []
for line in (DATA / "featured.txt").open():
    n = len(line) - len(line.lstrip())
    if not n:
        w, m, s = line.strip().split("|")
        l = "Proto-Indo-European"
    else:
        l, w, m = line.strip().split("|")
    node = {"l": l, "w": w, "m": m, "c": []}
    if n:
        stack[n - 1]["c"].append(node)
    else:
        F.append(node)
        node["story"] = s
        stack = []
    stack = stack[:n] + [node]

F = generate(F)
parser = argparse.ArgumentParser()
parser.add_argument(
    "--index", type=Path, help="Refresh dictionary evidence for the annotated trees"
)
args = parser.parse_args()
cache = ROOT / "generated/changes.json"
if args.index:
    cache.write_text(
        json.dumps(extract_changes(F, args.index), ensure_ascii=False, indent=2) + "\n"
    )
apply(F, json.loads(cache.read_text()))
# Keep the annotated route when spellings overlap. A spelling alone cannot
# establish that two sets of descendants belong to the same historical sense.
known = {t["w"] for t in F}
candidates = json.loads((ROOT / "generated/families.json").read_text())
F.extend(t for t in candidates if t["w"] not in known)


def embed(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace(
        "<", r"\u003c"
    )


pairs = json.loads((DATA / "pairs.json").read_text())
js = (
    (ROOT / "src/app.js")
    .read_text()
    .replace("/*FOREST*/", (ROOT / "src/forest.js").read_text())
    .replace("/*EXPLORE*/", (ROOT / "src/explore.js").read_text())
    .replace("FAMILY_DATA", embed(F))
    .replace("DATASET", embed(pairs))
)
html = (
    (ROOT / "src/template.html")
    .read_text()
    .replace("/*APP*/", js)
    .replace("/*EXPLORE_CSS*/", (ROOT / "src/explore.css").read_text())
)
assert F and pairs
assert len({t["w"] for t in F}) == len(F)
for t in F:
    paths = list(walk(t))
    assert len({p[-1]["w"] for p in paths}) == len(paths) >= 4
    assert t.get("pair") or any(n.get("note") for p in paths for n in p)
    assert all(n["m"] and n["w"] and n["l"] for p in paths for n in p)
(ROOT / "docs/index.html").write_text(html)
print("Built", len(F), "families and", len(pairs), "pairs")
