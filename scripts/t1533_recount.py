"""Recount of the T913 gate: common look-alikes of a rare word above it versus below.
Usage: t1533_recount.py DATA OUT.csv [COPIES]   (DATA is the dl folder)
"""
import math
import random
import re
import statistics
import sys
from collections import Counter
from operator import add

COMPOUNDS = re.compile(r"@\d+;|cth|ckh|cph|cfh|ch|sh|.")
FLIPS, BOOTS, OFFSETS, TARGET_A = 100_000, 10_000, range(1, 11), 0.09
CODES = {}


def encode(word):
    return "".join(CODES.setdefault(u, chr(0x100 + len(CODES))) for u in COMPOUNDS.findall(word))


def words_of(text):
    text = re.sub(r"<!.*?>", "", text)
    text = re.sub(r"<->|<~>", ".", text)
    text = re.sub(r"<.*?>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = text.replace("{", "").replace("}", "")
    return [encode(w) for w in re.split(r"[.,\s]+", text) if w and "?" not in w]


def load_ivtff(path):
    pages = {}
    for row in open(path, encoding="utf-8"):
        m = re.match(r"<(f[^.,>]+)\.[^,>]*,.(.)[^>]*>\s*(.*)", row)
        if m and m[2] == "P":
            pages.setdefault(m[1], []).append(("<%>" in m[3], words_of(m[3])))
    return list(pages.values())


def load_timm(path):
    lines = [(False, words_of(r)) for r in open(path, encoding="utf-8") if not r.startswith("#") and r.strip()]
    return [lines[i:i + 29] for i in range(0, len(lines), 29)]


def one_edit_pairs(rare, common):
    index = {}
    for c in common:
        index.setdefault(c, set()).add(c)
        for i in range(len(c)):
            index.setdefault(c[:i] + c[i + 1:], set()).add(c)
    out = {}
    for r in rare:
        found = set()
        for key in [r] + [r[:i] + r[i + 1:] for i in range(len(r))]:
            for c in index.get(key, ()):
                if len(c) == len(r):
                    if sum(a != b for a, b in zip(r, c)) == 1:
                        found.add(c)
                else:
                    short, long = sorted((r, c), key=len)
                    if len(long) - len(short) == 1 and any(long[:i] + long[i + 1:] == short for i in range(len(long))):
                        found.add(c)
        out[r] = found
    return out


class Text:
    def __init__(self, pages):
        self.freq = Counter(w for p in pages for _, ws in p for w in ws)
        rare = sorted(w for w, n in self.freq.items() if n <= 5)
        common = {w for w, n in self.freq.items() if n >= 6}
        self.near = one_edit_pairs(rare, common)
        self.choices = {r: sorted(s) for r, s in self.near.items() if s}
        self.weights = {r: [self.freq[c] for c in s] for r, s in self.choices.items()}
        self.first = [[f for f, _ in p] for p in pages]
        self.rare = [[[w for w in ws if w in self.near] for _, ws in p] for p in pages]
        self.common = [[[w for w in ws if w in common] for _, ws in p] for p in pages]
        self.partners = []
        for p in range(len(pages)):
            counts = [Counter(ws) for ws in self.common[p]]
            matrix = []
            for j, rs in enumerate(self.rare[p]):
                near = Counter()
                for r in rs:
                    near.update(self.near[r])
                matrix.append([sum(near[w] * n for w, n in c.items()) for c in counts])
            self.partners.append(matrix)
        self.n_rare = sum(len(r) for p, pr in enumerate(self.rare) for j, r in enumerate(pr) if not self.first[p][j])
        self.n_common = sum(len(c) for p, pc in enumerate(self.common) for j, c in enumerate(pc) if not self.first[p][j])
        # (page, position, offset) for every counted offset
        self.slots = [(p, j, k) for p, f in enumerate(self.first) for j in range(len(f)) for k in OFFSETS
                      if not f[j] and j - k >= 0 and j + k < len(f) and not f[j - k] and not f[j + k]]
        self.tokens = [(p, j, r) for p, pr in enumerate(self.rare) for j, rs in enumerate(pr)
                       for r in rs if r in self.choices and not self.first[p][j]]
        self.page_slots = [[] for _ in pages]
        for p, j, k in self.slots:
            self.page_slots[p].append((j, k))

    def shuffle(self, rng):
        """order[p][position] is the original line now at that position."""
        order = []
        for f in self.first:
            free = [j for j, first in enumerate(f) if not first]
            moved = free[:]
            rng.shuffle(moved)
            o = list(range(len(f)))
            for a, b in zip(free, moved):
                o[a] = b
            order.append(o)
        return order

    def identity(self):
        return [list(range(len(f))) for f in self.first]

    def plant(self, rng, order, number):
        """Returns changed partner matrices, keyed by page."""
        matrices, lines, used, done, tries = {}, {}, set(), 0, 0
        while done < number:
            tries += 1
            assert tries < 1000 * number
            p, j, r = self.tokens[rng.randrange(len(self.tokens))]
            # the token sits wherever its line went
            pos = order[p].index(j)
            k = rng.randrange(1, 11)
            f = self.first[p]
            if f[pos] or pos - k < 0 or pos + k >= len(f) or f[pos - k] or f[pos + k]:
                continue
            m = order[p][pos - k]
            line = lines.get((p, m), self.common[p][m])
            open_ = [i for i, w in enumerate(line) if w not in self.near[r] and (p, m, i) not in used]
            if not open_:
                continue
            i = rng.choice(open_)
            new = rng.choices(self.choices[r], self.weights[r])[0]
            old = line[i]
            if (p, m) not in lines:
                line = lines[p, m] = line[:]
            line[i] = new
            used.add((p, m, i))
            if p not in matrices:
                matrices[p] = [row[:] for row in self.partners[p]]
            for jj, rs in enumerate(self.rare[p]):
                matrices[p][jj][m] += sum((new in self.near[x]) - (old in self.near[x]) for x in rs)
            done += 1
        return matrices

    def tally(self, order, matrices=None):
        """Per page [hits above, common above, hits below, common below]."""
        out = []
        for p, slots in enumerate(self.page_slots):
            matrix = matrices.get(p, self.partners[p]) if matrices else self.partners[p]
            o, rare, common = order[p], self.rare[p], self.common[p]
            ha = ca = hb = cb = 0
            for j, k in slots:
                t, u, d = o[j], o[j - k], o[j + k]
                n = len(rare[t])
                if n:
                    ha += matrix[t][u]
                    ca += n * len(common[u])
                    hb += matrix[t][d]
                    cb += n * len(common[d])
            out.append((ha, ca, hb, cb))
        return out


def stat(ha, ca, hb, cb):
    a, b = ha / ca, hb / cb
    return 2 * (a - b) / (a + b)


def flip_p(rows, rng):
    ha, ca, hb, cb = map(sum, zip(*rows))
    observed = stat(ha, ca, hb, cb)
    delta = [((r[2] - r[0]) << 32) + (r[3] - r[1]) for r in rows]
    width = (len(delta) + 7) // 8
    noise = rng.randbytes(width * FLIPS)
    totals = [0] * FLIPS
    for c in range(width):
        table = [0]
        for bit in range(8):
            d = delta[c * 8 + bit] if c * 8 + bit < len(delta) else 0
            table += [t + d for t in table]
        totals = list(map(add, totals, map(table.__getitem__, noise[c::width])))
    all_h, all_c, more, less = ha + hb, ca + cb, 0, 0
    for total in totals:
        low = ((total + 0x80000000) & 0xffffffff) - 0x80000000
        x, y = ha + ((total - low) >> 32), ca + low
        value = stat(x, y, all_h - x, all_c - y)
        more += value >= observed - 1e-12
        less += value <= observed + 1e-12
    return (1 + more) / (FLIPS + 1), (1 + less) / (FLIPS + 1)


def boot_se(rows, rng):
    packed = [(a << 96) + (b << 64) + (c << 32) + d for a, b, c, d in rows]
    mask, values = 0xffffffff, []
    for _ in range(BOOTS):
        t = sum(rng.choices(packed, k=len(packed)))
        values.append(stat(t >> 96, (t >> 64) & mask, (t >> 32) & mask, t & mask))
    return statistics.pstdev(values)


def score(rows, rng):
    totals = list(map(sum, zip(*rows)))
    a = stat(*totals)
    p, p_rev = flip_p(rows, rng)
    return {"A": a, "p": p, "p_rev": p_rev, "se": boot_se(rows, rng), "hits_above": totals[0],
            "hits_below": totals[2]}


def one_copy(text, label, number):
    rng = random.Random(label)
    order = text.shuffle(rng)
    matrices = text.plant(rng, order, number) if number else None
    return score(text.tally(order, matrices), rng)


def mean_a(text, name, number):
    values = []
    for i in range(100):
        rng = random.Random(f"t1533:{name}:calibration:{i}")
        order = text.shuffle(rng)
        matrices = text.plant(rng, order, number)
        values.append(stat(*map(sum, zip(*text.tally(order, matrices)))))
    return statistics.mean(values)


def calibrate(text, name):
    """A first guess from the mean hits, then two proportional corrections."""
    hits = []
    for i in range(100):
        order = text.shuffle(random.Random(f"t1533:{name}:calibration:{i}"))
        rows = text.tally(order)
        hits.append(sum(r[0] + r[2] for r in rows) / 2)
    number = round(statistics.mean(hits) * 2 * (TARGET_A / 2) / (1 - TARGET_A / 2))
    for _ in range(2):
        number = round(number * TARGET_A / mean_a(text, name, number))
    return number


def main(data, out, copies=500):
    rows = []
    def put(text, case, name, value):
        rows.append((text, case, name, value))
        print(text, case, name, value, flush=True)

    timm = Text(load_timm(f"{data}/timm_gen/repo/executable/generate/generated_text.txt"))
    result = score(timm.tally(timm.identity()), random.Random("t1533:timm"))
    put("timm", "control", "rare", timm.n_rare)
    put("timm", "control", "common", timm.n_common)
    put("timm", "control", "hits", result["hits_above"] + result["hits_below"])
    for key in ("A", "p", "se"):
        put("timm", "control", key, f"{result[key]:.6f}")

    for name in ("ZL3b", "IT2a"):
        file = "ZL3b-n" if name == "ZL3b" else "IT2a-n"
        text = Text(load_ivtff(f"{data}/ivtff/{file}.txt"))
        put(name, "text", "pages", len(text.first))
        put(name, "text", "rare", text.n_rare)
        put(name, "text", "common", text.n_common)
        number = calibrate(text, name)
        put(name, "planted", "plants", number)
        for case, n in (("unplanted", 0), ("planted", number)):
            done = [one_copy(text, f"t1533:{name}:{case}:{i}", n) for i in range(copies)]
            put(name, case, "copies", copies)
            put(name, case, "supported",
                sum(r["A"] > 0 and r["p"] <= .01 and r["A"] >= .045 for r in done))
            put(name, case, "reversed", sum(r["A"] < 0 and r["p_rev"] <= .01 for r in done))
            put(name, case, "refuted", sum(r["A"] + 1.645 * r["se"] < .045 for r in done))
            for key in ("A", "se", "hits_above", "hits_below"):
                values = [r[key] for r in done]
                put(name, case, "mean_" + key, f"{statistics.mean(values):.6f}")
                put(name, case, "sd_" + key, f"{statistics.stdev(values):.6f}")
            hits = [r["hits_above"] + r["hits_below"] for r in done]
            put(name, case, "mean_hits", f"{statistics.mean(hits):.6f}")
            put(name, case, "sd_hits", f"{statistics.stdev(hits):.6f}")

    with open(out, "w") as fh:
        fh.write("text,case,name,value\n")
        fh.writelines(",".join(map(str, r)) + "\n" for r in rows)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], *map(int, sys.argv[3:]))
