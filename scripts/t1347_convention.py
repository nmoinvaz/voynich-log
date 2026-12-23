"""The same recount under the reviewed conventions, written from scratch.

replay: T754's own seeds, one run of 200 draws each.
own: fresh seeds, REPS independent runs of 200 draws each.
"""
import argparse
import json
import math
import random
import re
from collections import Counter
from itertools import compress
from operator import add, eq
from pathlib import Path

UNIT = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
NATIVE = re.compile(r"@\d{3};|.")
LOCUS = re.compile(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&/!]?)([A-Z]\w?)>\s*(.*)")
PARA = re.compile(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)")
READINGS, LANGS, HOW = ("ZL", "GC2a"), "AB", ("original", "all")
HALVES = ("mi_z", "same_z")
BLOCKS, DRAWS, COPIES = 20, 200, 20
SEEDS = {"A": 20, "B": 1020}
FLOG = [0.0] + [n * math.log(n) for n in range(1, 40000)]


def render(raw, table):
    """One GC2a line with its native units written in EVA; markup kept."""
    m = LOCUS.match(raw)
    if not m:
        return raw
    out = []
    for piece in re.split(r"(<[^>]*>|[.,])", m[5]):
        if not piece or piece.startswith("<") or piece in ".,":
            out.append(piece)
            continue
        piece = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", piece)
        piece = re.sub(r"\{([^}]*)\}", r"\1", piece)
        out.append("".join(table.get(u, "?") for u in NATIVE.findall(piece) if not u.isspace()))
    return raw[:m.start(5)] + "".join(out)


def parse(lines, how, rng=None, readable="[a-z]+"):
    """{language: paragraphs} and counts. A paragraph is (page, [line of glyph tuples])."""
    language, counts = {}, Counter()
    paras = {"A": [], "B": []}
    for raw in lines:
        header = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if header:
            language[header[1]] = header[2]
            continue
        m = PARA.match(raw)
        if not m or m[1] not in language:
            continue
        lang, page = language[m[1]], m[1]
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", "\x01")
        start = "<%>" in text or m[3] == "@"
        text = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", text))
        pieces, marks = re.split("[.,\x01]", text), re.findall("[.,\x01]", text)
        doubtful = {i for i, s in enumerate(marks, 1) if s == ","}
        if how == "all":
            cuts = doubtful
        elif how == "random":
            eligible = [i for i, s in enumerate(marks, 1) if s != "\x01"]
            cuts = set(rng.sample(eligible, min(len(doubtful), len(eligible))))
        else:
            cuts = set()
        groups = []
        for i, piece in enumerate(pieces):
            glyphs = UNIT.findall(piece) if re.fullmatch(readable, piece) else [None]
            if i in cuts:
                groups[-1].extend(glyphs)
            else:
                groups.append(list(glyphs))
        words = [tuple(g) for g in groups if None not in g]
        counts[lang, "doubtful"] += marks.count(",")
        counts[lang, "joined"] += len(cuts)
        if not words:
            continue
        counts[lang, "lines"] += 1
        counts[lang, "words"] += len(words)
        counts[lang, "pairs"] += len(words) - 1
        have = paras[lang]
        if start or not have or have[-1][0] != page:
            have.append((page, []))
        have[-1][1].append(words)
    return paras, counts


class Table:
    """The adjacent pairs of some paragraphs, the second word of each to be permuted."""

    def __init__(self, paras, glyph_ids, by_place=True):
        first_word, strata = [], {}
        second, firsts, seconds = [], [], []
        word = 0
        for p, (_, lines) in enumerate(paras):
            for li, line in enumerate(lines):
                n = len(line)
                for k in range(n - 1):
                    j = k + 1
                    place = "last" if j == n - 1 else "second" if j == 1 else "mid"
                    strata.setdefault((p, li, place if by_place else ""), []).append(len(firsts))
                    firsts.append(word + k)
                    seconds.append(word + j)
                    first_word.append(glyph_ids.setdefault(line[k][-1], len(glyph_ids)) * 256)
                    second.append(glyph_ids.setdefault(line[j][0], len(glyph_ids)))
                word += n
        self.n = len(firsts)
        self.same = [g * 257 for g in range(len(glyph_ids))]
        self.a, self.b, self.x = firsts, seconds, first_word
        self.y = dict(zip(seconds, second))
        self.groups = [g for g in strata.values() if len(g) > 1]
        # pairs laid out stratum by stratum, for the sort-based permutation
        layout = [(s, i) for s, g in enumerate(strata.values()) for i in g]
        self.base = [s for s, _ in layout]
        self.la = [firsts[i] for _, i in layout]
        self.lb = [seconds[i] for _, i in layout]
        self.lx = [first_word[i] for _, i in layout]
        self.ly = [self.y[w] for w in self.lb]
        self.span = {}
        for at, s in enumerate(self.base):
            self.span.setdefault(s, []).append(at)

    def score(self, codes):
        c = Counter(codes)
        return sum(map(FLOG.__getitem__, c.values())), sum(c.get(k, 0) for k in self.same)

    def observed(self):
        return self.score(map(add, self.x, map(self.y.__getitem__, self.b)))

    def replay_draw(self, r):
        """Shuffle within strata, then swap away self pairs, in the reviewed call order."""
        a, nb = self.a, self.b[:]
        for g in self.groups:
            v = [self.b[i] for i in g]
            r.shuffle(v)
            for i, x in zip(g, v):
                nb[i] = x
            for i in g:
                if nb[i] == a[i]:
                    for _ in range(20):
                        j = r.choice(g)
                        if nb[j] != a[i] and nb[i] != a[j]:
                            nb[i], nb[j] = nb[j], nb[i]
                            break
        return self.score(map(add, self.x, map(self.y.__getitem__, nb)))

    def own_draw(self, r):
        """The same null drawn by sorting random keys within each stratum."""
        rnd = r.random
        keys = [s + rnd() for s in self.base]
        order = sorted(range(self.n), key=keys.__getitem__)
        nb = list(map(self.lb.__getitem__, order))
        ys = list(map(self.ly.__getitem__, order))
        a = self.la
        for i in compress(range(self.n), map(eq, nb, a)):
            if nb[i] != a[i]:
                continue
            g = self.span[self.base[i]]
            for _ in range(20):
                j = g[int(rnd() * len(g))]
                if nb[j] != a[i] and nb[i] != a[j]:
                    nb[i], nb[j] = nb[j], nb[i]
                    ys[i], ys[j] = ys[j], ys[i]
                    break
        return self.score(map(add, self.lx, ys))


