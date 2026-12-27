"""Generate trees using only the Wiktextract index. No editorial files or legacy engine."""

import itertools
import mmap
import re
import unicodedata
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
from urllib.parse import quote

import orjson
from wordfreq import zipf_frequency

ROOT = Path(__file__).resolve().parents[1]
PIE = "ine-pro"
LATIN = {"la-med", "la-new", "la-lat", "la-vul", "ML.", "LL."}
uncertain = re.compile(
    r"\b(?:probably|probably from|maybe|unknown|uncertain|unclear|unrelated|possibly|disputed|debated|controversial|perhaps|alternatively|speculative|tentative|doubtful|unsure|unlikely|folk etymology|rather than from|or from|otherwise from|partly from|perhaps related|influenced by|borrowed instead|alternatively from|not from|not related|unproven|obscure origin)\b",
    re.IGNORECASE,
)
rels = {
    "inh",
    "inherited",
    "der",
    "derived",
    "bor",
    "borrowed",
    "lbor",
    "slbor",
    "ubor",
    "obor",
}


@lru_cache(None)
def frequency(w):
    return zipf_frequency(w, "en")


def key(l, w):
    w = unicodedata.normalize("NFC", w.strip().lstrip("*"))
    if l in LATIN:
        l = "la"
    if l in ("la", "ang", "grc", "enm", "fro", "non", "it", "frm"):
        w = unicodedata.normalize(
            "NFC", re.sub("[\u0304\u0306\u0307]", "", unicodedata.normalize("NFD", w))
        )
    return (l, w)


def url(l, w, language, num):
    title = (
        "Reconstruction:" + language + "/" if l.endswith("-pro") else ""
    ) + w.lstrip("*")
    return (
        "https://en.wiktionary.org/wiki/"
        + quote(title.replace(" ", "_"))
        + "#"
        + (quote(language.replace(" ", "_")) if not num else "Etymology_" + str(num))
    )


def short(s):
    s = re.sub(r"\s+", " ", s).strip().rstrip(".")
    if re.search(
        r"^(?:senses |alternative|obsolete spelling|variant |past participle|plural of|inflection|a form of|synonym of|initialism|abbreviation|misspelling|eye dialect|pronunciation|third-person|present participle|clipping of|simple past|comparative|superlative|singular of|contraction of|an alternative|form of|see |a surname|spelling of)",
        s,
        re.IGNORECASE,
    ):
        return ""
    if any(c in s for c in "<>{}[]|") or len(s) < 2:
        return ""
    if "now generally" in s.lower():
        return ""
    if len(s) > 55:
        s = re.split(
            r"; | \(|, (?:especially|usually|particularly|such as|often|typically|as |generally|used|sometimes|which)|\. ",
            s,
        )[0]
    if len(s) > 69:
        s = (
            re.split(
                r", | that | which | used | designed | for | consisting | with | who ",
                s,
                maxsplit=1,
            )[0]
            if re.search(
                r"^.{14,65}(?:, | that | which | used | designed | for | consisting | with | who )",
                s,
            )
            else s
        )
        if len(s) > 69:
            s = s[:66].rsplit(" ", 1)[0].strip(",;") + "…"
    if len(s) < 2 or not s or s.endswith((":", " senses")):
        return ""
    if s.count("(") != s.count(")"):
        s = s.split("(")[0].strip()
    return s.strip(" ,;:") if len(s) > 1 else ""


def gloss(gs):
    for s, tags in gs:
        if set(tags) & {
            "obsolete",
            "archaic",
            "dated",
            "rare",
            "offensive",
            "vulgar",
            "slur",
            "slang",
            "historical",
            "figuratively",
            "nonstandard",
            "derogatory",
            "chiefly",
            "dialectal",
            "uncommon",
            "proscribed",
        }:
            continue
        if m := short(s):
            return m
    return ""


