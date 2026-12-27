"""Build historical senses from the original (untruncated) dictionary dump."""

import re
import sys
from collections import defaultdict
from pathlib import Path

import orjson
from isal import igzip

ROOT = Path(__file__).resolve().parents[1]


def quote(s):
    for e in s.get("examples", []):
        ref = e.get("ref", "")
        m = re.match(r"^(?:c[.]? |a[.]? |before )?(1[0-8][0-9]{2})(?![0-9])", ref)
        if not m or e.get("type") != "quotation" or not e.get("text"):
            continue
        if any(int(y) > 1899 for y in re.findall(r"\b(?:1[0-9]{3}|20[0-9]{2})\b", ref)):
            continue
        text = " ".join(e["text"].split())
        if len(text) > 440:
            continue
        return [int(m[1]), text, ref[:390]]


def collect(path):
    histories = defaultdict(list)
    with igzip.open(path, "rb") as f:
        for line in f:
            if b'"lang_code": "en"' not in line and b'"lang_code":"en"' not in line:
                continue
            v = orjson.loads(line)
            w = v["word"]
            if not re.fullmatch("[a-z]{2,22}", w) or v["pos"] not in (
                "noun",
                "verb",
                "adj",
                "adv",
            ):
                continue
            old = []
            now = []
            for s in v.get("senses", []):
                tags = set(s.get("tags", []))
                if (
                    not s.get("glosses")
                    or s.get("form_of")
                    or s.get("alt_of")
                    or tags
                    & {
                        "form-of",
                        "abbreviation",
                        "alternative",
                        "initialism",
                        "slur",
                        "offensive",
                        "vulgar",
                        "misspelling",
                        "derogatory",
                    }
                ):
                    continue
                desc = s["glosses"][0]
                if len(desc) > 390:
                    desc = desc[:385].rsplit(" ", 1)[0] + "…"
                if tags & {"archaic", "obsolete"}:
                    date = ", ".join(
                        a["date"] for a in s.get("attestations", []) if a.get("date")
                    )
                    old.append(
                        [
                            desc,
                            "obsolete" if "obsolete" in tags else "archaic",
                            date,
                            quote(s),
                        ]
                    )
                elif (
                    not tags
                    & {
                        "historical",
                        "dated",
                        "rare",
                        "nonstandard",
                        "uncommon",
                        "dialectal",
                        "slang",
                    }
                    and len(now) < 3
                ):
                    now.append(desc)
            if old:
                histories[w].append(
                    [
                        v["pos"],
                        v.get("etymology_number", 0),
                        now,
                        sorted(old, key=lambda s: s[3][0] if s[3] else 9999),
                    ]
                )
    return histories


if __name__ == "__main__":
    h = collect(sys.argv[1])
    out = ROOT / "build/lab"
    out.mkdir(parents=True, exist_ok=True)
    (out / "history.json").write_bytes(orjson.dumps(h))
    print(len(h))
