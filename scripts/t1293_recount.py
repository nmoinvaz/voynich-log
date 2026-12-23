#!/usr/bin/env python3
"""Recount the power of the seven opening pairs under planted excesses (T1293)."""
import bisect
import functools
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
FILES = {"ZL3b": "ZL3b-n.txt", "IT2a": "IT2a-n.txt", "GC2a": "GC2a-n.txt"}
NULLS = 10000
TRIALS = 200


# ---------------------------------------------------------------- reading the files

PAGE = r"f\d+[rv]\d?"
GC_TABLE = ROOT / "results/t442/t442b_tables.json"
UNIT = re.compile(r"@\d{3};|.")
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
ALT = re.compile(r"\[([^:\]]*)(:[^\]]*)?\]")


@functools.lru_cache(None)
def gc_table():
    return json.loads(GC_TABLE.read_text())["GC"]


def render(text):
    """A GC2a locus text with its v101 units replaced by EVA."""
    out = []
    for piece in re.split(r"(<[^>]*>|[.,])", text):
        if not piece or piece.startswith("<") or piece in ".,":
            out.append(piece)
            continue
        piece = re.sub(r"\{([^}]*)\}", r"\1", ALT.sub(r"\1", piece))
        out.append("".join(gc_table().get(u, "?") for u in UNIT.findall(piece) if not u.isspace()))
    return "".join(out)


@functools.lru_cache(None)
def raw_lines(reading):
    with open(DATA / FILES[reading], encoding="utf-8") as f:
        return f.read().split("\n")


@functools.lru_cache(None)
def headers(reading):
    out = {}
    for raw in raw_lines(reading):
        h = re.match(rf"<({PAGE})>\s*<!(.*)>", raw)
        if h:
            out[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2]))
    return out


def loci(reading):
    """Every locus of the f-numbered pages: (page, number, marker, type, text)."""
    for raw in raw_lines(reading):
        m = re.match(rf"<({PAGE})\.(\d+[a-z]?),([@+*=~&]?)([A-Z]\w?)>\s*(.*)", raw)
        if m:
            text = render(m[5]) if reading == "GC2a" else m[5]
            yield m[1], m[2], m[3], m[4], text


def split_words(text, gap="."):
    t = ALT.sub(r"\1", text).replace("<->", gap)
    t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
    return t.split(".")


def readable(word):
    return re.fullmatch(r"[a-z]+", word) is not None


@functools.lru_cache(None)
def lines(reading):
    """Paragraph-text lines with at least one readable word."""
    out = []
    language = {}
    for raw in raw_lines(reading):
        h = re.match(rf"<({PAGE})>\s.*\$L=([AB])", raw)
        if h:
            language[h[1]] = h[2]
    for page, number, marker, kind, text in loci(reading):
        if not kind.startswith("P") or not number.isdigit():
            continue
        words_, gaps, gap = [], [], False
        for token in split_words(text, ".GAP."):
            if token == "GAP":
                gap = True
            elif readable(token):
                gaps.append(gap and bool(words_))
                words_.append(token)
                gap = False
        if words_:
            out.append({"page": page, "number": number, "language": language.get(page), "words": words_,
                        "gaps": gaps, "start": "<%>" in text or marker == "@", "end": "<$>" in text,
                        "cls": cls(words_[0]), "tilde": "<~>" in text})
    return out


def glyphs(word):
    return GLYPH.findall(word)


def cls(word):
    g = glyphs(word)[0]
    return CODE[g] if g in ("y", "o", "d", "s", "q", "ch", "sh") else CODE["-"]


@functools.lru_cache(None)
def paragraphs(reading):
    """Paragraphs of language A, then of language B; a new one at a start mark or a new page."""
    out = []
    for language in "AB":
        current = None
        for line in lines(reading):
            if line["language"] != language:
                continue
            if line["start"] or current is None or current["page"] != line["page"]:
                current = {"page": line["page"], "language": language, "lines": []}
                out.append(current)
            current["lines"].append(line)
    return out


ZL_META = {}


def zl_meta(page):
    if not ZL_META:
        for raw in raw_lines("ZL3b"):
            m = re.match(r"<(f\w+)>\s+<!(.*)>", raw)
            if m:
                ZL_META[m[1]] = dict(re.findall(r"\$(\w)=([^\s>]+)", m[2]))
    return ZL_META[page]


def meta(reading, page):
    return headers(reading).get(page, {})


# ---------------------------------------------------------------- nulls and plants