def cell(table, rng, own):
    """(mi_z, same_z, same O/E) from DRAWS permutations."""
    observed = table.observed()
    draw = table.own_draw if own else table.replay_draw
    null = [draw(rng) for _ in range(DRAWS)]
    out = []
    for half in (0, 1):
        values = [d[half] for d in null]
        mean = sum(values) / DRAWS
        sd = math.sqrt(sum((v - mean) ** 2 for v in values) / DRAWS)
        out.append((observed[half] - mean) / sd)
    out.append(observed[1] / mean)
    return out


def jack_se(full, parts):
    mean = sum(parts) / len(parts)
    return math.sqrt((BLOCKS - 1) / BLOCKS * sum((x - mean) ** 2 for x in parts))


def one_run(sections, blocks, rep):
    """Every table value from one set of draws; rep None replays the reviewed seeds."""
    values = {}
    for reading in READINGS:
        got = {}
        for lang in LANGS:
            for how in HOW:
                out = []
                for drop in [None] + list(range(BLOCKS)):
                    paras = [u for u in sections[reading, how][lang] if drop is None or blocks[u[0]] != drop]
                    rng = random.Random(SEEDS[lang] if rep is None
                                        else f"t1347c|{reading}|{lang}|{how}|{rep}|{drop}")
                    out.append(cell(Table(paras, {}), rng, rep is not None))
                got[lang, how] = out
            values[f"{reading}.oe.{lang}.original"] = got[lang, "original"][0][2]
            values[f"{reading}.oe.{lang}.all"] = got[lang, "all"][0][2]
        for half, name in enumerate(HALVES):
            for section in ("P", "A", "B"):
                series = {how: [sum(got[l, how][i][half] for l in LANGS) / 2 if section == "P"
                                else got[section, how][i][half] for i in range(BLOCKS + 1)]
                          for how in HOW}
                o, j = series["original"], series["all"]
                key = f"{reading}.{section}.{name}"
                change = j[0] - o[0]
                se = jack_se(change, [y - x for x, y in zip(o[1:], j[1:])])
                values.update({key + ".as_read": o[0], key + ".joined": j[0], key + ".change": change,
                               key + ".se": se, key + ".ratio": change / se})
        print("run", "replay" if rep is None else rep, reading, "done", flush=True)
    return values


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=("replay", "own"))
    ap.add_argument("--data", type=Path, required=True)
    ap.add_argument("--table", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--reps", type=int, default=10)
    args = ap.parse_args()
    table = json.loads(args.table.read_text())["GC"]
    text = {"ZL": (args.data / "ZL3b-n.txt").read_text(encoding="utf-8").splitlines(),
            "GC2a": [render(raw, table) for raw in
                     (args.data / "GC2a-n.txt").read_text(encoding="utf-8").splitlines()]}
    sections, inventory = {}, {}
    for reading in READINGS:
        for how in HOW:
            sections[reading, how], counts = parse(text[reading], how)
            for lang in LANGS:
                for what in ("doubtful", "joined", "lines", "words", "pairs"):
                    inventory[f"{reading}.{how}.{lang}.{what}"] = counts[lang, what]
    pages = dict.fromkeys(u[0] for r in READINGS for l in LANGS for u in sections[r, "original"][l])
    blocks = {page: i % BLOCKS for i, page in enumerate(pages)}
    reps = [None] if args.mode == "replay" else range(args.reps)
    runs = [one_run(sections, blocks, rep) for rep in reps]
    copies = {}
    for reading in READINGS:
        for c in range(COPIES):
            own = args.mode == "own"
            join_rng = random.Random(f"t1347c|{reading}|join|{c}" if own else f"754|{reading}|{c}")
            paras, _ = parse(text[reading], "random", join_rng)
            z = [cell(Table(paras[l], {}), random.Random(f"t1347c|{reading}|{l}|copy|{c}" if own else SEEDS[l]), own)
                 for l in LANGS]
            for half, name in enumerate(HALVES):
                copies.setdefault(f"{reading}.random.{name}", []).append((z[0][half] + z[1][half]) / 2)
            print("copy", reading, c + 1, flush=True)
    args.out.write_text(json.dumps({"inventory": inventory, "runs": runs, "copies": copies},
                                   indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
