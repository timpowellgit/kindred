"""Deterministic, cited explanations for individual edges. No network at build time."""

import re
import unicodedata as ud
from collections import defaultdict

import orjson
from automatic import key, rels, source, uncertain

PIE = "Proto-Indo-European"
SMYTH = "https://services.perseids.org/sg/body.1_div1.1_div2.3.html"
SOUNDS = "https://palaeolexicon.com/Tools/PIEPhonology"
OE = "https://users.pfw.edu/dfleming/_HEL2022/Hough_BeginningOE1_2.pdf#page=11"
ME = "https://chaucer.fas.harvard.edu/lesson-3"
GREEK = "https://pressbooks.bccampus.ca/greeklatinroots2/chapter/%C2%A7100-notes-on-classical-greek-pronunciation/"
LATIN = "https://pressbooks.bccampus.ca/greeklatinroots/chapter/%C2%A746-the-latin-suffix-itas-e-ity-variant-etas-e-ety/"
# Whole initial segments. Never interpret a labiovelar as an ordinary velar.
GERM = {
    "bʰ": "b",
    "dʰ": "d",
    "gʰ": "g",
    "ǵʰ": "g",
    "p": "f",
    "t": "þ",
    "k": "h",
    "ḱ": "h",
    "b": "p",
    "d": "t",
    "g": "k",
    "ǵ": "k",
}
INITIAL = {
    "Proto-Germanic": {**GERM, "kʷ": "hw", "gʷ": "kw"},
    "Old English": {**GERM, "g": "c", "ǵ": "c"},
    "Latin": {"bʰ": "f", "dʰ": "f", "gʰ": "h", "ǵʰ": "h", "ḱ": "c", "ǵ": "g"},
    "Ancient Greek": {"bʰ": "φ", "dʰ": "θ", "gʰ": "χ", "ǵʰ": "χ", "ǵ": "γ", "ḱ": "κ"},
}


def note(kind, text, link, evidence):
    return {"kind": kind, "text": text, "url": link, "evidence": evidence}


def plain(w):
    return "".join(x for x in ud.normalize("NFD", w.lower()) if not ud.combining(x))


