#!/usr/bin/env python3
"""Recount the power of the seven opening pairs under planted excesses (T1293)."""
import bisect
import json
import math
import random
import re
import sys
from collections import defaultdict
from itertools import accumulate
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = Path.home() / "Source/voynich-log/dl/ivtff"
OUT = ROOT / "results/t1293"

CODES = ["y", "o", "d", "s", "q", "ch", "sh", "-"]
CODE = {c: i for i, c in enumerate(CODES)}
K = len(CODES)
SEVEN = [("y", "o"), ("y", "d"), ("o", "q"), ("d", "q"), ("s", "q"), ("q", "ch"), ("q", "sh")]
T = [0] * (K * K)
for a, b in SEVEN:
    T[CODE[a] * K + CODE[b]] = 1
V101 = {"9": "y", "o": "o", "8": "d", "s": "s", "4": "q", "1": "ch", "2": "sh"}
FILES = {"ZL3b": "ZL3b-n.txt", "IT2a": "IT2a-n.txt", "GC2a": "GC2a-n.txt"}
NULLS = 10000
TRIALS = 200


# ---------------------------------------------------------------- reading the files

def load(reading):
    pages = []
    with open(DATA / FILES[reading], encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.rstrip("\n")
            head = re.match(r"<(f[^.,>]+)>\s*(.*)", line)
            if head:
                meta = dict(re.findall(r"\$(\w)=(\w+)", head.group(2)))
                pages.append({"name": head.group(1), "meta": meta, "loci": []})
                continue
            locus = re.match(r"<(f[^.,>]+)\.([^,>]+),(.)(\w+)>\s*(.*)", line)
            if locus:
                pages[-1]["loci"].append({"marker": locus.group(3), "type": locus.group(4),
                                          "raw": locus.group(5)})
    return pages


def clean(raw):
    text = re.sub(r"<!.*?>", "", raw)
    text = text.replace("<%>", "").replace("<$>", "")
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    return text.replace("{", "").replace("}", "").strip()


def words(text):
    text = re.sub(r"<[^>]*>", ".", text)
    return [w for w in re.split(r"[.,\s]+", text) if w]


def cls(word, reading):
    if reading == "GC2a":
        return CODE[V101.get(word[0], "-")]
    if word[:2] in ("ch", "sh"):
        return CODE[word[:2]]
    return CODE[word[0]] if word[0] in "yodsq" else CODE["-"]


def build(reading):
    """Pages with paragraphs; each line is a dict of its words and gap split."""
    pages = load(reading)
    for page in pages:
        paragraphs, current = [], []
        for locus in page["loci"]:
            if not locus["type"].startswith("P"):
                continue
            raw = locus["raw"]
            if "<%>" in raw and current:
                paragraphs.append(current)
                current = []
            text = clean(raw)
            ws = words(text)
            if ws:
                split = None
                if "<->" in text:
                    left, right = text.split("<->", 1)
                    split = (words(left), words(right))
                current.append({"words": ws, "split": split, "cls": cls(ws[0], reading),
                                "text": text})
            if "<$>" in raw and current:
                paragraphs.append(current)
                current = []
        if current:
            paragraphs.append(current)
        page["paragraphs"] = paragraphs
    return pages


ZL_META = {}


def section(page):
    return ZL_META[page["name"]].get("I")


# ---------------------------------------------------------------- nulls and plants

class Exchange:
    """Lower openings exchanged among the pairs of one stratum."""

    def __init__(self, pairs):
        groups = defaultdict(list)
        for stratum, up, low in pairs:
            groups[stratum].append((up, low))
        self.strata = [([u * K for u, _ in g], [l for _, l in g]) for g in groups.values()]
        self.n = len(pairs)
        self.observed = sum(T[u * K + l] for _, u, l in pairs)
        expected = 0.0
        for up, low in self.strata:
            lows = [0] * K
            for l in low:
                lows[l] += 1
            expected += sum(T[u + l] * lows[l] for u in up for l in range(K)) / len(low)
        self.E = expected
        self.fixed = 0
        self.live = []
        for up, low in self.strata:
            column = {tuple(T[u + l] for u in up) for l in set(low)}
            if len(column) == 1:
                self.fixed += sum(column.pop())
            else:
                self.live.append((up, low))
        self.gainers = [[] for _ in range(K * K)]
        for a in range(K * K):
            u1, l1 = divmod(a, K)
            for b in range(a + 1, K * K):
                u2, l2 = divmod(b, K)
                gain = T[u1 * K + l2] + T[u2 * K + l1] - T[a] - T[b]
                if gain > 0:
                    self.gainers[a].append((b, gain))

    def draw(self, rng):
        total = self.fixed
        for up, low in self.live:
            low = low[:]
            rng.shuffle(low)
            total += sum(map(T.__getitem__, map(int.__add__, up, low)))
        return total

    def copy(self, rng):
        state = []
        total = self.fixed
        for up, low in self.live:
            low = low[:]
            rng.shuffle(low)
            cells = [0] * (K * K)
            for u, l in zip(up, low):
                cells[u + l] += 1
                total += T[u + l]
            state.append(cells)
        return state, total

    def moves(self, cells):
        out = []
        present = [c for c in range(K * K) if cells[c]]
        for a in present:
            for b, gain in self.gainers[a]:
                if cells[b]:
                    out.append((gain, cells[a] * cells[b], a, b))
        return out

    def apply(self, cells, move):
        _, _, a, b = move
        u1, l1 = divmod(a, K)
        u2, l2 = divmod(b, K)
        cells[a] -= 1
        cells[b] -= 1
        cells[u1 * K + l2] += 1
        cells[u2 * K + l1] += 1


class Shuffle:
    """Middle lines of each paragraph shuffled; first, second and last fixed."""

    def __init__(self, paragraphs):
        self.paragraphs = [p for p in paragraphs if len(p) >= 2]
        self.n = sum(len(p) - 1 for p in self.paragraphs)
        self.observed = sum(self.score(p) for p in self.paragraphs)
        self.fixed = 0
        self.live = []
        expected = 0.0
        for p in self.paragraphs:
            middle = list(range(2, len(p) - 1))
            pool = [p[i] for i in middle]
            for i in range(len(p) - 1):
                a, b = i in middle, i + 1 in middle
                if a and b:
                    m = len(pool)
                    expected += sum(T[pool[x] * K + pool[y]] for x in range(m)
                                    for y in range(m) if x != y) / (m * (m - 1))
                elif a:
                    expected += sum(T[x * K + p[i + 1]] for x in pool) / len(pool)
                elif b:
                    expected += sum(T[p[i] * K + x] for x in pool) / len(pool)
                else:
                    expected += T[p[i] * K + p[i + 1]]
            if len(set(pool)) > 1:
                self.live.append(p)
            else:
                self.fixed += self.score(p)
        self.E = expected

    @staticmethod
    def score(p):
        return sum(T[a * K + b] for a, b in zip(p, p[1:]))

    def shuffled(self, p, rng):
        middle = p[2:-1]
        rng.shuffle(middle)
        return p[:2] + middle + p[-1:]

    def draw(self, rng):
        return self.fixed + sum(self.score(self.shuffled(p, rng)) for p in self.live)

    def copy(self, rng):
        state = [self.shuffled(p, rng) for p in self.live]
        return state, self.fixed + sum(map(self.score, state))

    def moves(self, p):
        out = []
        base = self.score(p)
        for i in range(2, len(p) - 1):
            for j in range(i + 1, len(p) - 1):
                if p[i] == p[j]:
                    continue
                p[i], p[j] = p[j], p[i]
                gain = self.score(p) - base
                p[i], p[j] = p[j], p[i]
                if gain > 0:
                    out.append((gain, 1, i, j))
        return out

    def apply(self, p, move):
        _, _, i, j = move
        p[i], p[j] = p[j], p[i]


def plant(unit, goal, rng):
    """Return (completed, total) of one fresh copy pushed up to the goal."""
    state, total = unit.copy(rng)
    if goal <= total:
        return True, total
    moves = [unit.moves(s) for s in state]
    top = 4
    weight = [[0] * len(state) for _ in range(top + 1)]
    for i, ms in enumerate(moves):
        for m in ms:
            weight[m[0]][i] += m[1]
    while total < goal:
        need = min(top, goal - total)
        combined = weight[1] if need == 1 else list(map(sum, zip(*weight[1:need + 1])))
        cum = list(accumulate(combined))
        if not cum or cum[-1] == 0:
            return False, total
        i = bisect.bisect_right(cum, rng.randrange(cum[-1]))
        options = [m for m in moves[i] if m[0] <= need]
        inner = list(accumulate(m[1] for m in options))
        move = options[bisect.bisect_right(inner, rng.randrange(inner[-1]))]
        unit.apply(state[i], move)
        total += move[0]
        moves[i] = unit.moves(state[i])
        for g in range(1, top + 1):
            weight[g][i] = 0
        for m in moves[i]:
            weight[m[0]][i] += m[1]
    return True, total


def binomial_cdf(n, p):
    lp, lq = math.log(p), math.log1p(-p)
    base = math.lgamma(n + 1)
    pmf = [math.exp(base - math.lgamma(k + 1) - math.lgamma(n - k + 1) + k * lp + (n - k) * lq)
           for k in range(n + 1)]
    return list(accumulate(pmf))


def measure(name, unit, level, read):
    rng = random.Random(f"t1293 {name} null")
    null = sorted(unit.draw(rng) for _ in range(NULLS))

    def tail(x):
        return (1 + NULLS - bisect.bisect_left(null, x)) / (NULLS + 1)

    def first(limit):
        x = 0
        while tail(x) >= limit:
            x += 1
        return x

    cut = first(level)
    se = math.sqrt(level * (1 - level) / NULLS)
    out = {"n": unit.n, "E": unit.E, "null_mean": sum(null) / NULLS, "cut": cut,
           "cut_low": first(level + 3 * se), "cut_high": first(level - 3 * se)}
    if read:
        out["observed"] = unit.observed
        out["p"] = tail(unit.observed)

    rng = random.Random(f"t1293 {name} fixed")
    goal = round(1.3701 * unit.E)
    results = [plant(unit, goal, rng) for _ in range(20)]
    out["fixed_goal"] = goal
    out["fixed"] = sum(done and total >= cut for done, total in results)

    rng = random.Random(f"t1293 {name} binomial")
    cdf = binomial_cdf(unit.n, 1.37 * unit.E / unit.n)
    detected = completed = 0
    for _ in range(TRIALS):
        goal = min(unit.n, bisect.bisect_right(cdf, rng.random()))
        done, total = plant(unit, goal, rng)
        completed += done
        detected += done and total >= cut
    out["detected"] = detected
    out["completed"] = completed
    below_goal = cdf[cut - 1] if 0 < cut <= unit.n else (0.0 if cut == 0 else 1.0)
    below_null = bisect.bisect_left(null, cut) / NULLS
    out["predicted"] = 1 - below_goal * below_null
    return out


# ---------------------------------------------------------------- units

def lines_pairs(pages):
    """Consecutive lines of one paragraph on one page."""
    for page in pages:
        for para in page["paragraphs"]:
            for above, below in zip(para, para[1:]):
                yield page, above, below


def poststem(pages, reading):
    rows = []
    for page, a, b in lines_pairs(pages):
        if a["split"] and b["split"] and a["split"][1] and b["split"][1]:
            rows.append((page, a, b))
    return rows


def offsets(line_words):
    return [0] + list(accumulate(len(w) for w in line_words))


def covering(above_words, start):
    off = offsets(above_words)
    for i, w in enumerate(above_words):
        if off[i] <= start < off[i + 1]:
            return w
    return None


def t662_units(pages, reading):
    kept = []
    for index, page in enumerate(pages):
        lines = [l for p in page["paragraphs"] for l in p]
        name = page["name"]
        match = re.match(r"f(\d+)([rv])$", name)
        if lines and match:
            kept.append((index, int(match.group(1)), match.group(2), lines))
    pairs = {"facing": [], "turned": []}
    for (i, leaf, side, lines), (j, leaf2, side2, lines2) in zip(kept, kept[1:]):
        if j != i + 1:
            continue
        pair = (0, lines[-1]["cls"], lines2[0]["cls"])
        if side == "v" and side2 == "r" and leaf2 > leaf:
            pairs["facing"].append(pair)
        elif side == "r" and side2 == "v" and leaf2 == leaf:
            pairs["turned"].append(pair)
    for key, rows in pairs.items():
        yield ("F743", reading, key), Exchange(rows), .01


def shuffle_unit(pages, keep):
    return Shuffle([[l["cls"] for l in p] for page in pages if keep(page) for p in page["paragraphs"]])


def t668_units(pages, reading):
    hand = lambda page: page["meta"].get("H")
    for h in ("1", "2", "3", "5"):
        yield ("F760", reading, h), shuffle_unit(pages, lambda p: hand(p) == h), .01
    yield ("F760", reading, "A-1"), shuffle_unit(
        pages, lambda p: p["meta"].get("L") == "A" and hand(p) not in (None, "1")), .01
    if reading == "ZL3b":
        yield ("F760", "ZL3b_davis", "2"), shuffle_unit(
            pages, lambda p: hand(p) == "2" and p["name"] != "f85r2"), .01


def t701_units(pages, reading):
    hand = lambda page: page["meta"].get("H")
    groups = {f"{h} / {s}": (lambda p, h=h, s=s: hand(p) == h and section(p) == s)
              for h, s in (("1", "H"), ("1", "P"), ("2", "B"), ("2", "H"), ("3", "S"))}
    for s in "HT":
        groups[f"* / {s}"] = lambda p, s=s: hand(p) is not None and section(p) == s
    groups["2+3 / H-B"] = lambda p: section(p) == "H" and p["meta"].get("L") == "B" and hand(p) in ("2", "3")
    for key, keep in groups.items():
        yield ("F780", reading, key), shuffle_unit(pages, keep), .01


def t705_units(pages, reading):
    rows = []
    for page in pages:
        stratum = (page["meta"].get("L"), section(page))
        for a, b in zip(page["paragraphs"], page["paragraphs"][1:]):
            rows.append((stratum, a[-1]["cls"], b[0]["cls"]))
    yield ("F788", reading, "cross-break"), Exchange(rows), .05


def t707_units(pages, reading):
    rows = defaultdict(list)
    for page in pages:
        stratum = (page["meta"].get("L"), section(page))
        for para in page["paragraphs"]:
            for i, (a, b) in enumerate(zip(para, para[1:])):
                if i == 0:
                    position = "1→2"
                elif i == 1:
                    position = "2→3"
                elif i == len(para) - 2:
                    position = "Last"
                else:
                    position = "Middle"
                rows[position].append((stratum, a["cls"], b["cls"]))
    for position in ("1→2", "2→3", "Middle", "Last"):
        yield ("F795", reading, position), Exchange(rows[position]), .05


def t708_units(pages, reading):
    rows = []
    for page, a, b in lines_pairs(pages):
        if a["split"] or b["split"]:
            continue
        off = offsets(b["words"])
        count = len(b["words"])
        for i in range(1, count):
            above = covering(a["words"], off[i])
            if above:
                stratum = (page["name"], 5 * i // count, i % 2)
                rows.append((stratum, cls(above, reading), cls(b["words"][i], reading)))
    yield ("F796", reading, "mid-line words"), Exchange(rows), .05


def t712_units(pages, reading):
    for h, quires in (("1", "ABCDFG"), ("2", "MN"), ("3", "T")):
        for q in quires:
            keep = lambda p, h=h, q=q: (p["meta"].get("H") == h and ZL_META[p["name"]].get("Q") == q
                                        and (h != "1" or section(p) == "H"))
            yield ("F800", reading, f"{h} / {q}"), shuffle_unit(pages, keep), .05


def stem_units(pages, reading):
    post, last, opener, own = [], [], [], []
    for page, a, b in poststem(pages, reading):
        name = page["name"]
        low = cls(b["split"][1][0], reading)
        up = cls(a["split"][1][0], reading)
        post.append((name, up, low))
        if b["split"][0]:
            last.append((name, up, cls(b["split"][0][-1], reading)))
        opener.append((name, a["cls"], low))
        own.append((name, b["cls"], low))
    yield ("F811", reading, "post-stem"), Exchange(post), .05
    yield ("F811", reading, "last word before stem"), Exchange(last), .05
    yield ("F814", reading, "(i) post-stem above"), Exchange(post), .05
    yield ("F814", reading, "(ii) line n opener"), Exchange(opener), .05
    yield ("F814", reading, "(iii) own line opener"), Exchange(own), .05


def label_class(raw, reading):
    text = clean(raw).replace("<->", "")
    text = re.sub(r"<[^>]*>", "", text)
    ws = [w for w in re.split(r"[.,\s]+", text) if w]
    if not ws or not re.fullmatch(r"[a-z]+", ws[0]):
        return None
    return cls(ws[0], reading)


def t726_units(pages, reading):
    chain, under = [], []
    for page in pages:
        previous = None
        line = None
        for locus in page["loci"]:
            kind = locus["type"]
            if kind.startswith("P"):
                ws = words(clean(locus["raw"]))
                if ws:
                    line = cls(ws[0], reading)
            got = label_class(locus["raw"], reading) if kind.startswith("L") else None
            if got is None:
                previous = None
                continue
            if previous and previous[0] == kind:
                chain.append((page["name"], previous[1], got))
            previous = (kind, got)
            if line is not None:
                under.append((page["name"], line, got))
    yield ("F821", reading, "label pairs"), Exchange(chain), .05
    yield ("F821", reading, "label under line"), Exchange(under), .05


def t737_units(pages, reading):
    rows = []
    for page in pages:
        previous = None
        for locus in page["loci"]:
            if locus["type"][0] not in "RC":
                continue
            got = label_class(locus["raw"].replace("<->", "."), reading)
            if got is not None and previous is not None:
                rows.append((page["name"], previous, got))
            previous = got
    yield ("F825", reading, "ring pairs"), Exchange(rows), .05


def t730_units(pages, reading):
    above, opener = [], []
    for page, a, b in lines_pairs(pages):
        if a["split"] or not b["split"] or not b["split"][1]:
            continue
        word = b["split"][1][0]
        over = covering(a["words"], sum(map(len, b["split"][0])))
        if over is None:
            continue
        above.append((page["name"], cls(over, reading), cls(word, reading)))
        opener.append((page["name"], a["cls"], cls(word, reading)))
    yield ("F840", reading, "(i) word above"), Exchange(above), .05
    yield ("F840", reading, "(ii) line n opener"), Exchange(opener), .05


def t732_units(books):
    lookup = {}
    for reading, pages in books.items():
        for page in pages:
            number = 0
            for locus in page["loci"]:
                number += 1
                lookup[reading, page["name"], locus.get("number", number)] = locus
    mapped = defaultdict(list)
    for page, a, b in poststem(books["ZL3b"], "ZL3b"):
        found = {}
        for reading in books:
            chosen = []
            for line in (a, b):
                if "<~>" in line["text"]:
                    break
                other = lookup.get((reading, page["name"], line["number"]))
                if other is None:
                    break
                ws = words(clean(other["raw"]))
                index = len(line["split"][0])
                if len(ws) != len(line["words"]) or index >= len(ws):
                    break
                if reading != "GC2a" and not re.fullmatch(r"[a-z]+", ws[index]):
                    break
                if not re.fullmatch(r"[a-z]+", line["split"][1][0]):
                    break
                chosen.append(cls(ws[index], reading))
            if len(chosen) == 2:
                found[reading] = (page["name"], *chosen)
        if "ZL3b" in found and "GC2a" in found:
            mapped["ZL3b"].append(found["ZL3b"])
            mapped["GC2a"].append(found["GC2a"])
            if "IT2a" in found:
                mapped["IT2a"].append(found["IT2a"])
    yield ("F822", "ZL3b", "on M"), Exchange(mapped["ZL3b"]), .05
    yield ("F822", "GC2a", "on M"), Exchange(mapped["GC2a"]), .05
    yield ("F822", "IT2a", "on M3"), Exchange(mapped["IT2a"]), .05


def t736_units(pages, reading):
    groups = defaultdict(list)
    for page, a, b in poststem(pages, reading):
        row = (page["name"], cls(a["split"][1][0], reading), cls(b["split"][1][0], reading))
        for family, value in (("hand", page["meta"].get("H")), ("section", section(page)),
                              ("currier", page["meta"].get("L"))):
            if value:
                groups[f"{family} / {value}"].append(row)
    for key, rows in groups.items():
        if len(rows) >= 20:
            yield ("F824", reading, key), Exchange(rows), .05


def units():
    books = {r: build(r) for r in FILES}
    ZL_META.update({p["name"]: p["meta"] for p in books["ZL3b"]})
    number_lines(books)
    for reading in ("ZL3b", "IT2a", "GC2a"):
        pages = books[reading]
        yield from t662_units(pages, reading)
        yield from t707_units(pages, reading)
        if reading == "GC2a":
            continue
        for maker in (t668_units, t701_units, t705_units, t712_units, stem_units, t726_units,
                      t737_units, t730_units, t736_units):
            yield from maker(pages, reading)
    yield from t708_units(books["ZL3b"], "ZL3b")
    yield from t732_units(books)


def number_lines(books):
    """Tie each paragraph line to its locus number, for mapping lines across readings."""
    for reading, pages in books.items():
        raw = load_numbers(reading)
        for page in pages:
            for locus, number in zip(page["loci"], raw[page["name"]]):
                locus["number"] = number
            by_text = [l for l in page["loci"] if l["type"].startswith("P") and words(clean(l["raw"]))]
            lines = [l for p in page["paragraphs"] for l in p]
            for line, locus in zip(lines, by_text):
                line["number"] = locus["number"]


def load_numbers(reading):
    numbers = defaultdict(list)
    with open(DATA / FILES[reading], encoding="utf-8", errors="replace") as f:
        for line in f:
            match = re.match(r"<(f[^.,>]+)\.([^,>]+),", line)
            if match:
                numbers[match.group(1)].append(match.group(2))
    return numbers


def logged_sides():
    sides = {}
    for line in (ROOT / "results/t743/units.md").read_text().splitlines():
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) == 13 and cells[0].startswith("F") and cells[0][1].isdigit():
            sides[cells[0], cells[2], cells[3]] = cells[12]
    return sides


def main():
    out_name = sys.argv[1]
    only = sys.argv[2:]
    sides = logged_sides()
    records = []
    for key, unit, level in units():
        if key not in sides or (only and key[0] not in only):
            continue
        record = {"finding": key[0], "reading": key[1], "unit": key[2], "level": level,
                  "side": sides[key]}
        record.update(measure(" ".join(key), unit, level, sides[key] != "not read"))
        records.append(record)
        print(*key, record["n"], round(record["E"], 2), record["detected"], flush=True)
    (OUT / out_name).write_text(json.dumps(records, indent=1, ensure_ascii=False) + "\n")
    missing = [k for k in sides if not only and k not in {(r["finding"], r["reading"], r["unit"]) for r in records}]
    print("units", len(records), "missing", missing)


if __name__ == "__main__":
    main()
