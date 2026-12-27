"""Index source-scoped chains. Never combine the ancestors of two homographs."""

import re
import sys
from collections import defaultdict
from pathlib import Path

import orjson
from automatic import PIE, Lexicon, chain, frequency, key, meaning, uncertain

ROOT = Path(__file__).resolve().parents[1]


def save(name, obj):
    out = ROOT / "docs/assets"
    out.mkdir(exist_ok=True)
    (out / (name + ".js")).write_bytes(
        b"KindredLoad(" + orjson.dumps(name) + b"," + orjson.dumps(obj) + b");\n"
    )


def graph(index):
    lex = Lexicon(index)
    nodes = []
    ids = {}
    paths = defaultdict(list)

    def identify(row):
        l, w, language, num = row[:4]
        desc = meaning(row)
        ident = (l, w, num, desc if l == PIE else "")
        if ident not in ids:
            ids[ident] = len(nodes)
            nodes.append([language, ("*" if l.endswith("-pro") else "") + w, desc, num])
        return ids[ident]

    def expand(row, visited):
        if len(visited) > 9:
            return []
        parts = []
        last = None
        for lang, w, hint, sense, via in chain(row):
            k = key(lang, w)
            if k in visited:
                break
            target = lex.resolve(k, hint, sense)
            if not target:
                continue
            if lang == PIE and not meaning(target):
                continue
            visited.add(k)
            last = target
            parts.append([identify(target), via])
            if len(visited) > 9:
                break
        if parts and last and last[0] != PIE:
            parts += expand(last, visited)
        return parts

    for l, w in sorted(lex.index):
        if l != "en":
            continue
        for row in lex.entries((l, w)):
            if not meaning(row):
                continue
            path = expand(row, {(l, w)})
            if (
                not path
                and not uncertain.search(row[7])
                and "cognate" not in row[7].lower().split(".")[0]
            ):
                for n, args in row[6]:
                    if (
                        n not in ("suffix", "suf", "af", "affix", "pre", "prefix")
                        or args.get("1") != "en"
                        or args.get("4")
                    ):
                        continue
                    base = (
                        args.get("2", "")
                        if args.get("3", "").startswith("-")
                        else args.get("3", "")
                        if args.get("2", "").endswith("-")
                        else ""
                    )
                    if (
                        len(base) < 3
                        or w == base
                        or not re.fullmatch("[a-z]+", base)
                        or base not in row[7]
                        or not (w.startswith(base) or w.endswith(base))
                    ):
                        continue
                    parent = lex.resolve(("en", base), "", "")
                    if not parent or not meaning(parent):
                        continue
                    path = [[identify(parent), "affix"]] + expand(
                        parent, {("en", w), ("en", base)}
                    )
                    break
            if not path:
                continue
            route = [[identify(row), ""]] + path
            if route not in paths[w]:
                paths[w].append(route)
    print(len(paths), len(nodes), flush=True)
    save("network", [nodes, paths, sorted(paths, key=lambda w: (-frequency(w), w))])


def atlas(path):
    import duckdb

    rows = (
        duckdb.read_parquet(str(path))
        .filter(
            """regexp_full_match(term1,'[a-z]{2,22}') AND lang1='english' AND relationship_type in ('derived','inherited','borrowed') AND lang2 <> 'english' AND length(term2)>1"""
        )
        .project("term1,lang2,term2")
        .distinct()
        .order("term1,lang2,term2")
        .fetchall()
    )
    words = defaultdict(list)
    keys = {}
    for word, lang, w in rows:
        if w.startswith(("-", "*-")) or not lang:
            continue
        k = (lang.title(), w)
        words[word].append(keys.setdefault(k, len(keys)))
    save("atlas", [list(keys), words])
    print(len(words), "Atlas words")


if __name__ == "__main__":
    graph(Path(sys.argv[1]))
    if len(sys.argv) > 2:
        atlas(Path(sys.argv[2]))