class Lexicon:
    def __init__(self, path):
        self.f = path.open("rb")
        self.buf = mmap.mmap(self.f.fileno(), 0, access=mmap.ACCESS_READ)
        self.index = defaultdict(list)
        self.langs = {}
        self.counts = Counter()
        while (pos := self.buf.tell()) < len(self.buf):
            line = self.buf.readline()
            if not line.endswith(b"\n"):
                break
            l, w, language, _num, part, _gs, ts, _text = orjson.loads(line)
            self.langs[l] = language
            if l == "en":
                if ts and part != "name":
                    self.index[(l, w)].append(pos)
            elif l in (
                "ine-pro",
                "la",
                "grc",
                "itc-pro",
                "grk-pro",
                "gem-pro",
                "gmw-pro",
                "ang",
                "enm",
                "fro",
                "fr",
                "frm",
                "xno",
                "non",
                "it",
                "es",
                "de",
                "nl",
                "dum",
                "gmh",
                "roa-pro",
                "cel-pro",
                "la-med",
                "la-new",
                "la-lat",
                "la-vul",
            ):
                self.index[key(l, w)].append(pos)

    @lru_cache(maxsize=140000)  # noqa: B019 -- cleared after each run
    def entries(self, k):
        rows = []
        for pos in self.index.get(k, []):
            v = orjson.loads(self.buf[pos : self.buf.find(b"\n", pos)])
            if v[4] == "name":
                continue
            rows.append(v)
        return rows

    def resolve(self, k, hint, ident):
        rows = self.entries(k)
        if not rows:
            return None

        # Multiple root pages can have identical spelling and even identical etymology numbers.
        def tag(v):
            return next(
                (a.get("id", "") for n, a in v[6] if n in ("etymon", "ety")), ""
            )

        groups = defaultdict(list)
        for v in rows:
            groups[(v[1], v[3], tag(v) if k[0] == PIE else "")].append(v)
        if len(groups) == 1:
            target = next(iter(groups.values()))[0]
            if (
                k[0] == PIE
                and tokens(hint)
                and not any(tokens(hint) & tokens(s) for v in rows for s, t in v[5])
            ):
                self.counts["conflicting gloss"] += 1
                return None
            return target
        if ident:
            match = [v[0] for (w, num, i), v in groups.items() if i == ident]
            if len(match) == 1:
                return match[0]
        if hint:
            a = tokens(hint)
            match = [
                v[0]
                for v in groups.values()
                if any(a & tokens(s) for row in v for s, t in row[5])
            ]
            if len(match) == 1:
                return match[0]
        return None


def tokens(s):
    return set(re.findall(r"[a-z]{3,}", s.lower())) - {
        "the",
        "and",
        "from",
        "for",
        "that",
        "with",
        "one",
        "something",
        "into",
        "having",
        "person",
        "especially",
        "kind",
        "being",
        "used",
        "any",
        "someone",
        "type",
        "other",
        "which",
        "out",
    }


def meaning(row):
    return gloss(row[5]) or (short(row[5][0][0]) if row[0] != "en" else "")


def source(row):
    return url(row[0], row[1], row[2], row[3])


