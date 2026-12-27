import itertools
import json
import statistics
from functools import lru_cache
from pathlib import Path

from rapidfuzz.fuzz import ratio
from wordfreq import zipf_frequency

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
cats = json.loads((DATA / "categories.json").read_text())


@lru_cache(None)
def freq(w):
    return min(zipf_frequency(w, "en"), 5) / 5


def score(paths):
    ws = sorted(paths)
    pairs = list(itertools.combinations(ws, 2))
    avg = statistics.mean
    diff = avg(1 - ratio(a, b) / 100 for a, b in pairs)
    diversity = avg(
        float(cats[a] != cats[b]) if a in cats and b in cats else 0.5 for a, b in pairs
    )
    fork = avg(paths[a][1] != paths[b][1] for a, b in pairs)
    return round(
        100
        * (
            0.21 * diff
            + 0.14 * diversity
            + 0.16 * fork
            + 0.18 * avg(freq(w) for w in ws)
            + 0.19 * avg(min(5, len(p) - 1) / 5 for p in paths.values())
            + 0.12 * min(len(ws), 8) / 8
        ),
        3,
    )


atlas = json.loads((DATA / "matches.json").read_text())
lang = {
    "O": "Old English",
    "F": "Old French",
    "L": "Latin",
    "G": "Ancient Greek",
    "D": "Dutch",
    "B": "German",
    "H": "Hindi",
    "S": "Sanskrit",
    "M": "Middle English",
    "N": "Old Norse",
    "I": "Italian",
    "R": "French",
    "E": "English",
    "P": "Proto-Indo-European",
    "T": "Proto-Germanic",
    "V": "Vulgar Latin",
    "A": "Anglo-Norman",
    "X": "Spanish",
}


def insert(t, node):
    for n in t["c"]:
        if n["w"] == node["w"] and n["l"] == node["l"]:
            return n
    t["c"].append(node)
    return node


def parse(v):
    term, _, note = v.strip().partition("~")
    code, w, m = term.strip().split(" ", 2)
    return {"w": w, "l": lang[code], "m": m, "c": [], "note": note}


def parsepool():
    for line in (DATA / "branches.txt").open():
        base, story, paths = line.strip().split("|")
        root = parse("P " + base)
        root["story"] = story
        for part in paths.split(";"):
            trunk, leaves = part.split(":")
            for leaf in leaves.split(","):
                t = root
                bits = (trunk + ">" + leaf).strip().split(">")
                bits[-1] = "E " + bits[-1]
                for v in bits:
                    t = insert(t, parse(v))
        yield root


def walk(t, p=()):
    p = p + (t,)
    if not t["c"]:
        yield p
    for c in t["c"]:
        yield from walk(c, p)


def node(l, w, m, n, c):
    return {"l": l, "w": w, "m": m, "note": n, "c": [c]}


def history(f):
    t = next(t for t in f["c"] if t["w"] == "ἵστωρ")
    t["note"] = "Many dialects lost initial w. Both ístōr and hístōr occur."
    f["c"][f["c"].index(t)] = node(
        "Proto-Indo-European",
        "*wéydtōr",
        "knower",
        "The suffix *-tōr names the person doing the action.",
        node(
            "Proto-Hellenic",
            "*wístōr",
            "one who knows",
            "The root vowel varies. Before t, the dental d became s.",
            t,
        ),
    )
    f["story"] = (
        "How did seeing become history? A knower became an investigator. The Greek name for inquiry came to mean an account of what the investigator learned."
    )
    f["sources"] = ["*wéydtōr", "ἵστωρ"]


def annotate(F):
    history(F[1])
    notes = {
        "ἱστορία": "The ending -ía makes an activity noun. Knowledge comes from inquiry.",
        "historia": "Latin borrowed the Greek word for inquiry and its results.",
        "estoire": "Old French lost the initial h in speech.",
        "history": "English later favoured the learned spelling with h.",
        "story": "A shorter form kept the broader sense of a tale.",
        "videō": "The ending -ō marks the speaker as the one seeing.",
        "video": "A Latin verb became a modern name for the visual part of a broadcast.",
        "invidēre": "In- directs the gaze at someone, here with ill will.",
        "prōvidēre": "Prō- adds the idea of looking ahead.",
        "witnes": "The suffix -ness formed a noun for having knowledge.",
        "idea": "A visible form became a form in the mind.",
        "μεταφορά": "Meta- adds the notion of carrying across.",
        "εὔφορος": "Eu- means well. A burden can be borne easily.",
        "εὐφορία": "The adjective became a noun for ease of bearing.",
        "φωσφόρος": "The first element means light.",
        "sufferre": "Sub- means under. Its b assimilated to the following f.",
        "offerre": "Ob- means towards. The consonants merged into ff.",
        "ferre": "The older initial sound *bʰ became f in Latin.",
        "φέρειν": "The same *bʰ became Greek φ, originally an aspirated p.",
        "*beraną": "Germanic continued the older initial *bʰ as b.",
        "burden": "The thing carried could also be a duty.",
        "engine": "A clever invention came to mean a particular kind of machine.",
        "genius": "A spirit linked to birth gave way to inborn talent.",
        "hydrogène": "Hydro- means water. Burning hydrogen produces water.",
        "oxygène": "Chemists once thought oxygen made every acid.",
        "-gène": "French scientists used the ending to name producers.",
        "tēam": "The word could name a line of offspring or a working group.",
    }
    for f in F:
        for p in walk(f):
            for a, b in itertools.pairwise(p):
                if not b.get("note") and b["w"] in notes and f in F[:3]:
                    b["note"] = notes[b["w"]]


def generate(F):
    F.extend(parsepool())
    annotate(F)
    from details import extend

    extend(F, walk, node)
    good = []
    for f in F:
        paths = {p[-1]["w"].lower(): [(n["w"], n["l"]) for n in p] for p in walk(f)}
        assert all(p[-1]["l"] == "English" for p in walk(f))
        if len(paths) < 4 or max(map(len, paths.values())) < 4 or len(f["c"]) < 2:
            print("filtered", f["w"], len(paths))
            continue
        f["score"] = score(paths)
        f["hits"] = sorted(set(paths) & set(atlas.get(f["w"], {})))
        good.append(f)
    print("eligible", len(good))
    good.sort(key=lambda f: -f["score"])
    assert len(good) >= 100
    return good[:100]
