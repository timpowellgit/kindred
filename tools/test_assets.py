"""Audit the shipped lookup tables independently of the browser."""

import json
from collections import Counter
from pathlib import Path
from string import ascii_lowercase

assets = Path(__file__).resolve().parents[1] / "docs/assets"


def read(name):
    content = (assets / (name + ".js")).read_text()
    prefix = 'KindredLoad("' + name + '",'
    assert content.startswith(prefix) and content.endswith(");\n")
    return json.loads(content[len(prefix) : -3])


nodes, paths, rank = read("network")
assert sorted(paths) == sorted(rank)
for word, chains in paths.items():
    for route in chains:
        assert len(route) > 1 and nodes[route[0][0]][1] == word
        assert len({i for i, via in route}) == len(route)
        assert all(0 <= i < len(nodes) for i, via in route)
forms, atlas = read("atlas")
assert all(0 <= i < len(forms) for links in atlas.values() for i in links)
words = read("words")
past = {}
for letter in ascii_lowercase:
    block = read("history-" + letter)
    assert all(w.startswith(letter) for w in block)
    past.update(block)
assert sorted(past) == words
quotes = 0
for groups in past.values():
    for pos, num, now, old in groups:
        assert old
        for gloss, tag, date, example in old:
            assert gloss and tag in ("archaic", "obsolete")
            if example:
                year, quote, ref = example
                assert 1000 <= year <= 1899 and str(year) in ref and quote
                quotes += 1
shifts = read("shifts")
assert all(len(r) == 12 and r[2] in ("NEW", "ACCEPTED") for r in shifts)
maps = read("maps")
assert all(len(r) == 9 and r[3] in ("<", ">", "<>", "-") for r in maps)
print(
    len(set(paths) | set(atlas)),
    "searchable ancestry words,",
    len(past),
    "histories,",
    quotes,
    "quotations,",
    len(shifts),
    "shift records, maps",
    Counter(r[0] for r in maps),
)