class Exchange:
    """Lower openings exchanged among the pairs of one stratum."""

    def __init__(self, pairs):
        groups = defaultdict(list)
        for stratum, up, low in pairs:
            groups[stratum].append((up, low))
        self.strata = [([u * K for u, _ in g], [l for _, l in g]) for _, g in sorted(groups.items(), key=repr)]
        self.n = len(pairs)
        self.observed = sum(T[u * K + l] for _, u, l in pairs)
        expected = [0.0] * len(SEVEN)
        for up, low in self.strata:
            for i, (a, b) in enumerate(SEVEN):
                expected[i] += up.count(CODE[a] * K) * low.count(CODE[b]) / len(low)
        self.E = sum(expected)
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
    if callable(goal):
        goal = goal(total)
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


def measure(name, unit, level, read, extra=None):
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
    if extra:
        goal = f"+{extra}"
    results = [plant(unit, (lambda t: t + extra) if extra else goal, rng) for _ in range(20)]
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

def neighbours(reading):
    """Consecutive lines on one page, the upper not ending and the lower not starting a paragraph.

    Only pages with a Currier language count.
    """
    seq = [line for line in lines(reading) if line["language"]]
    for index in range(1, len(seq)):
        a, b = seq[index - 1], seq[index]
        if a["page"] == b["page"] and not b["start"] and not a["end"]:
            yield index, a, b


def split_at(line):
    return next((k for k, gap in enumerate(line["gaps"]) if gap), None)


def poststem(reading):
    for _, a, b in neighbours(reading):
        ga, gb = split_at(a), split_at(b)
        if ga is not None and gb is not None:
            yield a, b, ga, gb


def offsets(words_):
    out, x = [], 0
    for w in words_:
        out.append(x)
        x += len(glyphs(w)) + 1
    return out, x - 1


def cover(off, at):
    k = 0
    while k + 1 < len(off) and off[k + 1] <= at:
        k += 1
    return k


def t662_units(reading):
    pages = {name: [] for name in headers(reading)}
    for line in lines(reading):
        pages[line["page"]].append(line)
    pairs = {"facing": [], "turned": []}
    names = list(pages)
    for a, b in zip(names, names[1:]):
        if re.search(r"\d$", a) or re.search(r"\d$", b) or not pages[a] or not pages[b]:
            continue
        leaf, leaf2 = int(re.match(r"f(\d+)", a)[1]), int(re.match(r"f(\d+)", b)[1])
        pair = (0, pages[a][-1]["cls"], pages[b][0]["cls"])
        if a[-1] == "v" and b[-1] == "r" and leaf2 > leaf:
            pairs["facing"].append(pair)
        elif a[-1] == "r" and b[-1] == "v" and leaf2 == leaf:
            pairs["turned"].append(pair)
    for key, rows in pairs.items():
        yield ("F743", reading, key), Exchange(rows), .01


def shuffle_unit(reading, keep):
    return Shuffle([[l["cls"] for l in p["lines"]] for p in paragraphs(reading) if keep(p["page"])])


def t668_units(reading):
    hand = lambda page: meta(reading, page).get("H")
    for h in ("1", "2", "3", "5"):
        yield ("F760", reading, h), shuffle_unit(reading, lambda p: hand(p) == h), .01
    yield ("F760", reading, "A-1"), shuffle_unit(
        reading, lambda p: meta(reading, p).get("L") == "A" and hand(p) not in (None, "1")), .01
    if reading == "ZL3b":
        yield ("F760", "ZL3b_davis", "2"), shuffle_unit(reading, lambda p: hand(p) == "2" and p != "f85r2"), .01


def t701_units(reading):
    hand = lambda page: meta(reading, page).get("H")
    section = lambda page: zl_meta(page).get("I")
    groups = {f"{h} / {s}": (lambda p, h=h, s=s: hand(p) == h and section(p) == s)
              for h, s in (("1", "H"), ("1", "P"), ("2", "B"), ("2", "H"), ("3", "S"))}
    for s in "HT":
        groups[f"* / {s}"] = lambda p, s=s: hand(p) is not None and section(p) == s
    groups["2+3 / H-B"] = lambda p: (section(p) == "H" and meta(reading, p).get("L") == "B"
                                    and hand(p) in ("2", "3"))
    for key, keep in groups.items():
        yield ("F780", reading, key), shuffle_unit(reading, keep), .01


def stratum(reading, paragraph):
    return paragraph["language"], meta(reading, paragraph["page"]).get("I")


