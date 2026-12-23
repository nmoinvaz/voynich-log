"""Independent recount of T806: length ties between touching words.

usage: python3.14 -I -B t1276_recount.py IVTFF_DIR OUT_DIR score|gate

score writes score.json (T806's conventions) and steps.json (my first pass, then each
convention alone). gate writes gate.json.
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
    """Return [(units, segment)] for every written word; a drawing gap starts a new segment."""
    out, segment = [], 0
    for tok in re.split(r"[.,\s]+", clean(text)):
        if tok == "|":
            segment += 1
        elif tok:
            out.append((UNIT.findall(tok), segment))
    return out


def rows(pages, lang):
    """Pages of one language as lists of (words, line opens a paragraph)."""
    return [[(words(t), "<%>" in t) for t in lines] for language, lines in pages.values()
            if language == lang and lines]


class Text:
    """Eligible words of one language in one file, as parallel lists over slots."""

    def __init__(self, book, para=True, nogap=True):
        self.length, self.page, self.pos, self.first = [], [], [], []
        self.where, self.index, self.line, keys = [], [], [], []
        self.pairs = {k: ([], []) for k in (1, 2, 3)}
        self.placebo = {k: ([], []) for k in (1, 2, 3)}
        npage = line = running = 0
        for p, lines in enumerate(book):
            slots = []
            for n, (row, opens) in enumerate(lines):
                here = {}
                for i, (units, segment) in enumerate(row):
                    running += 1
                    pos = i + 1
                    if not 3 <= pos <= len(row) - 1 or "?" in "".join(units):
                        continue
                    if row[i - 1][1] != segment or row[i + 1][1] != segment:
                        continue
                    here[pos] = len(self.length), segment
                    self.length.append(len(units))
                    self.page.append(npage)
                    self.pos.append(pos)
                    self.first.append(units[0])
                    self.where.append((p, n, i))
                    self.index.append(running)
                    self.line.append(line)
                    keys.append((npage, units[0], opens if para else None))
                slots.append(here)
                line += 1
            for j, here in enumerate(slots):
                two_down = slots[j + 2] if j + 2 < len(slots) else {}
                for k in (1, 2, 3):
                    for pos, (i, segment) in here.items():
                        if pos + k in here and (not nogap or here[pos + k][1] == segment):
                            self.pairs[k][0].append(i)
                            self.pairs[k][1].append(here[pos + k][0])
                        if pos + k in two_down:
                            self.placebo[k][0].append(i)
                            self.placebo[k][1].append(two_down[pos + k][0])
            if any(slots):
                npage += 1
        self.n, self.npage, self.words, self.lines = len(self.length), npage, running, line
        self.at_pos = {}
        for i, pos in enumerate(self.pos):
            self.at_pos.setdefault(pos, []).append(i)
        cells = {}
        for i, key in enumerate(keys):
            cells.setdefault(key, []).append(i)
        self.order = [i for cell in cells.values() for i in cell]
        self.cell = [float(c) for c, cell in enumerate(cells.values()) for _ in cell]
        self.cell_of = [0] * self.n
        for c, cell in enumerate(cells.values()):
            for i in cell:
                self.cell_of[i] = c
        self.frame = self.frame_of(self.length)

    def frame_of(self, x):
        """Page mean and page median at every slot."""
        by_page = [[] for _ in range(self.npage)]
        for value, page in zip(x, self.page):
            by_page[page].append(value)
        means = [sum(v) / len(v) for v in by_page]
        medians = [statistics.median(v) for v in by_page]
        return [means[p] for p in self.page], [medians[p] for p in self.page]

    def exchange(self, rng, x=None):
        x = self.length if x is None else x
        rnd = rng.random
        keys = [c + rnd() for c in self.cell]
        out = x[:]
        for slot, t in zip(self.order, sorted(range(self.n), key=keys.__getitem__)):
            out[slot] = x[self.order[t]]
        return out

    def residuals(self, x, mean):
        r0 = list(map(sub, x, mean))
        at = {pos: sum(map(r0.__getitem__, idx)) / len(idx) for pos, idx in self.at_pos.items()}
        return list(map(sub, r0, map(at.__getitem__, self.pos)))

    def moments(self, x, table, frame):
        """Return (mean products at 1, 2, 3 apart and of long pairs, V)."""
        r = self.residuals(x, frame[0])
        v = sum(map(mul, r, r)) / self.n
        out = []
        for k in (1, 2, 3):
            i, j = table[k]
            prod = list(map(mul, map(r.__getitem__, i), map(r.__getitem__, j)))
            out.append(sum(prod) / len(prod))
            if k == 1:
                long = list(map(gt, x, frame[1]))
                both = list(map(mul, map(long.__getitem__, i), map(long.__getitem__, j)))
                big = sum(compress(prod, both)) / sum(both)
        return (out[0], out[1], out[2], big, v)


NAMES = ("E1", "E2", "E3", "D", "L")


def ratios(moment, v):
    """(E1, E2, E3, D, L) as raw ratios, before the null mean is taken off."""
    e1, e2, e3, big = (m / v for m in moment[:4])
    return (e1, e2, e3, e1 - (e2 + e3) / 2, big)


class Null:
    def __init__(self, moments, observed_v=None):
        self.columns = list(zip(*(ratios(m, observed_v or m[4]) for m in moments)))
        self.mean = [statistics.fmean(c) for c in self.columns]

    def judge(self, raw):
        draws = len(self.columns[0])
        out = {}
        for c, name in enumerate(NAMES):
            out[name] = {
                "value": raw[c] - self.mean[c],
                "raw": raw[c],
                "null_mean": self.mean[c],
                "null_sd": statistics.stdev(self.columns[c]),
                "p": (1 + sum(x >= raw[c] - 1e-12 for x in self.columns[c])) / (draws + 1),
            }
        return out


def score(text, table, draws, seed, obsv=True):
    rng = random.Random(seed)
    frame = text.frame
    observed = text.moments(text.length, table, frame)
    moments = [text.moments(text.exchange(rng), table, frame) for _ in range(draws)]
    null = Null(moments, observed[4] if obsv else None)
    return {"eligible": text.n, "words": text.words, "pairs": [len(table[k][0]) for k in (1, 2, 3)],
            "draws": draws, **null.judge(ratios(observed, observed[4]))}


def doubtful(pages, lang):
    commas = periods = 0
    for language, lines in pages.values():
        if language == lang:
            for text in lines:
                body = clean(text)
                commas += body.count(",")
                periods += body.count(".")
    return {"commas": commas, "periods": periods, "share": commas / (commas + periods)}


FIRST = {"para": False, "nogap": False, "obsv": False}
JUDGED = {"para": True, "nogap": True, "obsv": True}


def arms(data, para, nogap, obsv, draws=999):
    result = {}
    for n, (name, file) in enumerate(FILES.items()):
        pages = read_pages(data / file)
        for lang in "BA":
            text = Text(rows(pages, lang), para, nogap)
            result[f"{lang} {name}"] = score(text, text.pairs, draws, 127600 + n * 10 + (lang == "A"), obsv)
            if lang == "B":
                result[f"placebo {name}"] = score(text, text.placebo, draws, 127602 + n * 10, obsv)
        result[f"doubtful {name}"] = doubtful(pages, "B")
    return result


def save(out, name, result):
    (out / f"{name}.json").write_text(json.dumps(result, indent=1) + "\n")


def scoring(data, out):
    save(out, "score", arms(data, **JUDGED))
    steps = {"first": arms(data, **FIRST)}
    for name in FIRST:
        steps[name] = arms(data, **{**FIRST, name: True})
    save(out, "steps", steps)


def main(data, out, stage):
    out.mkdir(parents=True, exist_ok=True)
    if stage == "score":
        scoring(data, out)
    else:
        from t1276_gate import gate
        save(out, "gate", gate(data))


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    main(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
