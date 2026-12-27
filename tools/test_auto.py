"""Validate the candidate data independently of the public app."""

import json
import sys
from pathlib import Path

from generate import walk

out = (
    Path(sys.argv[1])
    if len(sys.argv) > 1
    else Path(__file__).resolve().parents[1] / "generated"
)
trees = json.loads((out / "families.json").read_text())
assert len(trees) == 100 and len({t["w"] for t in trees}) == 100
assert all(trees[i]["score"] >= trees[i + 1]["score"] for i in range(99))
for t in trees:
    leaves = [n["w"] for n in walk(t) if not n["c"]]
    assert (
        len(t["c"]) >= 2
        and len(set(leaves)) == len(leaves) >= 4
        and set(t["pair"]) <= set(leaves)
    )
    assert all(
        n["m"]
        and n["src"].startswith("https://en.wiktionary.org/wiki/")
        and (n is t or n["ref"].startswith("https://en.wiktionary.org/wiki/"))
        for n in walk(t)
    )
print("Checked candidate trees and sources.")
