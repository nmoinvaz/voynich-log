"""T978: rebuild T949's first-use-order statistic from the transcriptions alone.

usage: python3 -I -B t978_recount.py DATA_DIR OUT_DIR [DRAWS]
"""
import csv
import ctypes
import hashlib
import math
import os
import random
import re
import sys
from bisect import bisect_left
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import repeat

CELLS = (("ZL3b_B", "ZL3b-n", "B"), ("IT2a_B", "IT2a-n", "B"), ("ZL3b_A", "ZL3b-n", "A"))
HEADER = re.compile(r"^<([^.,>]+)>\s*(.*)$")
LOCUS = re.compile(r"^<([^.,>]+)\.([^,>]+),([@+*=~&/!])([A-Za-z]\w?)>(.*)$")
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|.")


def below_normal():
    if os.name == "nt":
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)


def words(text):
    text = re.sub(r"<!.*?>", "", text)
    text = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", text)
    text = text.replace("{", "").replace("}", "")
    text = text.replace("<~>", "").replace("<->", ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\s", "", text)
    return [w for w in re.split(r"[.,]", text) if w]


def read_pages(path):
    """page -> (language, header line, slot words in reading order)."""
    language, header, slots = {}, {}, defaultdict(list)
    with open(path, encoding="utf-8") as handle:
        for line_no, line in enumerate(handle.read().split("\n"), 1):
            line = line.rstrip("\r")
            if line.startswith("#"):
                continue
            head = HEADER.match(line)
            if head:
                value = re.search(r"\$L=([^\s>]+)", head[2])
                language[head[1]], header[head[1]] = value[1] if value else "", line_no
                continue
            m = LOCUS.match(line)
            if m and m[4].startswith("P") and "<%>" not in re.sub(r"<!.*?>", "", m[5]):
                slots[m[1]] += words(m[5])[1:-1]
    return {p: (language[p], header[p], s) for p, s in slots.items() if len(s) >= 2}


class Page:
    def __init__(self, slots, exact_counts):
        self.first, self.n = {}, Counter()
        for i, word in enumerate(slots):
            if re.fullmatch("[a-z]+", word):
                form = tuple(GLYPH.findall(word))
                self.first.setdefault(form, i)
                self.n[form] += 1
        self.pairs = {}
        for long in self.first:
            for i, glyph in enumerate(long):
                short = long[:i] + long[i + 1:]
                if short in self.first:
                    self.pairs[long, short] = glyph
        self.sets = defaultdict(list)
        for form in self.first:
            size, cap = len(form), min(self.n[form], 4)
            for glyph, count in Counter(form).items():
                self.sets[size, cap, glyph, count].append(form)
        self.lacking = defaultdict(list)
        for form in self.first:
            self.lacking[len(form), min(self.n[form], 4)].append(form)
        self.near = defaultdict(list)
        for (long, short), glyph in self.pairs.items():
            key = (glyph, len(long), min(self.n[long], 4), min(self.n[short], 4),
                   long.count(glyph))
            self.near[key].append((long, short))
        self.exact_counts = exact_counts

    def side_a(self, key):
        glyph, size, cap, _, k = key
        return self.sets.get((size, cap, glyph, k), [])

    def side_b(self, key):
        glyph, size, _, cap, k = key
        if k > 1:
            return self.sets.get((size - 1, cap, glyph, k - 1), [])
        return [f for f in self.lacking.get((size - 1, cap), []) if glyph not in f]

    def rectangles(self, long, short):
        """The sets of placebo pairs (A x B less deletion pairs) matched to one deletion pair."""
        glyph = self.pairs[long, short]
        base = (glyph, len(long), min(self.n[long], 4), min(self.n[short], 4))
        if self.exact_counts:
            counts = [long.count(glyph)]
        else:
            counts = sorted({k for s, c, g, k in self.sets
                             if (s, c, g) == (len(long), base[2], glyph)})
        return [base + (k,) for k in counts]

    def size(self, key):
        return len(self.side_a(key)) * len(self.side_b(key)) - len(self.near.get(key, []))

    def d(self, a, b):
        return (self.first[a] < self.first[b]) - Fraction(self.n[a], self.n[a] + self.n[b])


def observed(page):
    """(glyph, d of the unit, mean d of its placebo pairs) per unit, plus the left-out count."""
    cache, units, left_out = {}, [], 0
    for long, short in page.pairs:
        keys = [k for k in page.rectangles(long, short) if page.size(k)]
        if not keys:
            left_out += 1
            continue
        total = Fraction(0)
        for key in keys:
            if key not in cache:
                near = set(page.near.get(key, []))
                cache[key] = sum((page.d(a, b) for a in page.side_a(key)
                                  for b in page.side_b(key) if (a, b) not in near), Fraction(0))
            total += cache[key]
        size = sum(page.size(k) for k in keys)
        units.append((page.pairs[long, short], page.d(long, short), total / size,
                      long, short, keys, size))
    return units, left_out


class Null:
    """V of one page as a function of the order in which its forms first appear."""

    def __init__(self, page, units, total_units):
        weight, coef = defaultdict(float), defaultdict(float)
        const = Fraction(0)
        for _, _, placebo, long, short, keys, size in units:
            share = Fraction(page.n[long], page.n[long] + page.n[short])
            placebo_share = sum(
                (Fraction(page.n[a], page.n[a] + page.n[b]) for key in keys
                 for a in page.side_a(key) for b in page.side_b(key)
                 if (a, b) not in page.near.get(key, [])), Fraction(0)) / size
            const += (placebo_share - share) / total_units
            coef[long, short] += 1 / total_units
            for key in keys:
                weight[key] += 1 / (total_units * size)
        for key, w in weight.items():
            for pair in page.near.get(key, []):
                coef[pair] += w
        forms = {}
        index = lambda f: forms.setdefault(f, len(forms))
        self.coef = [(index(a), index(b), w) for (a, b), w in coef.items()]
        sides_a, self.rects = {}, []
        for key, w in weight.items():
            glyph, size, cap, _, k = key
            name = size, cap, glyph, k
            if name not in sides_a:
                sides_a[name] = (len(sides_a), [index(f) for f in page.side_a(key)])
            self.rects.append((sides_a[name][0], [index(f) for f in page.side_b(key)], w))
        self.sides_a = [members for _, members in sides_a.values()]
        self.spans, start = [], 0
        for form in forms:
            self.spans.append((start, start + page.n[form]))
            start += page.n[form]
        self.tokens = start
        self.first = [page.first[f] for f in forms]
        self.const = float(const)

    def value(self, pos):
        get = pos.__getitem__
        ordered = [sorted(map(get, members)) for members in self.sides_a]
        out = self.const
        for a, b, w in self.coef:
            if pos[a] < pos[b]:
                out += w
        for side, members, w in self.rects:
            out -= w * sum(map(bisect_left, repeat(ordered[side]), map(get, members)))
        return out

    def draw(self, rnd):
        """A page shuffle by random sort keys: a form appears first at its smallest key."""
        keys = [rnd() for _ in range(self.tokens)]
        return self.value([keys[s] if e - s == 1 else min(keys[s:e]) for s, e in self.spans])


def places(value, digits):
    scaled = round(value * 10 ** digits)
    sign, scaled = "-" if scaled < 0 else "+", abs(scaled)
    return "%s%d.%0*d" % (sign, scaled // 10 ** digits, digits, scaled % 10 ** digits)


def mean(values):
    values = list(values)
    return sum(values, Fraction(0)) / len(values)


def write(out_dir, name, header, rows):
    with open(os.path.join(out_dir, name), "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def cell_units(pages, exact_counts):
    built, units, left = [], [], []
    for name, (_, line, slots) in pages:
        page = Page(slots, exact_counts)
        found, left_out = observed(page)
        built.append((name, line, len(slots), page, found, left_out))
        units += found
        left += [left_out]
    return built, units, sum(left)


def main(data_dir, out_dir, draws="10000"):
    below_normal()
    os.makedirs(out_dir, exist_ok=True)
    draws = int(draws)
    inputs, cells, pages_out, glyphs, other = [], [], [], [], []
    for name in ("ZL3b-n", "IT2a-n"):
        with open(os.path.join(data_dir, name + ".txt"), "rb") as handle:
            inputs.append((name, hashlib.sha256(handle.read()).hexdigest()))
    for cell, file, language in CELLS:
        pages = [(p, v) for p, v in read_pages(os.path.join(data_dir, file + ".txt")).items()
                 if v[0] == language]
        built, units, left_out = cell_units(pages, False)
        v = mean(u[1] - u[2] for u in units)
        nulls = [Null(page, found, len(units))
                 for _, _, _, page, found, _ in built if found]
        fast = sum(n.value(n.first) for n in nulls)
        assert math.isclose(fast, float(v), abs_tol=1e-9), (cell, fast, float(v))
        rnd = random.Random("978:" + cell).random
        values = []
        for _ in range(draws):
            values.append(sum(n.draw(rnd) for n in nulls))
        centre = sum(values) / draws
        sd = math.sqrt(sum((x - centre) ** 2 for x in values) / draws)
        extreme = sum(abs(x) >= abs(float(v)) - 1e-12 for x in values)
        p = (1 + extreme) / (draws + 1)
        cells.append((cell, len(pages), sum(b[2] for b in built), len(units), left_out,
                      places(v, 4), places(v, 8), places(mean(u[2] for u in units), 8),
                      "%.6f" % centre, "%.6f" % sd, "%.4f" % p,
                      "%.4f" % (abs(float(v)) + 1.96 * sd), draws))
        pages_out += [(cell, p_name, line, slots, len(found), out)
                      for p_name, line, slots, _, found, out in built]
        for glyph in sorted({u[0] for u in units}):
            own = [u[1] - u[2] for u in units if u[0] == glyph]
            rest = [u[1] - u[2] for u in units if u[0] != glyph]
            glyphs.append((cell, glyph, len(own), places(mean(own), 8), places(mean(rest), 8)))
        _, alt, alt_left = cell_units(pages, True)
        other.append((cell, len(alt), alt_left, places(mean(u[1] - u[2] for u in alt), 8),
                      places(mean(u[2] for u in alt), 8)))
        print(cell, "units", len(units), "left", left_out, "V", places(v, 4), "sd %.4f" % sd,
              flush=True)

    write(out_dir, "inputs.csv", ("file", "sha256"), inputs)
    write(out_dir, "cells.csv", ("cell", "pages", "slots", "units", "left_out", "V4", "V",
                                 "placebo_mean", "null_mean", "sd", "p", "bound", "draws"), cells)
    write(out_dir, "pages.csv", ("cell", "page", "header_line", "slots", "units", "left_out"),
          pages_out)
    write(out_dir, "glyphs.csv", ("cell", "glyph", "units", "V", "V_without"), glyphs)
    write(out_dir, "exact_count_reading.csv",
          ("cell", "units", "left_out", "V", "placebo_mean"), other)


if __name__ == "__main__":
    main(*sys.argv[1:])