def chain(row):
    """Keep ordered origin templates only. Never follow a cognate, translation or unlabelled link."""
    l, _w, _lang, _num, _pos, _gs, ts, text = row
    if (
        "and also borrowed" in text
        or text.startswith("PIE word")
        or "simultaneously with" in text
        or "from either" in text.lower()
        or any("<unc:" in a.get("2", "") for n, a in ts if n in ("ety", "etymon"))
        or uncertain.search(text.split("Cognate")[0])
    ):
        return []
    alt = []
    anc = []
    roots = []
    for name, a in ts:
        if a.get("1") != l:
            continue
        if name in ("ety", "etymon") and a.get("2", "").lstrip(":") in rels:
            m = re.fullmatch(r"([a-z-]+):([^<]+)(?:<id:([^>]+)>)?", a.get("3", ""))
            if m:
                alt.append((m[1], m[2], "", m[3], a["2"].lstrip(":")))
        if name not in rels | {"root"}:
            continue
        if a.get("2") == PIE and a.get("4") and a["4"] != a.get("3"):
            return []
        if a.get("unc") or a.get("uncertain"):
            return []
        if name != "root" and a.get("2") == PIE and not a.get("3"):
            return []
        lang2 = a.get("2", "")
        word = a.get("3", "")
        if (
            lang2 == "en"
            or not word
            or word in ("-", "?")
            or word.startswith(("-", "*-"))
            or re.search(r"[\s#/|<>{}\[\],]", word)
        ):
            continue
        term = (
            lang2,
            word,
            short(a.get("t") or a.get("5", "")),
            a.get("id") or a.get("id1"),
            name,
        )
        if name == "root":
            if lang2 == PIE:
                roots.append(term)
            continue
        if (
            anc
            and anc[-1][0] in ("la", "grc", "itc-pro", "gem-pro", "gmw-pro", "ine-pro")
            and lang2
            in ("de", "fr", "en", "es", "it", "nl", "pt", "enm", "ang", "fro", "frm")
        ):
            break
        if anc and anc[-1][:2] == term[:2]:
            continue
        if any(x[0] == PIE for x in anc) and lang2 != PIE:
            break
        if any(x[0] == lang2 for x in anc) and lang2 != PIE:
            break
        anc.append(term)
        if lang2 == PIE and word.endswith("-"):
            break
    if not anc:
        anc = alt[:1]
    if len(roots) == 1 and not any(x[0] == PIE for x in anc):
        anc += roots
    # Recover consecutive same-language steps that Wiktextract puts only in prose.
    expanded = []
    for term in anc:
        expanded.append(term)
        lang2, word = term[:2]
        if lang2 not in ("la", "grc"):
            continue
        start = text.find(word)
        if start < 0:
            continue
        tail = text[start + len(word) :]
        tail = re.sub(r"^ \([^“)”]*?(?:“[^”]+”)?\)", "", tail)
        for _ in range(3):
            m = re.match(r", from ([^ ,()]+) \([^“)]*“([^”]{2,58})”\)", tail)
            if not m:
                break
            # In a compound, either component can carry the selected root.
            # Do not attach it specifically to whichever component is printed first.
            if tail[m.end() :].lstrip().startswith("+"):
                break
            w2, g = m.groups()
            if (
                not all(u.isalpha() or unicodedata.combining(u) for u in w2)
                or w2 == word
                or ("GREEK" in unicodedata.name(w2[0], "")) != (lang2 == "grc")
            ):
                break
            expanded.append((lang2, w2, short(g), "", "prose"))
            tail = tail[m.end() :]
    return expanded


def node(row, form=None, hint=""):
    l, w, language, num, *_ = row
    display = form or (("*" if l.endswith("-pro") else "") + w)
    return {
        "w": display,
        "l": language,
        "m": hint or meaning(row),
        "src": source(row),
        "etym": num,
    }


def bridge(lex, prev, root, visited):
    """Only insert a reconstructed stem if its own affix template confirms this exact root."""
    if not prev or prev[0] == PIE or uncertain.search(prev[7]):
        return []
    for l, w, h, i, r in chain(prev):
        if l != PIE or w.endswith("-") or key(l, w) in visited:
            continue
        entry = lex.resolve(key(l, w), h, i)
        if not entry or not meaning(entry):
            continue
        for name, args in entry[6]:
            if name not in ("affix", "af", "suf", "suffix") or args.get("2") != root:
                continue
            ending = args.get("3", "")
            if not ending.startswith(("*-", "-")):
                continue
            gloss_ = args.get("t2") or args.get("pos2", "")
            stem = node(entry, w, h)
            stem.update(
                evidence=source(prev),
                rel=r,
                extra="Added " + ending + (" (" + gloss_ + ")" if gloss_ else "") + ".",
            )
            return [stem]
    return []


def trace(lex, row, seen=frozenset(), budget=8):
    here = key(*row[:2])
    if here in seen or not budget:
        return []
    result = []
    visited = seen | {here}
    prev = row
    for l, w, h, id_, typ in chain(row):
        k = key(l, w)
        if k in visited:
            continue
        target = lex.resolve(k, h, id_)
        if typ == "root" and not result:
            continue
        if not target:
            if l == PIE:
                lex.counts["ambiguous root"] += 1
                return []
            if not h or l not in lex.langs:
                continue
            n = {"w": w, "l": lex.langs[l], "m": h, "src": source(row), "etym": 0}
        else:
            n = node(target, w, h)
        if (
            len(n["m"]) < 2
            or n["m"].startswith(("(", ":"))
            or any(c in w for c in '<>"&')
        ):
            continue
        n.update(evidence=source(row), rel=typ)
        if l == PIE and prev and prev != row:
            # Check that an older entry does not explicitly assign a different root.
            direct = [
                a.get("3")
                for name, a in prev[6]
                if name in rels | {"root"}
                and a.get("2") == PIE
                and a.get("3", "").endswith("-")
            ]
            if direct and w not in direct:
                return []
        if (
            prev
            and prev != row
            and prev[0] in ("la", "grc", "gem-pro")
            and uncertain.search(prev[7].split("Cognate")[0])
            and l == PIE
        ):
            return []
        if k[0] == PIE:
            if not target:
                continue
            if len(target[5]) > 1:
                senses = list(dict.fromkeys(short(s) for s, t in target[5] if short(s)))
                n["m"] = (
                    "; ".join(senses[:2])
                    if len("; ".join(senses[:2])) <= 60
                    else meaning(target)
                )
            else:
                n["m"] = meaning(target) or h
            n["identity"] = [target[1], target[3], n["m"]]
        if l == PIE and w.endswith("-") and len(result) + 2 <= budget and result:
            more = bridge(lex, prev, w, visited)
            if more:
                result.extend(more)
                n["rel"] = "affix"
                n["evidence"] = more[-1]["src"]
        result.append(n)
        visited = visited | {k}
        prev = target
        if len(result) >= budget:
            break
    if result and "identity" not in result[-1] and prev:
        result += trace(lex, prev, visited - {key(*prev[:2])}, budget - len(result))
    return result


