#!/usr/bin/env python3
"""T1474: recount of T412b under results/t1474/plan.md.

Usage: t1474_count.py PART OUTDIR, PART one of controls redraw voynich other agree explore common.
"""
import collections
import csv
import difflib
import math
import random
import re
import sys
import time
import xml.etree.ElementTree as ET
from operator import add
from pathlib import Path

HOME = Path.home()
DL = HOME / "Source/voynich-log/dl"
ARCH = HOME / "Source/voynich-research"
TIMM = ARCH / "voynich_phase6/data/timm_generated_text.txt"
NAIBBE = ARCH / "voynich_20261028/controls/generated/naibbe_ciphertext.txt"
NATURAL = {"Latin": "rsl", "Italian": "ltsc", "German": "ltn"}
NLOGN = [0.0] + [n * math.log2(n) for n in range(1, 80000)]
FULL_DRAWS, BLOCKS, BLOCK_DRAWS, SUB_SHUFFLES = 1000, 5, 100, 20


def ivtff(name):
    """Paragraph lines as (page, language, locus, words) in file order."""
    lines, lang = [], {}
    for raw in (DL / "ivtff" / name).read_text(encoding="latin-1").splitlines():
        if raw.startswith("#"):
            continue
        head = re.match(r"<(f\w+)>\s*(.*)", raw)
        if head:
            var = re.search(r"\$L=(\w)", head[2])
            lang[head[1]] = var[1] if var else ""
            continue
        m = re.match(r"<(f\w+)\.(\w+),(.)(\w)\w*>\s*(.*)", raw)
        if not m or m[4] != "P":
            continue
        text = re.sub(r"<!.*?>", "", m[5]).replace("<->", ".")
        text = re.sub(r"<.*?>", "", text)
        text = re.sub(r"\[([^:\]]*)[^\]]*\]", r"\1", text)
        text = text.replace("{", "").replace("}", "")
        words = [w for w in re.split(r"[.,\s]+", text) if re.fullmatch(r"[a-z]+", w)]
        lines.append((m[1], lang.get(m[1], ""), f"{m[1]}.{m[2]}", words))
    return lines


def bible(name):
    for seg in ET.parse(DL / "bible" / f"{name}.xml").iter():
        if seg.tag.endswith("seg") and seg.text:
            yield from re.findall(r"[^\W\d_]+", seg.text.lower())


def pour(words, layout):
    words, out = iter(words), []
    for page, lang, locus, old in layout:
        new = [w for _, w in zip(old, words)]
        out.append((page, lang, locus, new))
    return out


def timm():
    lines = [l.split() for l in TIMM.read_text().splitlines() if l.strip() and not l.startswith("#")]
    return [(f"t{i // 29}", "", str(i), [w for w in ws if re.fullmatch(r"[a-z]+", w)])
            for i, ws in enumerate(lines)]


def runs(lines, letter):
    """(page, frame, length, line index, word index) for every run of the letter."""
    out = []
    pattern = re.compile(re.escape(letter) + "+")
    for li, (page, _, _, words) in enumerate(lines):
        for wi, word in enumerate(words):
            for m in pattern.finditer(word):
                frame = word[:m.start()] + "*" + word[m.end():]
                out.append((page, frame, min(len(m[0]), 4), li, wi))
    return out


class Group:
    def __init__(self, rows):
        pages, frames = {}, {}
        self.pages = [pages.setdefault(r[0], len(pages)) for r in rows]
        self.base = [frames.setdefault(r[1], len(frames)) * 8 for r in rows]
        self.lens = [r[2] for r in rows]
        self.n = len(rows)
        self.npages = len(pages)
        counts = collections.Counter(self.lens)
        self.h = (NLOGN[self.n] - sum(NLOGN[c] for c in counts.values())) / self.n
        self.frame_term = sum(NLOGN[c] for c in collections.Counter(self.base).values())

    def info(self, lens):
        joint = collections.Counter(map(add, self.base, lens))
        return self.h - (self.frame_term - sum(map(NLOGN.__getitem__, joint.values()))) / self.n

    def shuffled(self, rng):
        keys = list(map(add, self.pages, [rng.random() for _ in self.pages]))
        order = sorted(range(self.n), key=keys.__getitem__)
        return map(self.lens.__getitem__, order)

    def share(self, rng, draws):
        """R and the standard deviation of one null draw in R units."""
        if not self.h:
            return 0.0, 0.0
        null = [self.info(self.shuffled(rng)) for _ in range(draws)]
        mean = sum(null) / draws
        sd = math.sqrt(sum((x - mean) ** 2 for x in null) / (draws - 1))
        return (self.info(self.lens) - mean) / self.h, sd / self.h


