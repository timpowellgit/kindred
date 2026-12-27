"""Prepare searchable, static research tables. No third-party requests by readers."""

import csv
import hashlib
import io
import re
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path
from urllib.parse import urlencode, urljoin

import orjson
from network import ROOT, save

raw = ROOT / "build/lab"
raw.mkdir(exist_ok=True, parents=True)


def download():
    # Use the public table's Download CSV action, scoped by its search session.
    with tempfile.TemporaryDirectory() as tmp:
        jar = str(Path(tmp) / "session")

        def get(url):
            return subprocess.check_output(
                [
                    "curl",
                    "--fail",
                    "--silent",
                    "--show-error",
                    "--location",
                    "--max-time",
                    "300",
                    "-b",
                    jar,
                    "-c",
                    jar,
                    url,
                ]
            )

        d = get(
            "https://raw.githubusercontent.com/lexibank/datsemshift/783be8651466abebeff53b8a7308d807f0e0e9d9/raw/lexemes.tsv"
        )
        assert (
            hashlib.sha256(d).hexdigest()
            == "1693fcb036a9118f449a6dd8cd1161162042ce6ff57ca7d402b3009937166340"
        )
        (raw / "lexemes.tsv").write_bytes(d)
        for tag in ["english", "old-english"]:
            base = "https://mappingmetaphor.arts.gla.ac.uk"
            path = base + "/map-" + tag + "/search/"
            cats = re.findall(r'name="cs\[\]"[^>]*?value="([^"]+)"', get(path).decode())
            args = dict(
                adv="y",
                ctype="all",
                strength="both",
                direction="both",
                **{"cs[]": cats},
            )
            if tag == "old-english":
                args.update(term="*", lexeme="")
            results = get(path + "?" + urlencode(args, doseq=True)).decode()
            size = int(re.search(r"There are <b>([0-9]+)</b>", results)[1])
            link = re.search('href="(../drilldown/[^"]*changeTable)"', results)[1]
            page = get(urljoin(path, link)).decode()
            url = base + re.search('id="hiddenJurl">([^<]+)', page)[1]
            data = get(url + "&downloadType=csv")
            assert len(list(csv.reader(io.StringIO(data.decode())))) == size + 1
            (raw / (tag + ".csv")).write_bytes(data)


def pack():
    h = orjson.loads((raw / "history.json").read_bytes())
    for letter in sorted({w[0] for w in h}):
        save("history-" + letter, {k: v for k, v in h.items() if k.startswith(letter)})
    save("words", sorted(h))
    with (raw / "lexemes.tsv").open(newline="") as f:
        rows = [
            [r[i] for i in (1, 2, 4, 5, 10, 16, 14, 6, 12, 17, 15, 8)]
            for r in list(csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE))[1:]
            if r[4] != "SUSPENDED"
        ]
    save("shifts", rows)
    maps = []
    for tag in ("english", "old-english"):
        with (raw / (tag + ".csv")).open(newline="") as f:
            for r in list(csv.reader(f))[1:]:
                if tag == "old-english":
                    r.insert(6, "Old English")
                assert len(r) == 8
                maps.append([tag, *r])
    save("maps", maps)
    print(
        len(h),
        "words",
        sum(bool(s[3]) for word in h.values() for group in word for s in group[3]),
        "quotations",
        len(rows),
        "shifts",
        len(maps),
        "category links",
        Counter(r[3] for r in maps),
    )


if __name__ == "__main__":
    if "--download" in sys.argv:
        download()
    pack()
