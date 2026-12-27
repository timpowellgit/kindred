"""Mine candidate groups into build/ for separate review. No app content is overwritten."""

import argparse
import collections
import hashlib
import json
import re
import urllib.request

import duckdb
from wordfreq import zipf_frequency as z

from engine import ROOT, score

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument(
    "--input",
    type=str,
    help="Local Atlas parquet. Omit for the pinned public download.",
)
parser.add_argument("--min-frequency", default=2.6, type=float)
parser.add_argument("--depth", default=5, type=int, choices=range(1, 9))
args = parser.parse_args()
build = ROOT / "build"
build.mkdir(exist_ok=True)
if not args.input:
    path = build / "atlas.parquet"
    if not path.exists():
        urllib.request.urlretrieve(
            "https://huggingface.co/datasets/lukeslp/etymology-atlas/resolve/4f912de8cc5c1714ea7bf4a37215cc2beffbf0c7/etymologies.parquet",
            path,
        )
    if (
        hashlib.sha256(path.read_bytes()).hexdigest()
        != "8d328773e6704daecdf96ffd647cfdfae83d659ede2ed046cbd6559120a68422"
    ):
        raise ValueError("Unexpected Atlas file. Check the download and retry.")
    args.input = str(path)
duckdb.read_parquet(args.input).create_view("atlas")
g = collections.defaultdict(set)
for a, b, c, d in duckdb.sql(
    """select distinct term1,lang1,term2,lang2 from atlas where relationship_type in ('derived','borrowed','inherited') and lang1 in ('english','latin','old french','middle english','ancient greek','french','italian','old english','spanish','old norse','proto-germanic','proto-west germanic','arabic','dutch','german')"""
).fetchall():
    if c and len(c) > 1 and not c.startswith("-") and a:
        g[a, b].add((c, d))
f = {a: z(a, "en") for a, b in g if b == "english" and re.fullmatch("[a-z]{3,}", a)}
r = collections.defaultdict(dict)
for w in sorted(f):
    if f[w] < args.min_frequency:
        continue
    q = [[(w, "english")]]
    seen = set()
    for path in q:
        v = path[-1]
        if v in seen:
            continue
        seen.add(v)
        if v[1] == "proto-indo-european":
            r[v][w] = path
        if len(path) <= args.depth:
            for b in sorted(g.get(v, [])):
                if b[1] != "english":
                    q.append(path + [b])
groups = [
    {"root": k[0], "score": score({w: path[::-1] for w, path in v.items()}), "paths": v}
    for k, v in r.items()
    if len(v) >= 4
]
groups.sort(key=lambda t: (-t["score"], t["root"]))
(build / "candidates.json").write_text(json.dumps(groups, ensure_ascii=False, indent=2))
print(len(groups), "unreviewed candidates in build/candidates.json")