def mean_sd(xs):
    mean = sum(xs) / len(xs)
    return mean, math.sqrt(sum((x - mean) ** 2 for x in xs) / (len(xs) - 1))


def interval(rows, rng, r):
    pages = list(dict.fromkeys(x[0] for x in rows))
    by_page = collections.defaultdict(list)
    for x in rows:
        by_page[x[0]].append(x)
    lows, highs = [], []
    for _ in range(BLOCKS):
        draws = []
        for _ in range(BLOCK_DRAWS):
            half = sorted(rng.sample(range(len(pages)), len(pages) // 2))
            sub = Group([x for i in half for x in by_page[pages[i]]])
            draws.append(sub.share(rng, SUB_SHUFFLES)[0])
        sd = mean_sd(draws)[1]
        lows.append(r - 1.96 * sd)
        highs.append(r + 1.96 * sd)
    return mean_sd(lows), mean_sd(highs)


def cell(out, label, rows):
    rng = random.Random(f"1474:{label}")
    group = Group(rows)
    r, sd = group.share(rng, FULL_DRAWS)
    shares = collections.Counter(group.lens)
    out(label, "runs", group.n)
    out(label, "shares", " / ".join(f"{shares[k] / group.n:.2f}" for k in (1, 2, 3, 4)))
    out(label, "H", f"{group.h:.6f}")
    out(label, "R", f"{r:.6f}", f"{sd / math.sqrt(FULL_DRAWS):.6f}", f"{sd:.6f}")
    (lo, lo_sd), (hi, hi_sd) = interval(rows, rng, r)
    out(label, "low", f"{lo:.6f}", f"{lo_sd / math.sqrt(BLOCKS):.6f}")
    out(label, "high", f"{hi:.6f}", f"{hi_sd / math.sqrt(BLOCKS):.6f}")


def controls(out, zl):
    for name, letters in NATURAL.items():
        lines = pour(bible(name), zl)
        for letter in letters:
            cell(out, f"{name} {letter}", runs(lines, letter))


def redraw(out, zl):
    rows = runs(pour(bible("Latin"), zl), "r")
    pool = [r[2] for r in rows]
    for label, p in (("redrawn all", 1.0), ("redrawn half", 0.5)):
        rng = random.Random(f"1474:{label}")
        values = []
        for _ in range(100):
            new = [(r[0], r[1], rng.choice(pool) if rng.random() < p else r[2], r[3], r[4])
                   for r in rows]
            values.append(Group(new).share(rng, 100)[0])
        mean, sd = mean_sd(values)
        out(label, "R", f"{mean:.6f}", f"{sd / 10:.6f}", f"{sd:.6f}")


def voynich(out, zl, it):
    for tr, lines in (("ZL", zl), ("IT", it)):
        for lang in "AB":
            part = [l for l in lines if l[1] == lang]
            for letter in "ei":
                cell(out, f"{tr} {lang} {letter}", runs(part, letter))


def other(out, zl):
    naibbe = [l for l in pour(NAIBBE.read_text().split(), zl) if l[3]]
    for name, lines in (("Timm", timm()), ("Naibbe", naibbe)):
        for letter in "ei":
            cell(out, f"{name} {letter}", runs(lines, letter))


def collapse(word):
    return re.sub(r"i+", "i", re.sub(r"e+", "e", word))


def agree(out, zl, it):
    other_lines = {l[2]: l[3] for l in it}
    pairs = []
    for _, _, locus, words in zl:
        theirs = other_lines.get(locus)
        if theirs is None:
            continue
        sm = difflib.SequenceMatcher(None, list(map(collapse, words)), list(map(collapse, theirs)),
                                     autojunk=False)
        for i, j, n in sm.get_matching_blocks():
            pairs += zip(words[i:i + n], theirs[j:j + n])
    for letter in "ei":
        total = zl_longer = it_longer = 0
        for a, b in pairs:
            x, y = (list(re.finditer(letter + "+", w)) for w in (a, b))
            if len(x) != 1 or len(y) != 1:
                continue
            fa, fb = (w[:m.start()] + "*" + w[m.end():] for w, m in ((a, x[0]), (b, y[0])))
            if fa != fb:
                continue
            total += 1
            la, lb = min(len(x[0][0]), 4), min(len(y[0][0]), 4)
            zl_longer += la > lb
            it_longer += lb > la
        out(f"agree {letter}", "pairs", total)
        out(f"agree {letter}", "rate", f"{(zl_longer + it_longer) / total:.6f}")
        out(f"agree {letter}", "zl_longer", zl_longer)
        out(f"agree {letter}", "it_longer", it_longer)


def explore(out, zl, it):
    draws = 500
    for tr, lines in (("ZL", zl), ("IT", it)):
        for lang in "AB":
            part = [l for l in lines if l[1] == lang]
            for letter in "ei":
                rows = runs(part, letter)
                xs = {"last word": [], "next first": [], "prev last": [], "page": []}
                for page, _, _, li, wi in rows:
                    words = part[li][3]
                    last = wi == len(words) - 1
                    xs["last word"].append(str(last))
                    xs["next first"].append("#" if last else words[wi + 1][0])
                    xs["prev last"].append("#" if wi == 0 else words[wi - 1][-1])
                    xs["page"].append(page)
                frames, by_frame = {}, collections.defaultdict(list)
                fid = [frames.setdefault(r[1], len(frames)) for r in rows]
                for i, f in enumerate(fid):
                    by_frame[f].append(i)
                lens = [r[2] for r in rows]
                order = sorted(range(len(rows)), key=fid.__getitem__)
                sf = [fid[i] for i in order]
                sl = [lens[i] for i in order]
                for name, x in xs.items():
                    label = f"explore {tr} {lang} {letter}"
                    rng = random.Random(f"1474:{label}:{name}")
                    cats = {}
                    base = [(fid[i] * 1000 + cats.setdefault(x[i], len(cats))) * 8 for i in order]
                    fx = sum(NLOGN[c] for c in collections.Counter(base).values())
                    fl = sum(NLOGN[c] for c in collections.Counter(f * 8 + l for f, l in zip(sf, sl)).values())
                    ft = sum(NLOGN[c] for c in collections.Counter(sf).values())

                    def info(values):
                        joint = collections.Counter(map(add, base, values))
                        return ((ft - fl) - (fx - sum(map(NLOGN.__getitem__, joint.values())))) / len(rows)

                    null = []
                    for _ in range(draws):
                        keys = list(map(add, sf, [rng.random() for _ in sf]))
                        perm = sorted(range(len(rows)), key=keys.__getitem__)
                        null.append(info(map(sl.__getitem__, perm)))
                    mean, sd = mean_sd(null)
                    excess = info(sl) - mean
                    out(label, name + " bits", f"{excess:.6f}", f"{sd / math.sqrt(draws):.6f}")
                    z = excess / sd if sd else 0.0
                    out(label, name + " z", f"{z:.4f}", f"{math.sqrt((1 + z * z / 2) / draws):.4f}")


def common(out, zl, it):
    cells = []
    for name, letters in NATURAL.items():
        lines = pour(bible(name), zl)
        cells += [(f"common {name} {c}", runs(lines, c)) for c in letters]
    for tr, lines in (("ZL", zl), ("IT", it)):
        for lang in "AB":
            part = [l for l in lines if l[1] == lang]
            cells += [(f"common {tr} {lang} {c}", runs(part, c)) for c in "ei"]
    for label, rows in cells:
        size = collections.Counter(r[1] for r in rows)
        group = Group([r for r in rows if size[r[1]] >= 10])
        r, sd = group.share(random.Random(f"1474:{label}"), FULL_DRAWS)
        out(label, "runs", group.n)
        out(label, "R", f"{r:.6f}", f"{sd / math.sqrt(FULL_DRAWS):.6f}", f"{sd:.6f}")


def main():
    part, outdir = sys.argv[1], Path(sys.argv[2])
    outdir.mkdir(parents=True, exist_ok=True)
    zl, it = ivtff("ZL3b-n.txt"), ivtff("IT2a-n.txt")
    start = time.time()
    with open(outdir / f"{part}.csv", "w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["cell", "name", "value", "se", "sd"])

        def out(label, name, *values):
            writer.writerow([label, name, *values])
            handle.flush()
            print(f"{time.time() - start:7.1f}s {label} {name} {values[0]}", file=sys.stderr, flush=True)

        args = {"controls": (zl,), "redraw": (zl,), "other": (zl,)}.get(part, (zl, it))
        globals()[part](out, *args)


if __name__ == "__main__":
    main()
