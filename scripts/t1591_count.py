"""T1591: independent recount of T614's controls.

usage: t1591_count.py OUTDIR pilot | real | ctl | t600 | plant FIRST LAST
"""
import json
import math
import random
import re
import sys
import time
from collections import Counter
from operator import add, itemgetter
from pathlib import Path

DATA = Path.home() / "Source/voynich-log/dl/ivtff/ZL3b-n.txt"
SHUFFLES = 20
SYMBOL = re.compile("cth|ckh|cph|cfh|ch|sh|.")


def words(text):
    text = re.sub(r"<!.*?>", "", text)
    text = text.replace("<->", ".").replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*)(?::[^\]]*)*\]", r"\1", text)
    text = text.replace("{", "").replace("}", "")
    text = re.sub(r"@\d+;", "?", text)
    out = (re.sub(r"[^A-Za-z?]", "", w) for w in re.split(r"[.,\s]+", text))
    return [w for w in out if w]


def load():
    """Pages in binding order: (quire, folio key, hand, lines)."""
    pages = {}
    for pos, row in enumerate(DATA.read_text(encoding="utf-8", errors="replace").splitlines()):
        head = re.match(r"<(f\w+)>\s+<!(.*)>", row)
        if head:
            name, meta = head.group(1), dict(re.findall(r"\$(\w)=(\w)", head.group(2)))
            num = re.match(r"f(\d+)([rv])(\d*)$", name)
            key = (0, int(num[1]), num[2], int(num[3] or 0)) if num else (1, pos, "", 0)
            pages[name] = {"name": name, "q": meta["Q"], "key": key, "hand": meta.get("H"), "lines": []}
            continue
        locus = re.match(r"<(f\w+)\.[^,]+,[^A-Za-z]?([A-Za-z])[^>]*>\s*(.*)", row)
        if locus and locus[2] == "P":
            line = words(locus[3])
            if line:
                pages[locus[1]]["lines"].append(line)
    return sorted(pages.values(), key=lambda p: (p["q"], p["key"]))


CODES = {}


def code(symbol):
    return CODES.setdefault(symbol, len(CODES))


def encode(line):
    """A line as (first code, last code) per word."""
    out = []
    for w in line:
        s = SYMBOL.findall(w)
        out.append((code(s[0]), code(s[-1])))
    return out


def hand_pages(pages, hand):
    return [[encode(x) for x in p["lines"]] for p in pages if p["hand"] == hand and p["lines"]]


def blocks(lines, size):
    out, block, room = [], [], size
    for line in lines:
        while line:
            piece, line = line[:room], line[room:]
            block.append(piece)
            room -= len(piece)
            if not room:
                out.append(block)
                block, room = [], size
    return out


def uniforms(seed, size):
    rng = random.Random(seed)
    return [[rng.random() for _ in range(size)] for _ in range(SHUFFLES)]


XLOG = [0.0] + [c * math.log2(c) for c in range(1, 2000)]
K = 64


def mi(joint, left, right, n):
    j, a, b = Counter(joint), Counter(left), Counter(right)
    look = XLOG.__getitem__
    return math.log2(n) + (sum(map(look, j.values())) - sum(map(look, a.values())) - sum(map(look, b.values()))) / n


def edge_excess(block, keys):
    """MI across adjacent words minus its mean over shuffles within lines."""
    first, lastk, line_of, pos = [], [], [], []
    for i, line in enumerate(block):
        start = len(first)
        for f, l in line:
            first.append(f)
            lastk.append(l * K)
            line_of.append(i)
        pos.extend(range(start, len(first) - 1))
    n = len(pos)
    at, after = itemgetter(*pos), itemgetter(*[p + 1 for p in pos])
    left, right = at(lastk), after(first)
    real = mi(map(add, left, right), left, right, n)
    total, size = 0.0, len(first)
    index = range(size)
    for u in keys:
        order = sorted(index, key=list(map(add, line_of, u)).__getitem__)
        left = at(list(map(lastk.__getitem__, order)))
        right = after(list(map(first.__getitem__, order)))
        total += mi(map(add, left, right), left, right, n)
    return real - total / len(keys)


