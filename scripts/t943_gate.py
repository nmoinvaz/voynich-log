"""Freeze separate run margins and verify the conditional exchange test."""
from bisect import bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate, combinations, product
from pathlib import Path
from random import Random
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t867_squeeze as q
from t862_gate import cutoff, distribution, require, table

OUT = HERE.parent / "results/t943"
PILOT = {
    "ZL": (1462, 794, 88, 315, "dce0a624af750f0cabb46d970a630de6995e19900310e8af77934be539245b27"),
    "IT": (1481, 823, 93, 324, "f98be7f349ee8312b5f04096555e43ff99adeaec646739b5c87e073d1b3fa3d1"),
}


def save(name, header, rows, verify=False):
    path = OUT / (name + ".csv")
    data = table(header, rows)
    if verify or "--verify" in sys.argv:
        require(data == path.read_bytes(), "replay " + name)
    else:
        path.write_bytes(data)


def select(words, mutate=False):
    e, i = [], []
    for pos, (word, segment) in enumerate(words[1:-1], 1):
        if not re.fullmatch("[a-z]+", "".join(word)):
            continue
        for glyph, other, group in (("e", "i", e), ("i", "e", i)):
            if other in word:
                continue
            frame, runs = q.c.collapse(word, glyph)
            if len(runs) == 1:
                group.append((pos, segment, frame, runs[0] >= 2))
    pairs = [(u, v) for u in e for v in i if u[1] == v[1] and abs(u[0]-v[0]) >= 2]
    choose = min if mutate else max
    return choose(pairs, key=lambda uv: (abs(uv[0][0]-uv[1][0]), -uv[0][0], -uv[1][0]), default=None)


def lines(name):
    page = None
    with (Path(sys.argv[4]) / "ivtff" / q.t.FILES[name]).open() as f:
        for number, raw in enumerate(f, 1):
            if m := q.t.HEADER.match(raw):
                lang = dict(re.findall(r"\$(\w)=(\w)", m[2])).get("L")
                page = m[1] if lang == "B" else None
            elif (m := q.t.LOCUS.match(raw)) and page == m[1]:
                yield page, number, q.t.parse(m[2])


def margins(name):
    groups = defaultdict(lambda: [0, 0, 0])
    for page, _, words in lines(name):
        pair = select(words)
        if pair:
            e, i = pair
            row = groups[page, i[2]]
            row[int(not e[3])] += 1
            row[2] += i[3]
    return sorted((key, *v) for key, v in groups.items())


def variable(a, b, k):
    return min(a, k) > max(0, k-b)


def fixture(mutate):
    def positions(text, fault=False):
        pair = select(q.t.parse(text), fault)
        return tuple(word[0] for word in pair) if pair else ()
    require(positions("a.e.o.i.o.ii.a", mutate) == (1, 5), "farthest pair")
    require(positions("a.i.o.ee.a") == (3, 1), "reverse order")
    require(positions("a.e.o.i.o.e.a") == (1, 3), "earliest E")
    require(positions("a.i.o.e.o.i.a") == (3, 1), "earliest I")
    for text in ("e.o.ii.a", "a.e.o.i", "a.e.i.a", "a.eoe.o.i.a",
                 "a.e.o.iai.a", "a.ee.o.ei.a", "a.e?.o.ii.a"):
        require(not positions(text), "invalid pair")
    for gap in ("<->", "<~>"):
        require(not positions("a.ee.o"+gap+"ii.a"), "drawing gap")
    e, i = select(q.t.parse("a.[ee:o],?.{ch}ii'n.a"))
    require((e[0], i[0], e[3], i[3], i[2]) == (1, 3, True, True, ("ch", q.c.MARK, "n")),
            "slot or frame")
    rows = [("a", 2, 2, 2), ("b", 1, 3, 2), ("c", 2, 0, 1)]
    brute = Counter()
    for flags in product(*(combinations(range(a+b), k) for _, a, b, k in rows)):
        x = sum(j < row[1] for row, choices in zip(rows, flags) for j in choices)
        brute[x] += 1
    require(distribution(rows) == [brute[i] for i in range(max(brute)+1)], "exhaustive exchange")
    require(cutoff([19, 1]) == 1 and not variable(2, 0, 1), "tail and fixed group")


def gate(verify=False):
    fixture("--mutate=pair" in sys.argv)
    try:
        fixture(True)
    except ValueError as exc:
        require(str(exc) == "farthest pair", "wrong mutation failure")
    else:
        raise ValueError("wrong pair survived")
    rng = Random(943)
    checks, frozen, trials, samples = [], [], [], {}
    for name, pilot in PILOT.items():
        rows = margins(name)
        w = distribution(rows)
        cut = cutoff(w)
        info = (sum(a+b for _, a, b, k in rows), len(rows),
                sum(variable(a, b, k) for _, a, b, k in rows), cut)
        require((*info, sha256(repr(rows).encode()).hexdigest()) == pilot, "pilot " + name)
        samples[name] = rows
        frozen.extend((name, j, key[0], a, b, k, int(variable(a, b, k)))
                      for j, (key, a, b, k) in enumerate(rows, 1))
        for odds in (1, 2):
            weights = [v*odds**i for i, v in enumerate(w)]
            den, num = sum(weights), sum(weights[cut:])
            cdf = list(accumulate(weights))
            hits = 0
            for j in range(1, 201):
                x = bisect_right(cdf, rng.randrange(den))
                hits += x >= cut
                trials.append((name, odds, j, x, int(x >= cut)))
            ok = (20*num <= den and hits <= 16 if odds == 1 else 5*num >= 4*den and hits >= 160)
            checks.append((name, odds, *info, f"{num/den:.12f}", hits, int(ok)))
    save("margins", "reading group page long_E short_E long_I variable", frozen, verify)
    save("trials", "reading odds trial synthetic_X call", trials, verify)
    save("gate", "reading odds lines groups variable cut probability calls passed", checks, verify)
    for row in checks:
        print(*row)
    require(all(r[-1] for r in checks), "control-failed")
    return samples


if __name__ == "__main__":
    gate()
