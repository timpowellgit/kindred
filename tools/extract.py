"""Stream English Wiktionary's multilingual Wiktextract JSONL into a compact source index."""

import re
import sys
from pathlib import Path

import orjson
from isal import igzip

langs = {
    "en",
    "enm",
    "ang",
    "la",
    "la-med",
    "la-lat",
    "la-new",
    "la-vul",
    "itc-pro",
    "grc",
    "grk-pro",
    "gmw-pro",
    "gem-pro",
    "ine-pro",
    "fro",
    "frm",
    "fr",
    "xno",
    "it",
    "it-old",
    "es",
    "pt",
    "oc",
    "roa-opt",
    "roa-pro",
    "de",
    "gmh",
    "go",
    "non",
    "gmq-pro",
    "nl",
    "dum",
    "cel-pro",
    "ga",
    "sa",
    "peo",
    "fa",
    "ar",
    "fro-nor",
}
rels = {
    "inh",
    "inherited",
    "der",
    "derived",
    "bor",
    "borrowed",
    "lbor",
    "learned_borrowing",
    "slbor",
    "obor",
    "ubor",
    "root",
    "affix",
    "af",
    "prefix",
    "pre",
    "suffix",
    "suf",
    "compound",
    "com",
    "surf",
    "etymon",
    "ety",
}


def rows(stream):
    for line in stream:
        if b'"lang_code":' not in line:
            continue
        r = orjson.loads(line)
        l = r.get("lang_code")
        if l not in langs or r.get("pos") not in (
            "noun",
            "verb",
            "adj",
            "adv",
            "root",
            "num",
            "name",
            "phrase",
            "pron",
            "prep",
        ):
            continue
        w = r["word"]
        if l == "en" and not re.fullmatch("[a-z]{3,15}", w):
            continue
        if len(w) > 32:
            continue
        gs = []
        for s in r.get("senses", []):
            if s.get("form_of") or s.get("alt_of") or not s.get("glosses"):
                continue
            if set(s.get("tags", [])) & {
                "form-of",
                "alternative",
                "abbreviation",
                "initialism",
                "misspelling",
                "plural-only",
                "letter",
                "romanization",
            }:
                continue
            gs.append([s["glosses"][0][:300], s.get("tags", [])[:6]])
            if len(gs) == 6:
                break
        if not gs:
            continue
        ts = []
        for t in r.get("etymology_templates", []):
            n = t["name"].rstrip("+")
            if n in rels:
                ts.append([n, t.get("args", {})])
        et = r.get("etymology_text", "")
        if et.startswith("Etymology tree"):
            et = re.sub(
                r"^Etymology tree.*?\n" + re.escape(r["lang"] + " " + w) + r"[^\n]*\n",
                "",
                et,
                flags=re.DOTALL,
            )
        yield [
            l,
            w,
            r["lang"],
            r.get("etymology_number", 0),
            r.get("pos"),
            gs,
            ts,
            et[:1100],
        ]


def extract(stream, path):
    tmp = path.with_suffix(".part")
    with tmp.open("wb") as f:
        for row in rows(stream):
            f.write(orjson.dumps(row) + b"\n")
    tmp.replace(path)


if __name__ == "__main__":
    with igzip.open(sys.argv[1], "rb") as stream:
        extract(stream, Path(sys.argv[2]))