def ranks(values):
    order = sorted(range(len(values)), key=values.__getitem__)
    out = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        for k in range(i, j + 1):
            out[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return out


def rho(values):
    y = ranks(values)
    n = len(y)
    mean = (n + 1) / 2
    sxy = sum((i + 1 - mean) * (v - mean) for i, v in enumerate(y))
    sxx = sum((i + 1 - mean) ** 2 for i in range(n))
    syy = sum((v - mean) ** 2 for v in y)
    return sxy / math.sqrt(sxx * syy)


def score(pages, size, keys):
    edges = [edge_excess(b, keys) for b in blocks([x for p in pages for x in p], size)]
    return edges, rho(edges)


def permuted(pages, rng, size, keys):
    order = list(pages)
    rng.shuffle(order)
    return score(order, size, keys)[1]


def plant(pages, donors, rng, size):
    lines = [x for p in pages for x in p]
    nb = sum(map(len, lines)) // size
    before, out = 0, []
    for p in pages:
        page = []
        for line in p:
            share = 0.5 * min(before // size, nb - 1) / (nb - 1)
            before += len(line)
            if rng.random() < share and len(line) in donors:
                line = rng.choice(donors[len(line)])
            page.append(line)
        out.append(page)
    return out


def plants(h1, h2, size):
    donors = {}
    for p in h2:
        for line in p:
            donors.setdefault(len(line), []).append(line)
    rng = random.Random(6000)
    return [plant(h1, donors, rng, size) for _ in range(200)]


def p_value(null, observed):
    return (1 + sum(r >= observed for r in null)) / (1 + len(null))


def main():
    out, stage = Path(sys.argv[1]), sys.argv[2]
    out.mkdir(parents=True, exist_ok=True)
    pages = load()
    h1, h2 = hand_pages(pages, "1"), hand_pages(pages, "2")
    keys = uniforms(0, 1000)
    if stage == "pilot":
        start = time.time()
        for _ in range(20):
            score(h1, 500, keys)
        print(f"seconds per order: {(time.time() - start) / 20:.4f}", file=sys.stderr)
        return
    if stage == "real":
        edges, r = score(h1, 500, keys)
        seeds = [score(h1, 500, uniforms(s, 1000))[1] for s in range(100)]
        rng = random.Random(614)
        null = [permuted(h1, rng, 500, keys) for _ in range(2000)]
        result = {
            "pages": {h: len(x) for h, x in (("1", h1), ("2", h2))},
            "lines": {h: sum(map(len, x)) for h, x in (("1", h1), ("2", h2))},
            "words": {h: sum(len(y) for p in x for y in p) for h, x in (("1", h1), ("2", h2))},
            "blocks": len(edges), "edges": edges, "rho": r, "p": p_value(null, r),
            "rho_by_seed": seeds, "null": null,
        }
        name = "real"
    elif stage == "ctl":
        null = json.loads((out / "real.json").read_text())["null"]
        rng = random.Random(6001)
        rhos = [permuted(h1, rng, 500, keys) for _ in range(200)]
        result = {"rhos": rhos, "p": [p_value(null, r) for r in rhos]}
        name = "ctl"
    elif stage == "t600":
        texts = plants(h1, h2, 1000)
        scored = [score(t, 1000, keys) for t in texts]
        h2_edges = score(h2, 1000, keys)[0]
        result = {
            "blocks": len(scored[0][0]),
            "rhos": [s[1] for s in scored],
            "mean_edges": [sum(c) / len(c) for c in zip(*(s[0] for s in scored))],
            "hand2_mean_edge": sum(h2_edges) / len(h2_edges),
        }
        name = "t600"
    elif stage == "plant":
        first, last = int(sys.argv[3]), int(sys.argv[4])
        texts = plants(h1, h2, 500)
        rows = []
        for i in range(first, last):
            edges, r = score(texts[i], 500, keys)
            rng = random.Random(614000 + i)
            null = [permuted(texts[i], rng, 500, keys) for _ in range(300)]
            rows.append({"i": i, "rho": r, "p": p_value(null, r)})
            print(f"plant {i} done", file=sys.stderr, flush=True)
        result = {"rows": rows}
        name = f"plant_{first:03d}"
    else:
        sys.exit(__doc__)
    (out / f"{name}.json").write_text(json.dumps(result) + "\n")


if __name__ == "__main__":
    main()
