import json
import os
import random
import re
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IVTFF = os.path.expanduser("~/Source/voynich-log/dl/ivtff/ZL3b-n.txt")
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
TEXTS = [("Voynich", s, None) for s in "AB"] + [
    (t, s, k) for t, seeds in (("t581", range(910, 915)), ("t590", range(950, 955)))
    for s in "AB" for k in seeds]


def voynich(section, braces="keep"):
    """pages of (name, lines), each line a list of glyph tuples"""
    pages, lang = [], {}
    with open(IVTFF, encoding="utf-8") as f:
        for raw in f:
            head = re.match(r"<(f\d[^.>]*)>\s+<!(.*)>", raw)
            if head:
                m = re.search(r"\$L=(\w)", head[2])
                lang[head[1]] = m and m[1]
                continue
            locus = re.match(r"<(f\d[^.>]*)\.[^,>]+,.(\w)\w*[^>]*>\s+(.*)", raw)
            if not locus or locus[2] != "P" or lang[locus[1]] != section:
                continue
            text = re.sub(r"<[^>]*>", "", locus[3].strip().replace("<->", "."))
            text = re.sub(r"\[([^:\]]*)(:[^\]]*)*\]", r"\1", text)
            text = re.sub(r"\{([^}]*)\}", r"\1" if braces == "keep" else "", text)
            words = [tuple(GLYPH.findall(w)) for w in re.split(r"[.,]", text) if re.fullmatch(r"[a-z]+", w)]
            if not pages or pages[-1][0] != locus[1]:
                pages.append((locus[1], []))
            if words:
                pages[-1][1].append(words)
    return pages


def model(tag, section, seed):
    base = f"{ROOT}/results/{tag}/{section}_seed{seed}"
    with open(base + ".lines.jsonl") as f:
        lines = [[tuple(w) for w in json.loads(x)] for x in f if x.strip()]
    with open(base + ".layout.json") as f:
        layout = json.load(f)
    pages, at = [], 0
    for i, page in enumerate(layout):
        n = sum(len(p) for p in page)
        chunk = lines[at:at + n]
        assert [len(x) for x in chunk] == [k for p in page for k in p]
        pages.append((i, chunk))
        at += n
    assert at == len(lines)
    return pages


def load(key, braces="keep"):
    tag, section, seed = key
    return voynich(section, braces) if tag == "Voynich" else model(tag, section, seed)


def flat(pages):
    return [line for _, lines in pages for line in lines]


def split_oneoffs(lines):
    count = Counter(w for line in lines for w in line)
    common = {w for w, n in count.items() if n >= 5}
    out = {}
    for w, n in count.items():
        if n == 1:
            cuts = [(w[:i], w[i:]) for i in range(1, len(w)) if w[:i] in common and w[i:] in common]
            if cuts:
                out[w] = cuts
    return out


def draws(pages, seed, mode="fresh", size=4000, n=20):
    rng = random.Random(seed)
    order = list(range(len(pages)))
    for _ in range(n):
        if mode == "fresh":
            order = list(range(len(pages)))
        rng.shuffle(order)
        taken, words = [], 0
        for i in order:
            taken.extend(pages[i][1])
            words += sum(map(len, pages[i][1]))
            if words >= size:
                break
        yield taken


def pairs(lines):
    return {p for line in lines for p in zip(line, line[1:])}


def adjacent(one, found):
    """counts of split one-offs whose parts stand side by side, in order and reversed"""
    return (sum(any(c in found for c in cuts) for cuts in one.values()),
            sum(any(c[::-1] in found for c in cuts) for cuts in one.values()))


def measure(lines, subsets, seed=594, shuffles=200, how="sample"):
    """subsets: name -> split one-offs; returns observed and mean expected counts for each"""
    obs = {k: adjacent(v, pairs(lines)) for k, v in subsets.items()}
    total = {k: [0, 0] for k in subsets}
    square = {k: [0, 0] for k in subsets}
    wanted = {p for one in subsets.values() for cuts in one.values() for c in cuts for p in (c, c[::-1])}
    rng = random.Random(seed)
    for _ in range(shuffles):
        found = set()
        for src in lines:
            if how == "sample":
                line = rng.sample(src, len(src))
            else:
                line = list(src)
                rng.shuffle(line)
            found.update(p for p in zip(line, line[1:]) if p in wanted)
        for k, one in subsets.items():
            for j, v in enumerate(adjacent(one, found)):
                total[k][j] += v
                square[k][j] += v * v
    out = {}
    for k, one in subsets.items():
        e = [x / shuffles for x in total[k]]
        out[k] = dict(n=len(one), multi=sum(len(c) > 1 for c in one.values()), obs=list(obs[k]), exp=e,
                      sd=[max(0.0, square[k][j] / shuffles - e[j] ** 2) ** 0.5 for j in (0, 1)],
                      oe=[obs[k][j] / e[j] if e[j] else None for j in (0, 1)])
    return out


def plant(lines, seed=5940, how="sample"):
    """join 2% of adjacent common pairs; returns lines, joined words, spots, joins"""
    count = Counter(w for line in lines for w in line)
    spots = [(n, i) for n, line in enumerate(lines) for i in range(len(line) - 1)
             if count[line[i]] >= 5 and count[line[i + 1]] >= 5]
    if how == "sample":
        order = random.Random(seed).sample(spots, len(spots))
    else:
        order = list(spots)
        random.Random(seed).shuffle(order)
    goal, used, take = round(0.02 * len(spots)), set(), set()
    for n, i in order:
        if len(take) >= goal:
            break
        if (n, i) not in used and (n, i + 1) not in used:
            used |= {(n, i), (n, i + 1)}
            take.add((n, i))
    out, joined = [], set()
    for n, line in enumerate(lines):
        new, i = [], 0
        while i < len(line):
            if (n, i) in take:
                new.append(line[i] + line[i + 1])
                joined.add(new[-1])
                i += 2
            else:
                new.append(line[i])
                i += 1
        out.append(new)
    return out, joined, len(spots), len(take)
