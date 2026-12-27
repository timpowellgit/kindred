"""Rank source-backed paths, fan them out by root and pick diverse branches."""

import collections
import itertools
import statistics

from rapidfuzz.fuzz import ratio


def branch(p):
    return p[1]["l"], p[1]["w"]


def sense(n):
    return (n["l"], n["w"], n["etym"])


def frequency(w):
    from wordfreq import zipf_frequency

    return min(1, zipf_frequency(w, "en") / 4.8)


def rank(d):
    ps = list(d.values())

    def quality(p):
        w = p[-1]["w"]
        return (
            0.42 * frequency(w)
            + 0.24 * min(1, (len(p) - 1) / 5)
            + 0.12 * (p[1]["via"] != "root")
            + 0.1 * any(n.get("extra") for n in p)
            + 0.12 * all("…" not in n["m"] for n in p)
        )

    def contrast(p, q):
        A = p[-1]
        B = q[-1]
        different = branch(p) != branch(q)
        return (
            0.4 * (1 - ratio(A["w"], B["w"]) / 100)
            + 0.28 * different
            + 0.2 * (p[1]["l"] != q[1]["l"])
            + 0.12 * (1 - ratio(A["m"], B["m"]) / 100)
        )

    def similarity(p, q):
        a, b = sorted([p[-1]["w"], q[-1]["w"]], key=len)
        return b.startswith(a) or a == b[-len(a) :] or ratio(a, b) > 73

    qualities = {p[-1]["w"]: quality(p) for p in ps}

    def merit(p):
        return qualities[p[-1]["w"]]

    ps.sort(key=lambda p: (-merit(p), p[-1]["w"]))
    picks = []
    counts = collections.Counter()
    while ps and len(picks) < 8:

        def priority(p):
            return (
                merit(p)
                + 0.58 * min([contrast(p, q) for q in picks] or [0])
                - 0.13 * counts[branch(p)]
            )

        p = max(ps, key=priority)
        ps.remove(p)
        if any(similarity(p, q) for q in picks):
            continue
        if counts[branch(p)] >= 3:
            continue
        picks.append(p)
        counts[branch(p)] += 1
    if len(picks) < 4 or len(counts) < 2 or max(map(len, picks)) < 4:
        return
    pairs = list(itertools.combinations(picks, 2))
    avg = statistics.mean
    value = (
        avg(merit(p) for p in picks) * 0.40
        + avg(contrast(p, q) for p, q in pairs) * 0.30
        + 0.12 * len(picks) / 8
        + 0.1 * min(1, len({p[1]["l"] for p in picks}) / 4)
        + 0.08 * min(1, sum(bool(n.get("extra")) for p in picks for n in p) / 3)
    )
    p, q = max(
        pairs,
        key=lambda pq: (
            contrast(*pq)
            + 0.55 * sum(map(merit, pq))
            + 0.12 * sum(any(n.get("extra") for n in v) for v in pq)
        ),
    )
    tree = {**p[0], "c": []}
    for path in picks:
        a = tree
        for n in path[1:]:
            found = next((x for x in a["c"] if sense(n) == sense(x)), None)
            if not found:
                found = {**n, "c": [], "note": n.get("extra", "")}
                a["c"].append(found)
            a = found
    tree["pair"] = [p[-1]["w"], q[-1]["w"]]
    tree["score"] = round(100 * value, 4)
    tree["story"] = (
        f"“{tree['m']}” · {len(picks)} English words · {len(counts)} branches"
    )
    return tree


def select(groups, count):
    ranked = [t for paths in groups.values() if (t := rank(paths))]
    ranked.sort(key=lambda t: (-t["score"], t["w"]))
    seen = set()
    chosen = []
    for tree in ranked:
        if tree["w"] in seen:
            continue
        chosen.append(tree)
        seen.add(tree["w"])
        if len(chosen) == count:
            break
    if len(chosen) < count:
        raise ValueError(f"Only {len(chosen)} eligible trees for {count} places")
    return chosen, len(ranked)