def rule(a, b):
    if b.get("via") == "root":
        return
    l, r = a["l"], b["l"]
    x, y = a["w"].lower().lstrip("*"), b["w"].lower().lstrip("*")
    if (
        l == PIE
        and r == "Proto-Hellenic"
        and "dt" in x
        and "st" in y
        and x.split("dt")[1] == y.split("st")[1]
    ):
        return note(
            "Sound pattern",
            "Before t, the dental stop d became s.",
            SMYTH,
            "Compare -dt- with -st-. Greek regularly changed a dental stop before another dental stop to s.",
        )
    if (
        l == "Proto-Hellenic"
        and r == "Ancient Greek"
        and x.startswith("w")
        and plain(x[1:])
        == plain(y).translate(str.maketrans("ιστωραεουης", "istoraeoues"))
    ):
        return note(
            "Sound pattern",
            "Initial w disappeared in Attic Greek.",
            SMYTH,
            "The letter digamma (ϝ) represented w. Some Greek dialects kept it. This rule does not explain a later h.",
        )
    if l == PIE and r in INITIAL:
        m = re.match(r"([bpdgtkḱǵ]ʷ?ʰ?)(?=[aeiouáéíóúāēīōūəḗṓrlmnwyh])", x)
        if not m:
            return
        old = m[1]
        new = INITIAL[r].get(old)
        if (
            new
            and y.startswith(new)
            and (
                new in ("hw", "kw")
                or not y.startswith(("hw", "kw", "cw", "ch", "ph", "th", "qu", "gʷ"))
            )
        ):
            germanic = r in ("Proto-Germanic", "Old English")
            return note(
                "Sound pattern",
                f"Grimm’s law links initial *{old} to {new}."
                if germanic
                else f"Initial *{old} corresponds to {r} {new}.",
                SOUNDS,
                f"Compare the first consonants of {a['w']} and {b['w']}. This matches a regular correspondence in the "
                + ("Germanic" if germanic else "Italic" if r == "Latin" else "Greek")
                + " branch. Other stages may intervene.",
            )
    if l == "Old English" and r in ("English", "Middle English"):
        for old, new in [
            ("sċ", "sh"),
            ("sc", "sh"),
            ("ċ", "ch"),
            ("hw", "wh"),
            ("þ", "th"),
            ("ð", "th"),
            ("cw", "qu"),
            ("cn", "kn"),
            ("c", "k"),
            ("ġ", "y"),
        ]:
            if (
                x.startswith(old)
                and y.startswith(new)
                and (
                    plain(x[len(old) :])[:1] == plain(y[len(new) :])[:1]
                    or (old in {"hw", "þ", "ð"} and x[-1] == y.rstrip("e")[-1])
                )
            ):
                return note(
                    "Spelling",
                    f"Old English {old}- is written {new}- here.",
                    OE,
                    "Compare the initial spellings. A change of letters need not imply a new pronunciation.",
                )
        if x.endswith("ht") and y.endswith("ght") and x[:1] == y[:1]:
            return note(
                "Sound pattern",
                "The h in -ht was pronounced. Its later spelling gh is silent here.",
                OE,
                "Old English h before t represented a consonant, as in the older form of night.",
            )
        if x.endswith(("þ", "ð")) and y.endswith("th"):
            return note(
                "Spelling",
                f"Final {x[-1]} is now written th.",
                OE,
                "Thorn and eth were Old English letters for dental fricatives.",
            )
    if l == "Middle English" and r == "English":
        if x.endswith("en") and b.get("pos") == "verb" and y in (x[:-2], x[:-1]):
            return note(
                "Inflection",
                "The Middle English verb ending -en fell out of use.",
                ME,
                "Compare these two verb forms with the loss of unstressed grammatical endings in later English.",
            )
        if x == y + "e" and len(y) > 2:
            return note(
                "Spelling",
                "The final e disappeared from the spelling.",
                ME,
                "Final unstressed e often fell silent in late Middle English. These spellings show its loss in writing.",
            )
    if l == "Ancient Greek" and r in ("Latin", "English"):
        for g, latin in [("φ", "ph"), ("θ", "th"), ("χ", "ch"), ("ῥ", "rh")]:
            if x.startswith(g) and y.startswith(latin):
                return note(
                    "Transliteration",
                    f"Greek {g} is written {latin} in the Latin alphabet.",
                    GREEK,
                    "The letters represent an older Greek aspiration. The modern pronunciation can differ.",
                )
    if (
        l == "Latin"
        and r in ("English", "Middle English")
        and plain(x).endswith("itas")
        and y.endswith("ity")
    ):
        return note(
            "Word formation",
            "Latin -itās forms an abstract noun. Here it survives as -ity.",
            LATIN,
            "Compare the endings of the nouns. The suffix often names a quality or state.",
        )


def lookup(n):
    return n["l"], key("la", n["w"])[1]


