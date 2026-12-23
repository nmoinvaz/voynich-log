"""First pass on line excess and three transcription marks."""
import csv
import math
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, median
from typing import NamedTuple


class Token(NamedTuple):
    text: str
    signs: tuple
    marks: tuple


class Line(NamedTuple):
    page: str
    locus: str
    para: int
    words: tuple


def tokens(body):
    body = re.sub(r"<(?!->)[^>]*>", "", body)
    pieces = [""] + re.split(r"((?:[.,]|<->)+)", body) + [""]
    for i in range(1, len(pieces), 2):
        sides = pieces[i-1] + pieces[i+1]
        raw = pieces[i]
        text = re.sub(r"\[([^:\]]+):[^\]]*\]", r"\1", raw)
        text = re.sub(r"[{}]", "", text)
        if re.fullmatch("[a-z]+", text):
            signs = tuple(re.findall("c[ktpf]h|ch|sh|[a-z]", text))
            flags = ("," in sides, "[" in raw, "<->" in sides)
            yield Token(text, signs, flags + (any(flags),))


def parse(rows):
    page = None
    para = 0
    for row in rows:
        header = re.match(r"<(f\d+[rv]\d*)>", row)
        if header:
            page = header[1] if "$L=B" in row else None
            para += 1
        mark = re.match(r"<((f\d+[rv]\d*)\.\d+),(.?)P\w*>\s*(.*)", row)
        if not mark or page != mark[2]:
            continue
        para += int(mark[3] == "@" or "<%>" in mark[4])
        words = tuple(tokens(mark[4]))
        if words:
            yield Line(page, mark[1], para, words)


def rank(lines):
    counts = Counter()
    edges = Counter()
    alphabet = set()
    for line in lines:
        counts.update(t.text for t in line.words)
        for t in line.words:
            alphabet.update(t.signs)
        edges.update((u.signs[-1], v.signs[0]) for u, v in zip(line.words, line.words[1:]))
    k = len(alphabet)
    total = sum(edges.values()) + 0.5*k*k
    left = Counter()
    right = Counter()
    for (a, b), n in edges.items():
        left[a] += n
        right[b] += n

    def link(a, b):
        return math.log((edges[a, b]+0.5)*total / ((left[a]+k/2)*(right[b]+k/2)))

    scores = {}
    for j, line in enumerate(lines):
        for i, t in enumerate(line.words[1:-1], 1):
            if counts[t.text] == 1:
                x = line.words[i-1].signs[-1]
                y = line.words[i+1].signs[0]
                scores[j, i] = -link(x, t.signs[0]) + link(x, y) - link(t.signs[-1], y)
    return scores


def bands(scores):
    keys = sorted(scores, key=scores.get)
    n = len(keys)
    return dict.fromkeys(keys[:n//2], "L") | dict.fromkeys(keys[n-n//5-(n%5 != 0):], "H")


def widths(lines, labels):
    paras = defaultdict(list)
    sizes = []
    for j, line in enumerate(lines):
        paras[line.para].append(j)
        sizes.append(sum(len(t.signs) + 1 for t in line.words) - 1)
    for group in paras.values():
        if len(group) < 4:
            continue
        inside = group[1:-1]
        for j in inside:
            diff = sizes[j] - median(sizes[m] for m in inside if m != j)
            flags = {labels.get((j, i)) for i in range(len(lines[j].words))}
            label = "H" if "H" in flags else "L" if "L" in flags else "-"
            yield j, label, diff


def permutations(rows, draws, seed):
    rng = random.Random(seed)
    groups = defaultdict(list)
    h = Counter()
    hi, lo = [], []
    for page, tag, vector in rows:
        groups[page].append(vector)
        h[page] += tag == "H"
        (hi if tag == "H" else lo).append(vector)
    sums = tuple(map(sum, zip(*hi)))
    hits = [0]*len(sums)
    for _ in range(draws):
        take = []
        for page, pool in groups.items():
            take.extend(rng.sample(pool, h[page]))
        for i, sample in enumerate(zip(*take)):
            hits[i] += sum(sample) >= sums[i]
    return [(a, b, n, (1+n)/(1+draws)) for a, b, n in
            zip(map(mean, zip(*hi)), map(mean, zip(*lo)), hits)]


def write(path, fields, rows):
    path.parent.mkdir(exist_ok=True, parents=True)
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(fields.split())
        writer.writerows(rows)


def run(data, out):
    lines = list(parse((data/"ZL3b-n.txt").read_text().splitlines()))
    scores = rank(lines)
    labels = bands(scores)
    width = list(widths(lines, labels))
    flags = [(lines[j].page, labels[j, i], lines[j].words[i].marks)
             for j, i in scores if (j, i) in labels]
    eligible = [(lines[j].page, tag, (x,)) for j, tag, x in width if tag != "-"]
    write(out/"tokens.csv", "locus index score band comma alternate gap any",
          ((lines[j].locus, i, s, labels.get((j, i), "-"), *map(int, lines[j].words[i].marks))
           for (j, i), s in scores.items()))
    write(out/"lines.csv", "locus paragraph band excess",
          ((lines[j].locus, lines[j].para, tag, x) for j, tag, x in width))
    summary = []
    for rows, names in [(eligible, ["width"]), (flags, ["comma", "alternate", "gap", "any"])]:
        counts = Counter(tag for _, tag, _ in rows)
        for name, (a, b, n, p) in zip(names, permutations(rows, 5000, 1414)):
            effect = a-b if name == "width" else a/b
            summary.append((name, counts["H"], counts["L"], a, b, effect, n, p))
    write(out/"summary.csv", "metric n_high n_low high low effect hits p", summary)


def require(condition, name):
    if not condition:
        raise SystemExit(name)


def test(mutate):
    rows = ["<f1r> $L=A", "<f1r.1,@P0> a.b.c", "<f2v> $L=B",
            "<f2v.1,@P0> <%>ch.a.a", "<f2v.2,+P0> a,[ckh:k]<->b.c",
            "<f2v.3,+P0> a.{sh}.b", "<f2v.4,+P0> b.b.a"]
    lines = list(parse(rows))
    require(len(lines) == 4 and lines[2].words[1].signs == ("sh",), "paragraph")
    t = lines[1].words[1]
    require(t.signs == ("ckh",) and t.marks == (True, True, not mutate, True), "marks")
    scores = rank(lines)
    require(set(scores) == {(1, 1), (2, 1)} and scores[1, 1] == scores[2, 1], "edges")
    require(bands(dict.fromkeys(range(6), 0)) == {0:"L", 1:"L", 2:"L", 4:"H", 5:"H"}, "ties")
    labels = {(1, 1): "L", (1, 2): "H", (2, 1): "L"}
    require(list(widths(lines, labels)) == [(1, "H", 2), (2, "L", -2)], "excess")
    fixed = [("A", "H", (1,)), ("B", "L", (0,))]
    require(permutations(fixed, 8, 1) == [(1, 0, 8, 1)], "page blocks")


if __name__ == "__main__":
    if sys.argv[1:] in (["--verify"], ["--mutate"]):
        test(sys.argv[1] == "--mutate")
    else:
        run(*map(Path, sys.argv[1:]))