def t705_units(reading):
    paras = paragraphs(reading)
    rows = [(stratum(reading, q), p["lines"][-1]["cls"], q["lines"][0]["cls"])
            for p, q in zip(paras, paras[1:]) if p["page"] == q["page"] and p["language"] == q["language"]]
    yield ("F788", reading, "cross-break"), Exchange(rows), .05


def t707_units(reading):
    rows = defaultdict(list)
    for para in paragraphs(reading):
        seq = para["lines"]
        for i in range(1, len(seq)):
            position = ("1→2", "2→3")[i - 1] if i < 3 else "Last" if i == len(seq) - 1 else "Middle"
            rows[position].append((stratum(reading, para), seq[i - 1]["cls"], seq[i]["cls"]))
    for position in ("1→2", "2→3", "Middle", "Last"):
        yield ("F795", reading, position), Exchange(rows[position]), .05


def t708_units(reading):
    rows = []
    for index, a, b in neighbours(reading):
        if any(a["gaps"]) or any(b["gaps"]):
            continue
        over, _ = offsets(a["words"])
        under, length = offsets(b["words"])
        for k in range(1, len(b["words"])):
            above = a["words"][cover(over, under[k])]
            key = (b["page"], min(4, 5 * under[k] // max(length, 1)), index % 2)
            rows.append((key, cls(above), cls(b["words"][k])))
    yield ("F796", reading, "mid-line words"), Exchange(rows), .05


def t712_units(reading):
    for h, quires in (("1", "ABCDFG"), ("2", "MN"), ("3", "T")):
        for q in quires:
            keep = lambda p, h=h, q=q: (meta(reading, p).get("H") == h and zl_meta(p).get("Q") == q
                                        and (h != "1" or zl_meta(p).get("I") == "H"))
            yield ("F800", reading, f"{h} / {q}"), shuffle_unit(reading, keep), .05


def stem_units(reading):
    post, last, opener, own = [], [], [], []
    for a, b, ga, gb in poststem(reading):
        page = b["page"]
        up, low = cls(a["words"][ga]), cls(b["words"][gb])
        post.append((page, up, low))
        last.append((page, up, cls(b["words"][gb - 1])))
        opener.append((page, a["cls"], low))
        own.append((page, b["cls"], low))
    yield ("F811", reading, "post-stem"), Exchange(post), .05
    yield ("F811", reading, "last word before stem"), Exchange(last), .05
    yield ("F814", reading, "(i) post-stem above"), Exchange(post), .05
    yield ("F814", reading, "(ii) line n opener"), Exchange(opener), .05
    yield ("F814", reading, "(iii) own line opener"), Exchange(own), .05


def first_class(text):
    tokens = [t for t in split_words(text) if t]
    return cls(tokens[0]) if tokens and readable(tokens[0]) else None


def t726_units(reading):
    chain, under = [], []
    previous = line = page_now = None
    for page, _, _, kind, text in loci(reading):
        if page != page_now:
            previous = line = None
            page_now = page
        got = first_class(text)
        if kind[0] == "P":
            line = got
        if kind[0] != "L" or got is None:
            previous = None
            continue
        if previous and previous[0] == kind:
            chain.append((page, previous[1], got))
        previous = (kind, got)
        if line is not None:
            under.append((page, line, got))
    yield ("F821", reading, "label pairs"), Exchange(chain), .05
    yield ("F821", reading, "label under line"), Exchange(under), .05


def t737_units(reading):
    rows = []
    previous = page_now = None
    for page, _, _, kind, text in loci(reading):
        if page != page_now:
            previous = None
            page_now = page
        if kind[0] not in "RC":
            continue
        got = first_class(text)
        if got is not None and previous is not None:
            rows.append((page, previous, got))
        previous = got
    yield ("F825", reading, "ring pairs"), Exchange(rows), .05


def t730_units(reading):
    above, opener = [], []
    for _, a, b in neighbours(reading):
        gb = split_at(b)
        if any(a["gaps"]) or gb is None:
            continue
        over, _ = offsets(a["words"])
        under, _ = offsets(b["words"])
        word = a["words"][cover(over, under[gb])]
        above.append((b["page"], cls(word), cls(b["words"][gb])))
        opener.append((b["page"], a["cls"], cls(b["words"][gb])))
    yield ("F840", reading, "(i) word above"), Exchange(above), .05
    yield ("F840", reading, "(ii) line n opener"), Exchange(opener), .05


@functools.lru_cache(None)
def tokens(reading):
    """Every token of each paragraph locus, readable or not."""
    out = {}
    with_table = reading == "GC2a"
    for raw in raw_lines(reading):
        m = re.match(rf"<({PAGE})\.(\d+),([@+*=~&/!]?)(P\w?)>\s*(.*)", raw)
        if not m:
            continue
        t = re.sub(r"<!.*?>|<@[^>]*>", "", ALT.sub(r"\1", m[5]))
        t = re.sub(r"\{([^}]*)\}", r"\1", t).replace("<%>", "").replace("<$>", "")
        t = re.sub(r"<[^>]*>", "", t.replace("<->", ".").replace("<~>", "."))
        found = [UNIT.findall("".join(x.split())) for x in re.split(r"[.,]", t)]
        out[m[1], m[2]] = ["".join(gc_table().get(u, "?") for u in x) if with_table else "".join(x)
                           for x in found if x]
    return out


def zl_positions():
    """For each ZL3b line: token count and the token index of each readable word."""
    out = {}
    for raw in raw_lines("ZL3b"):
        m = re.match(rf"<({PAGE})\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m:
            continue
        index, position = [], 0
        for token in split_words(m[4], ".GAP."):
            if token == "GAP":
                continue
            if readable(token):
                index.append(position)
                position += 1
            elif token.strip():
                position += 1
        out[m[1], m[2]] = (position, index)
    return out


def t732_units():
    positions = zl_positions()
    mapped = defaultdict(list)
    for a, b, ga, gb in poststem("ZL3b"):
        ka, kb = (a["page"], a["number"]), (b["page"], b["number"])
        found = {}
        for reading in FILES:
            other = tokens(reading)
            if a["tilde"] or b["tilde"] or ka not in other or kb not in other:
                continue
            if len(other[ka]) != positions[ka][0] or len(other[kb]) != positions[kb][0]:
                continue
            ia, ib = positions[ka][1][ga], positions[kb][1][gb]
            if ia >= len(other[ka]) or ib >= len(other[kb]):
                continue
            wa, wb = other[ka][ia], other[kb][ib]
            if readable(wa) and readable(wb):
                found[reading] = (b["page"], cls(wa), cls(wb))
        if "ZL3b" in found and "GC2a" in found:
            mapped["ZL3b"].append(found["ZL3b"])
            mapped["GC2a"].append(found["GC2a"])
            if "IT2a" in found:
                mapped["IT2a"].append(found["IT2a"])
    yield ("F822", "ZL3b", "on M"), Exchange(mapped["ZL3b"]), .05
    yield ("F822", "GC2a", "on M"), Exchange(mapped["GC2a"]), .05
    yield ("F822", "IT2a", "on M3"), Exchange(mapped["IT2a"]), .05


def t736_units(reading):
    groups = defaultdict(list)
    for a, b, ga, gb in poststem(reading):
        page = b["page"]
        row = (page, cls(a["words"][ga]), cls(b["words"][gb]))
        for family, value in (("hand", meta(reading, page).get("H")), ("section", zl_meta(page).get("I")),
                              ("currier", meta(reading, page).get("L"))):
            if value:
                groups[f"{family} / {value}"].append(row)
    for key, rows in groups.items():
        if len(rows) >= 20:
            yield ("F824", reading, key), Exchange(rows), .05


def units():
    for reading in ("ZL3b", "IT2a", "GC2a"):
        yield from t662_units(reading)
        yield from t707_units(reading)
        if reading == "GC2a":
            continue
        for maker in (t668_units, t701_units, t705_units, t712_units, stem_units, t726_units,
                      t737_units, t730_units, t736_units):
            yield from maker(reading)
    yield from t708_units("ZL3b")
    yield from t732_units()


def logged_extra():
    """T662's fixed gate added its own number of hits to each copy."""
    extra = {}
    for line in (ROOT / "results/t743/units.md").read_text().splitlines():
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) == 13 and cells[7].startswith("+"):
            extra[cells[0], cells[2], cells[3]] = int(cells[7])
    return extra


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
    extra = logged_extra()
    records = []
    for key, unit, level in units():
        if key not in sides or (only and key[0] not in only):
            continue
        record = {"finding": key[0], "reading": key[1], "unit": key[2], "level": level,
                  "side": sides[key]}
        record.update(measure(" ".join(key), unit, level, sides[key] != "not read", extra.get(key)))
        records.append(record)
        print(*key, record["n"], round(record["E"], 2), record["detected"], flush=True)
    (OUT / out_name).write_text(json.dumps(records, indent=1, ensure_ascii=False) + "\n")
    missing = [k for k in sides if not only and k not in {(r["finding"], r["reading"], r["unit"]) for r in records}]
    print("units", len(records), "missing", missing)


if __name__ == "__main__":
    main()