def prose(row, b):
    text = row[7]

    # Preserve the sentence giving historical context when the entry provides it.
    m = re.search(
        r"(?:Though )?originally an? (noun|verb|adjective)[^.]{0,85}?reinterpreted as an? (noun|verb|adjective) meaning “([^”]+)”(?: or “([^”]+)”)?\. The sense “([^”]+)” is a development of this\.",
        text,
        re.IGNORECASE,
    )
    if (
        m
        and not uncertain.search(m[0])
        and re.search(r"\b" + re.escape(m[5]) + r"\b", b["m"], re.IGNORECASE)
    ):
        before = text[: m.start()].strip().rsplit(". ", 1)[-1]
        context = (
            before + " "
            if len(before) < 210 and "due to" in before and not uncertain.search(before)
            else ""
        )
        article = "an" if m[2] == "adjective" else "a"
        return note(
            "Meaning",
            f"The {m[1]} became {article} {m[2]} meaning “{m[4] or m[3]}”, then “{m[5]}”.",
            source(row),
            context + m[0],
        )
    for m in re.finditer(
        r'(?:^|[.\n] )((?:Meaning shifted |The modern spelling |The unpronounced |The spelling was |The spelling reflects |The sense of [“\x27"])[^.;\n]{10,135}\.)',
        text.replace("\n", ". "),
    ):
        s = m[1]
        if uncertain.search(s) or re.search(
            r"\b(may|might|possibly|apparently|could)\b", s
        ):
            continue
        vals = re.findall(r'[“\x27"]([^”\x27"]+)[”\x27"]', s)
        if s.startswith(("Meaning", "The sense")):
            if not vals or vals[-1].lower() not in b["m"].lower():
                continue
            kind = "Meaning"
        else:
            kind = "Spelling"
        restored = re.fullmatch(
            r'The unpronounced "(.)" in the modern English spelling is a Latinisation from the Latin etymon (\w+)\.',
            s,
        )
        if restored and restored[1] in b["w"]:
            return note(
                kind,
                f"The silent {restored[1]} was added to echo Latin {restored[2]}.",
                source(row),
                s,
            )
        return note(kind, s, source(row), s)


def from_row(a, b, row, parent_code):
    text = row[7].split("Cognate")[0].split("Doublet")[0].split("Compare")[0]
    if (
        not text
        or uncertain.search(text)
        or re.search(r"\b(?:may|might|either|suggested|hypothetical)\b", text)
    ):
        return
    rel = [(n, d) for n, d in row[6] if n in rels]
    hits = [
        i
        for i, (_, d) in enumerate(rel)
        if d.get("2") == parent_code
        and any(
            key(parent_code, d.get(k, "")) == key(parent_code, a["w"])
            for k in ("3", "4")
        )
    ]
    same = a["l"] == b["l"]
    if hits or (same and a["w"] in text):
        p = prose(row, b)
        if p:
            return p
    if same and not rel and text.startswith(("From ", "Derived from ")):
        for name, d in row[6]:
            if name not in (
                "af",
                "affix",
                "suffix",
                "suf",
                "prefix",
                "pre",
                "compound",
                "com",
            ) or d.get("4"):
                continue
            parts = [d.get("2", ""), d.get("3", "")]
            if not all(
                t and len(t) < 26 and not re.search("[<>:|{}]", t) for t in parts
            ):
                continue
            if not any(key(parent_code, t) == key(parent_code, a["w"]) for t in parts):
                continue
            if not all(t in text for t in parts) or not text.startswith(
                ("From " + parts[0], "Derived from " + parts[0])
            ):
                continue
            labels = []
            for i, t in enumerate(parts, 1):
                gloss = d.get(f"t{i}") or d.get(f"pos{i}") or ""
                labels.append(t + (f" “{gloss}”" if gloss and len(gloss) < 32 else ""))
            return note(
                "Word formation", " + ".join(labels), source(row), text[:220].strip()
            )
    if not hits or b.get("via") == "root":
        return
    i = hits[0]
    name, d = rel[i]
    if i == 0 and name in {"bor", "borrowed", "lbor", "slbor", "obor", "ubor"}:
        kind = {
            "lbor": "a learned borrowing",
            "slbor": "a semi-learned borrowing",
            "obor": "an oral borrowing",
        }.get(name, "a borrowing")
        return note(
            "Borrowing",
            f"{b['l']} borrowed the word from {a['l']}."
            if kind == "a borrowing"
            else f"This was {kind} from {a['l']}.",
            source(row),
            text[:240].strip(),
        )
    if (
        i
        and i <= 3
        and not same
        and " or " not in text
        and " + " not in text.split(a["w"])[0]
    ):
        # Do not turn an unordered list of templates into an ancestry claim.
        first = rel[0][1]
        via = first.get("4") or first.get("3", "")
        if (
            not via
            or not re.fullmatch(r"[*]?[^ ,()<>]+", via)
            or via == b["w"]
            or first.get("2") in (row[0], parent_code)
            or len(via) > 30
        ):
            return
        m = re.search(
            r"\bfrom ([A-Z][\w -]{1,38}?) " + re.escape(via) + r"(?=[ ,.(])",
            text,
            re.IGNORECASE,
        )
        if not m:
            return
        tail = text[m.end() :]
        endpoint = re.search(
            r", (?:borrowed )?from "
            + re.escape(a["l"] + " " + a["w"])
            + r"(?=[ ,.(;]|$)",
            tail,
        )
        if not endpoint or re.search(r"[.;]|\bor\b", tail[: endpoint.start()]):
            return
        if not re.fullmatch("[A-Z][A-Za-z -]+", m[1]):
            return
        return note(
            "Intermediate form",
            f"Through {m[1]} {via}.",
            source(row),
            text[:240].strip(),
        )


