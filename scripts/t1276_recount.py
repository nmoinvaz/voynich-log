"""Independent recount of T806: length ties between touching words.

usage: python3.14 -I -B t1276_recount.py IVTFF_DIR OUT_DIR [DRAWS]
"""
import json
import random
import re
import statistics
import sys
from itertools import compress
from operator import add, gt, mul, sub
from pathlib import Path

FILES = {"ZL": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
UNIT = re.compile(r"@\d+;|c[tkpf]h|ch|sh|.")
PAGE = re.compile(r"^<(f[0-9a-zA-Z]+)>\s*(<!.*>)?")
LOCUS = re.compile(r"^<(f[0-9a-zA-Z]+)\.[^,]+,.(.)[^>]*>\s*(.*)$")


def read_pages(path):
    """Return {page: (language, [paragraph line text])} in file order."""
    pages = {}
    for row in path.read_text(encoding="utf-8").splitlines():
        if m := LOCUS.match(row):
            if m[2] == "P":
                pages[m[1]][1].append(m[3])
        elif m := PAGE.match(row):
            lang = re.search(r"\$L=(\w)", m[2] or "")
            pages[m[1]] = (lang[1] if lang else None, [])
    return pages


def clean(text):
    text = re.sub(r"<!.*?>|<%>|<\$>|<@H=\w+>", "", text)
    text = re.sub(r"<->|<~>", " | ", text)
    text = re.sub(r"\[([^\]:]*):[^\]]*\]", r"\1", text)
    return re.sub(r"[{}']", "", text)


def words(text):
    """Return [(units, eligible)] for every written word of one line."""
    tokens = [t for t in re.split(r"[.,\s]+", clean(text)) if t]
    out = []
    for i, tok in enumerate(tokens):
        if tok == "|":
            continue
        beside_gap = (i > 0 and tokens[i - 1] == "|") or (i + 1 < len(tokens) and tokens[i + 1] == "|")
        out.append((UNIT.findall(tok), not beside_gap and "?" not in tok))
    n = len(out)
    return [(units, ok and 3 <= pos <= n - 1) for pos, (units, ok) in enumerate(out, 1)]


class Text:
    """Eligible words of one language in one file, as parallel lists over slots."""

    def __init__(self, pages, lang):
        self.length, self.page, self.pos, first = [], [], [], []
        self.pairs = {k: ([], []) for k in (1, 2, 3)}
        self.placebo = {k: ([], []) for k in (1, 2, 3)}
        npage = 0
        for language, lines in pages.values():
            if language != lang:
                continue
            slots = []
            for text in lines:
                here = {}
                for pos, (units, ok) in enumerate(words(text), 1):
                    if ok:
                        here[pos] = len(self.length)
                        self.length.append(len(units))
                        self.page.append(npage)
                        self.pos.append(pos)
                        first.append(units[0])
                slots.append(here)
            for j, here in enumerate(slots):
                for below, table in ((here, self.pairs), (slots[j + 2] if j + 2 < len(slots) else {}, self.placebo)):
                    for k in (1, 2, 3):
                        for pos, i in here.items():
                            if pos + k in below:
                                table[k][0].append(i)
                                table[k][1].append(below[pos + k])
            if any(slots):
                npage += 1
        self.n = len(self.length)
        by_page = [[] for _ in range(npage)]
        for length, page in zip(self.length, self.page):
            by_page[page].append(length)
        means = [sum(v) / len(v) for v in by_page]
        medians = [statistics.median(v) for v in by_page]
        self.mean = [means[p] for p in self.page]
        self.median = [medians[p] for p in self.page]
        self.at_pos = {}
        for i, pos in enumerate(self.pos):
            self.at_pos.setdefault(pos, []).append(i)
        cells = {}
        for i, key in enumerate(zip(self.page, first)):
            cells.setdefault(key, []).append(i)
        self.order = [i for cell in cells.values() for i in cell]
        self.cell = [float(c) for c, cell in enumerate(cells.values()) for _ in cell]

    def exchange(self, rng):
        rnd = rng.random
        keys = [c + rnd() for c in self.cell]
        out = self.length[:]
        for slot, t in zip(self.order, sorted(range(self.n), key=keys.__getitem__)):
            out[slot] = self.length[self.order[t]]
        return out

    def residuals(self, length):
        r0 = list(map(sub, length, self.mean))
        at = {pos: sum(map(r0.__getitem__, idx)) / len(idx) for pos, idx in self.at_pos.items()}
        return list(map(sub, r0, map(at.__getitem__, self.pos)))

    def stats(self, length, table):
        """Return (E1, E2, E3, D, L) as raw ratios, before the null mean is taken off."""
        r = self.residuals(length)
        v = sum(map(mul, r, r)) / self.n
        e = []
        for k in (1, 2, 3):
            i, j = table[k]
            prod = list(map(mul, map(r.__getitem__, i), map(r.__getitem__, j)))
            e.append(sum(prod) / len(prod) / v)
            if k == 1:
                long = list(map(gt, length, self.median))
                both = list(map(mul, map(long.__getitem__, i), map(long.__getitem__, j)))
                big = sum(compress(prod, both)) / sum(both) / v
        return (e[0], e[1], e[2], e[0] - (e[1] + e[2]) / 2, big)


NAMES = ("E1", "E2", "E3", "D", "L")


def score(text, table, draws, seed):
    rng = random.Random(seed)
    observed = text.stats(text.length, table)
    null = [text.stats(text.exchange(rng), table) for _ in range(draws)]
    out = {"eligible": text.n, "pairs": [len(table[k][0]) for k in (1, 2, 3)], "draws": draws}
    for c, name in enumerate(NAMES):
        column = [row[c] for row in null]
        mean = statistics.fmean(column)
        out[name] = {
            "value": observed[c] - mean,
            "raw": observed[c],
            "null_mean": mean,
            "null_sd": statistics.stdev(column),
            "p": (1 + sum(x >= observed[c] for x in column)) / (draws + 1),
        }
    return out


def doubtful(pages, lang):
    commas = periods = 0
    for language, lines in pages.values():
        if language == lang:
            for text in lines:
                body = clean(text)
                commas += body.count(",")
                periods += body.count(".")
    return {"commas": commas, "periods": periods, "share": commas / (commas + periods)}


def main(data, out, draws=999):
    out.mkdir(parents=True, exist_ok=True)
    result = {}
    for n, (name, file) in enumerate(FILES.items()):
        pages = read_pages(data / file)
        for lang in "BA":
            text = Text(pages, lang)
            result[f"{lang} {name}"] = score(text, text.pairs, draws, 127600 + n * 10 + (lang == "A"))
            if lang == "B":
                result[f"placebo {name}"] = score(text, text.placebo, draws, 127602 + n * 10)
        result[f"doubtful {name}"] = doubtful(pages, "B")
    (out / "score.json").write_text(json.dumps(result, indent=1) + "\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), *map(int, sys.argv[3:]))
