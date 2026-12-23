import json, math, random, re, sys
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|.")
DATA = Path.home() / "Source/voynich-log/dl/ivtff/ZL3b-n.txt"
CELLS = {"A": [("o", "q"), ("q", "ch"), ("y", "o")], "B": [("d", "q"), ("q", "sh"), ("q", "ch")]}
INLINE = [("o", "q"), ("d", "q")]


def words_of(text, delete_braces):
    text = re.sub(r"<![^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = re.sub(r"\{[^}]*\}", "", text) if delete_braces else text.replace("{", "").replace("}", "")
    text = text.replace("<->", ".").replace("<~>", ".")
    text = re.sub(r"<[^>]*>|@\d+;", "", text)
    return [w for w in (re.sub("[^a-z]", "", t) for t in re.split("[.,]", text)) if w]


def load(delete_braces):
    paragraphs = {"A": [], "B": []}
    lang = section = current = None

    def close():
        nonlocal current
        if current and current[2]:
            paragraphs[current[0]].append((current[1], current[2]))
        current = None

    for raw in DATA.read_text(encoding="latin-1").splitlines():
        if raw.startswith("#"):
            continue
        page = re.match(r"<f\w+>\s+<!(.*)>", raw)
        if page:
            close()
            meta = dict(re.findall(r"\$(\w)=(\w)", page[1]))
            lang, section = meta.get("L"), meta.get("I")
            continue
        locus = re.match(r"<f[^,>]+,.P\w>\s+(.*)", raw)
        if not locus or lang not in paragraphs:
            continue
        if "<%>" in locus[1]:
            close()
        current = current or (lang, section, [])
        words = words_of(locus[1], delete_braces)
        if words:
            current[2].append(words)
        if "<$>" in locus[1]:
            close()
    close()
    return paragraphs


@lru_cache(maxsize=None)
def first(word):
    return GLYPH.match(word)[0]


@lru_cache(maxsize=None)
def far(a, b):
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        prev, row[0] = row[0], i
        for j, y in enumerate(b, 1):
            prev, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, prev + (x != y))
    return row[-1] > 2


def mi(pairs):
    n = len(pairs)
    joint = Counter(pairs)
    left = Counter(a for a, _ in pairs)
    right = Counter(b for _, b in pairs)
    return sum(c / n * math.log2(c * n / (left[a] * right[b])) for (a, b), c in sorted(joint.items()))


class Text:
    def __init__(self, paragraphs):
        self.words, self.lines, strata = [], [], defaultdict(list)
        self.lag = {1: [], 2: []}
        for section, lines in paragraphs:
            ids = []
            for i in range(1, len(lines)):
                ids.append(len(self.words))
                strata[section, min(i, 5), i == len(lines) - 1].append(len(self.words))
                self.words.append(lines[i][0])
                self.lines.append(lines[i])
            for k in (1, 2):
                self.lag[k] += zip(ids, ids[k:])
        self.strata = [strata[key] for key in sorted(strata)]

    def shuffled(self, words, rng):
        out = words[:]
        for ids in self.strata:
            values = [words[i] for i in ids]
            rng.shuffle(values)
            for i, v in zip(ids, values):
                out[i] = v
        return out

    def redrawn(self, rng):
        out = self.words[:]
        for ids in self.strata:
            values = [self.words[i] for i in ids]
            for i in ids:
                out[i] = rng.choice(values)
        return out

    def measure(self, words, k):
        pairs = [(first(words[i]), first(words[j])) for i, j in self.lag[k]
                 if first(words[i]) != first(words[j]) and far(words[i], words[j])]
        return len(pairs), mi(pairs)

    def score(self, words, draws=500, seed=0):
        rng = random.Random(seed)
        n1, m1 = self.measure(words, 1)
        n2, m2 = self.measure(words, 2)
        null1, diff = [], []
        for _ in range(draws):
            s = self.shuffled(words, rng)
            a, b = self.measure(s, 1)[1], self.measure(s, 2)[1]
            null1.append(a)
            diff.append(a - b)
        return {"pairs": n1, "pairs2": n2, "mi": m1, "mi2": m2,
                "z1": zscore(m1, null1), "zd": zscore(m1 - m2, diff)}


def mean(v):
    return sum(v) / len(v)


def sd(v):
    m = mean(v)
    return math.sqrt(sum((x - m) ** 2 for x in v) / len(v))


def zscore(obs, null):
    return (obs - mean(null)) / sd(null)


def exploratory(text, language, draws=500):
    w, lines = text.words, text.lines
    pairs = text.lag[1]
    end = lambda word: GLYPH.findall(word)[-1]
    sources = {
        "first_to_first": lambda s, i: first(s[i]),
        "last_of_line": lambda s, i: end(lines[i][-1] if len(lines[i]) > 1 else s[i]),
        "last_of_first_word": lambda s, i: end(s[i]),
        "second_word": lambda s, i: first(lines[i][1]) if len(lines[i]) > 1 else None,
    }

    def stats(s):
        out = {}
        for name, f in sources.items():
            out[name] = mi([(a, first(s[j])) for i, j in pairs if (a := f(s, i)) is not None])
        out["to_second_word"] = mi([(first(s[i]), first(lines[j][1])) for i, j in pairs if len(lines[j]) > 1])
        cells = Counter((first(s[i]), first(s[j])) for i, j in pairs)
        return out, [cells[c] for c in CELLS[language]]

    obs, counts = stats(w)
    rng = random.Random(0)
    null = [stats(text.shuffled(w, rng)) for _ in range(draws)]
    return {
        "z": {k: zscore(v, [n[0][k] for n in null]) for k, v in obs.items()},
        "cells": {a + "->" + b: {"count": counts[c], "expected": mean([n[1][c] for n in null]),
                                 "sd": sd([n[1][c] for n in null])}
                  for c, (a, b) in enumerate(CELLS[language])},
    }


def inline(paragraphs):
    pairs = [(first(a), first(b)) for _, lines in paragraphs for line in lines[1:]
             for a, b in zip(line, line[1:])]
    left = Counter(a for a, _ in pairs)
    right = Counter(b for _, b in pairs)
    joint = Counter(pairs)
    return {a + "->" + b: joint[a, b] * len(pairs) / (left[a] * right[b]) for a, b in INLINE}


def run(delete_braces, full):
    out = {}
    for language, paragraphs in load(delete_braces).items():
        text = Text(paragraphs)
        res = {"voynich": text.score(text.words), "lines": len(text.words)}
        res["control"] = {str(s): text.score(text.redrawn(random.Random(s))) for s in range(1, 6)}
        res["inline"] = inline(paragraphs)
        res["exploratory"] = exploratory(text, language)
        if full:
            spread = [text.score(text.redrawn(random.Random(s))) for s in range(1000, 1100)]
            res["control_sd"] = {k: sd([r[k] for r in spread]) for k in ("pairs", "mi", "z1", "zd")}
        out[language] = res
    return out


if __name__ == "__main__":
    result = {"kept": run(False, True), "deleted": run(True, "--full-deleted" in sys.argv)}
    Path(sys.argv[1]).write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