def discover(lex, minimum):
    roots = defaultdict(dict)
    for language, w in sorted(lex.index):
        if language != "en" or frequency(w) < minimum:
            continue
        lex.counts["English words"] += 1
        rows = lex.entries((language, w))
        for row in rows:
            if len({r[3] for r in rows}) > 1 and row[3] not in ("1", 1, 0):
                continue
            if not meaning(row) or row[4] not in ("noun", "verb", "adj", "num", "adv"):
                continue
            p = trace(lex, row)
            if len(p) < 2 or "identity" not in p[-1]:
                continue
            if any("…" in n["m"] and n["l"] == "Proto-Indo-European" for n in p):
                continue
            if (
                "Proto-Indo-European" in row[7]
                and "*" in row[7]
                and not any(n["w"] in row[7] and n.get("identity") for n in p)
            ):
                continue
            if not p[-1]["m"] or len(p[-1]["m"]) > 60:
                continue
            english = node(row)
            english["text"] = (
                row[7]
                .split("Cognate")[0]
                .split("Doublet of")[0]
                .strip()
                .lstrip("] \n")[:650]
            )
            english["extra"] = detail(row)
            english["pos"] = row[4]
            full = [english] + p
            for child, parent in itertools.pairwise(full):
                child["via"] = parent["rel"]
                child["ref"] = parent["evidence"]
            roots[tuple(p[-1]["identity"])][w] = full[::-1]
            break
    return roots


def detail(row):
    text = row[7].split("Cognate")[0]
    comp = re.search(
        r"([^ ,()]+) \([^()]*?“([^”]{2,27})”\) \+ ([^ ,()]+) \([^()]*?“([^”]{2,27})”\)",
        text,
    )
    if comp and len(comp[0]) < 110:
        a, b, c, d = comp.groups()
        return f"Components in the source: {a} “{b}” + {c} “{d}”."
    for pattern in [
        r"(?:literally|lit\.)\s*“([^”]{3,68})”",
        r"(?:referring to|in reference to) ([^.;]{8,92})[.;]",
        r"((?:The name|The word|The meaning|The sense|Named after|So called|So named|The spelling|By analogy|The form|The change) [^.;]{7,99})[.;]",
    ]:
        m = re.search(pattern, text, re.IGNORECASE if "literally" in pattern else 0)
        if not m:
            continue
        s = m[1].strip()
        if (
            any(x in s for x in ["[", "]", "<", ">", "(", ")"])
            or s.endswith(" c")
            or ("sense" in s.lower() and not tokens(s) & tokens(meaning(row)))
        ):
            continue
        if "literally" in pattern:
            return f"Literal sense in the source: “{s}”."
        if "referring to" in pattern:
            return "A reference to " + s + "."
        return s + "."
    return ""


def generate(path, minimum=3.0, count=100):
    from selection import select

    lex = Lexicon(path)
    try:
        groups = discover(lex, minimum)
    finally:
        lex.entries.cache_clear()
        lex.buf.close()
        lex.f.close()
    trees, n = select(groups, count)
    print(lex.counts, len(groups), "root senses", n, "eligible")
    return trees, dict(lex.counts, roots=len(groups), eligible=n)
