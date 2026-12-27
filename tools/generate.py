"""Build a standalone collection from raw Wiktextract, never reading the editorial data."""

import argparse
import csv
import hashlib
import json
import shutil
import urllib.request
from pathlib import Path

from automatic import ROOT, generate
from extract import extract
from isal import igzip

URL = "https://kaikki.org/dictionary/raw-wiktextract-data.jsonl.gz"


def walk(t):
    yield t
    for n in t["c"]:
        yield from walk(n)


def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def render(trees, output):
    src = ROOT / "src"
    html = (src / "automatic.html").read_text()
    js = (
        (src / "automatic.js")
        .read_text()
        .replace("/*FOREST*/", (src / "forest.js").read_text())
    )
    blob = json.dumps(trees, ensure_ascii=False, separators=(",", ":")).replace(
        "<", r"\u003c"
    )
    output.write_text(
        html.replace("/*APP*/", js.replace("FAMILY_DATA", blob)).replace(
            "N_FAMILIES", str(len(trees))
        )
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input", type=Path, help="Local gzip-compressed Wiktextract JSONL"
    )
    parser.add_argument(
        "--index", type=Path, help="Reuse an already extracted compact JSONL instead"
    )
    parser.add_argument("--out", type=Path, default=ROOT / "build" / "auto")
    parser.add_argument("--count", type=int, default=100)
    parser.add_argument("--minimum", type=float, default=3.0)
    a = parser.parse_args()
    if a.count < 1 or (a.index and a.input):
        parser.error("Use one input type and a positive count")
    out = a.out
    out.mkdir(parents=True, exist_ok=True)
    raw = a.input or out / "wiktextract.jsonl.gz"
    index = a.index or out / "lexicon.jsonl"
    if not a.index:
        if not raw.exists() and not a.input:
            print("Downloading Wiktextract (approximately 3 GB)…", flush=True)
            tmp = raw.with_suffix(".part")
            with (
                urllib.request.urlopen(URL, timeout=120) as response,
                tmp.open("wb") as f,
            ):
                shutil.copyfileobj(response, f)
            tmp.replace(raw)
        print("Extracting definitions and etymology templates…", flush=True)
        with igzip.open(raw, "rb") as f:
            extract(f, index)
    trees, report = generate(index, a.minimum, a.count)
    nodes = [n for t in trees for n in walk(t)]
    report.update(
        minimum=a.minimum,
        index_sha256=sha(index),
        families=len(trees),
        words=sum(not n["c"] for n in nodes),
        steps=len(nodes) - len(trees),
        notes=sum(bool(n.get("note")) for n in nodes),
        root_tags=sum(n.get("via") == "root" for n in nodes),
    )
    if not a.index:
        report.update(raw_sha256=sha(raw))
    (out / "families.json").write_text(json.dumps(trees, ensure_ascii=False, indent=2))
    (out / "report.json").write_text(json.dumps(report, indent=2))
    render(trees, out / "automatic.html")
    with (out / "families.csv").open("w", newline="") as f:
        wr = csv.writer(f, lineterminator="\n")
        wr.writerow(
            [
                "Rank",
                "Root",
                "Sense",
                "Score",
                "Suggested pair",
                "English words",
                "Source",
            ]
        )
        for i, t in enumerate(trees, 1):
            wr.writerow(
                [
                    i,
                    t["w"],
                    t["m"],
                    t["score"],
                    " / ".join(t["pair"]),
                    ", ".join(n["w"] for n in walk(t) if not n["c"]),
                    t["src"],
                ]
            )
    print(report)


if __name__ == "__main__":
    main()