def edges(t):
    for b in t["c"]:
        yield t, b
        yield from edges(b)


def identity(a, b):
    return tuple((x["l"], x["w"], x["m"], x.get("etym"), x.get("via")) for x in (a, b))


def extract_changes(trees, index):
    pairs = {identity(a, b): (a, b) for t in trees for a, b in edges(t)}
    wanted = {lookup(b) for a, b in pairs.values()}
    rows = defaultdict(list)
    codes = {}
    with index.open("rb") as f:
        for line in f:
            v = orjson.loads(line)
            codes[v[2]] = v[0]
            k = (v[2], key("la", v[1])[1])
            if k in wanted:
                rows[k].append(v)
    # After ranking, repair article-only fragments created by gloss shortening.
    # Preserve the sense, including its qualifiers, up to the first full clause.
    for t in trees:
        for _, b in edges(t):
            if not b.get("pos") or not re.fullmatch(r"(A|An|The) \w+", b["m"]):
                continue
            entries = [
                v for v in rows[lookup(b)] if v[3] == b["etym"] and v[4] == b["pos"]
            ]
            glosses = {
                g
                for v in entries
                for g, tags in v[5]
                if g.startswith((b["m"] + ",", b["m"] + " who "))
            }
            if len(glosses) == 1:
                g = glosses.pop().rstrip(".")
                g = re.split(r", (?:frequently|or who)| usually for ", g)[0]
                if len(g) <= 145 and not any(c in g for c in "<>{}[]"):
                    b["m"] = g
    pairs = {identity(a, b): (a, b) for t in trees for a, b in edges(t)}
    changes = []
    for ident, (a, b) in pairs.items():
        code = codes.get(a["l"])
        choices = [
            v for v in rows[lookup(b)] if v[4] != "name" and v[3] == b.get("etym", v[3])
        ]
        if not code or len({(v[1], v[3]) for v in choices}) != 1:
            continue
        found = [n for v in choices if (n := from_row(a, b, v, code))]
        if found and all(n == found[0] for n in found):
            changes.append([ident, found[0]])
    return changes


def apply(trees, changes):
    cache = {tuple(map(tuple, k)): v for k, v in changes}
    for t in trees:
        for a, b in edges(t):
            d = cache.get(identity(a, b))
            r = rule(a, b)
            items = [x for x in (r, d) if x]
            if b.get("extra") and b.get("src"):
                items.append(
                    note(
                        "Dictionary detail",
                        b["extra"],
                        b["src"],
                        "The entry describes this formation or an earlier part of its history.",
                    )
                )
            if (
                not items
                and b.get("via") in {"bor", "lbor", "slbor", "borrowed"}
                and b.get("ref")
            ):
                items.append(
                    note(
                        "Borrowing",
                        f"Borrowed from {a['l']}.",
                        b["ref"],
                        "The source lists this as a borrowing.",
                    )
                )
            if not items:
                continue
            b["changes"] = items
            if not b.get("note") or (
                b.get("extra") and items[0]["kind"] in {"Meaning", "Spelling"}
            ):
                b["note"] = items[0]["text"]
