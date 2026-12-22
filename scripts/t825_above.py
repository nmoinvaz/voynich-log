"""T825. Do words directly above each other share the length tie? Plan: results/t825/plan.md.

Usage: t825_above.py IVTFF_DIR OUTDIR count|fixture|gate|score
A word's column is the number of glyphs before it on its line, counting one for each space.
"""
import json
import math
import re
import sys
from pathlib import Path
from random import Random

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t806_tie as t
import t817_spaces as spaces

SEED, RUNS, DRAWS, SIZING, ALPHA, BAR = 825, 200, 999, 200, .05, .025
NEAR, FAR = 2, 10  # glyph columns
CHECK_BAR = .06
RIGHT, WRONG = 160, 20  # gate bars out of RUNS
COLUMN, SIDE, WHOLE = .05, .097, .05  # planted sizes
KIND = re.compile(r"<f\w+\.\w+,[@+*=&~/!](P\w?)")


def stream(*parts):
    return np.random.default_rng(Random(" ".join(map(str, (SEED, *parts)))).getrandbits(64))


def read(lines, language):
    """Pages of one Currier language, each a list of paragraph-text lines."""
    pages, keep = {}, None
    for line in lines:
        if m := t.HEADER.match(line):
            keep = m[1] if dict(re.findall(r"\$(\w)=(\w)", m[2])).get("L") == language else None
        elif (m := t.LOCUS.match(line)) and m[1] == keep:
            if words := spaces.parse(m[2]):
                raw = re.sub(r"<!.*?>", "", m[2])
                pages.setdefault(keep, []).append(
                    {"words": [w[0] for w in words], "gap": "<->" in raw or "<~>" in raw,
                     "starts": "<%>" in raw, "ends": "<$>" in raw, "kind": KIND.match(line)[1]})
    return list(pages.values())


def load(ivtff, reading, language):
    return read((ivtff / t.FILES[reading]).read_bytes().decode("latin-1").splitlines(), language)


def within_one(a, b):
    """Whether two words differ by at most one glyph added, dropped or changed."""
    if len(a) > len(b):
        a, b = b, a
    if len(b) - len(a) > 1:
        return False
    i = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), len(a))
    return a[i + (len(a) == len(b)):] == b[i + 1:]


class Text:
    """Every written word of paragraph text in a slot, with its line, place and page."""

    def __init__(self, pages, bare=False):
        """`bare` takes each first glyph's mean length off the words; columns keep the real lengths."""
        self.lines, self.words = [], []
        page, line, length, readable, mid, cell, classes, cells = [], [], [], [], [], [], [], {}
        for p, rows in enumerate(pages):
            for n, row in enumerate(rows):
                size, first = len(row["words"]), len(self.words)
                above = len(self.lines) - 1 if n and not rows[n - 1]["ends"] and not row["starts"] else None
                self.lines.append({"page": p, "first": first, "size": size, "above": above,
                                   "gap": row["gap"], "kind": row["kind"]})
                for k, word in enumerate(row["words"]):
                    where = "first" if k == 0 else "last" if k == size - 1 else k
                    self.words.append(word)
                    page.append(p)
                    line.append(len(self.lines) - 1)
                    length.append(len(word))
                    readable.append(not any("?" in u for u in word))
                    mid.append(0 < k < size - 1)
                    classes.append(where)
                    cell.append(cells.setdefault((p, where), len(cells)))
        self.page, self.line, self.cell = map(np.array, (page, line, cell))
        self.length = np.array(length)
        self.readable = np.array(readable)
        self.mid = np.array(mid) & self.readable
        self.first = np.array([row["first"] for row in self.lines])[self.line]
        self.slots = np.flatnonzero(self.readable)  # the words that can change places

        value = self.length.astype(float)
        if bare:
            glyph = np.array([word[0] for word in self.words])
            for g in set(glyph[self.slots]):
                value[self.readable & (glyph == g)] -= value[self.readable & (glyph == g)].mean()
        total = np.bincount(self.page[self.slots], value[self.slots], minlength=len(pages))
        mean = total / np.maximum(np.bincount(self.page[self.slots], minlength=len(pages)), 1)
        of_class = {}
        for i in self.slots:
            of_class.setdefault(classes[i], []).append(value[i] - mean[self.page[i]])
        of_class = {where: np.mean(v) for where, v in of_class.items()}
        self.offset = mean[self.page] + np.array([of_class.get(where, 0.) for where in classes])
        self.value = value
        self.x = np.where(self.readable, value - self.offset, 0.)
        self.var = float(np.mean(self.x[self.mid] ** 2))

    def starts(self, length):
        """The column of every word."""
        wide = np.cumsum(length + 1) - (length + 1)
        return wide - wide[self.first]

    def shuffle(self, rng):
        """A source slot for every slot, exchanging readable words within page and position."""
        out = np.arange(len(self.words))
        cell = self.cell[self.slots]
        out[self.slots[np.argsort(cell + rng.random(len(cell)) * .999999)]] = \
            self.slots[np.argsort(cell, kind="stable")]
        return out

    def rotation(self, rng):
        """Each line's readable mid-line words moved a random nonzero number of places."""
        out = np.arange(len(self.words))
        for row in self.lines:
            places = [i for i in range(row["first"], row["first"] + row["size"]) if self.mid[i]]
            if len(places) > 1:
                out[places] = np.roll(places, rng.integers(1, len(places)))
        return out


class Pairs:
    """Each lower line with the line really above it and every line that could stand in for that."""

    def __init__(self, text, drop_near_copies=False):
        self.text = text
        mid = [[i for i in range(r["first"], r["first"] + r["size"]) if text.mid[i]] for r in text.lines]
        pool = {}
        for n, row in enumerate(text.lines):
            if not row["gap"]:
                pool.setdefault(row["page"], []).append(n)
        first, count, self.lower = [], [], []
        pair, lo, up, group, group_pair, group_lo = 0, [], [], [], [], []
        for n, row in enumerate(text.lines):
            above = row["above"]
            if above is None or row["gap"] or text.lines[above]["gap"] or not mid[n]:
                continue
            others = [m for m in pool[row["page"]] if m not in (n, above)]
            if not others:
                continue
            self.lower.append(n)
            first.append(pair)
            count.append(len(others))
            for m in (above, *others):
                for i in mid[n]:
                    found = [j for j in mid[m]
                             if not (drop_near_copies and within_one(text.words[i], text.words[j]))]
                    if not found:
                        continue
                    lo += [i] * len(found)
                    up += found
                    group += [len(group_lo)] * len(found)
                    group_pair.append(pair)
                    group_lo.append(i)
                pair += 1
        self.pairs = pair
        self.first, self.count = np.array(first), np.array(count)
        self.lo, self.up, self.group, self.group_pair, self.group_lo = map(
            np.array, (lo, up, group, group_pair, group_lo))

    def choices(self, rng, draws):
        """Pair numbers: row 0 the lines really above, then `draws` rows of stand-ins."""
        picked = self.first + 1 + (rng.random((draws, len(self.first))) * self.count).astype(int)
        return np.vstack([self.first, picked])

    def table(self, length=None, x=None, up_length=None, up_x=None):
        """Per pair: summed products with the near and the far words above, and the words used."""
        text = self.text
        length = text.length if length is None else length
        x = text.x if x is None else x
        up_length = length if up_length is None else up_length
        up_x = x if up_x is None else up_x
        gap = np.abs(text.starts(length)[self.lo] - text.starts(up_length)[self.up])
        y = up_x[self.up]
        groups = len(self.group_lo)
        sums = {}
        for name, mask in (("near", gap <= NEAR), ("far", gap >= FAR)):
            sums[name] = (np.bincount(self.group[mask], y[mask], groups),
                          np.bincount(self.group[mask], minlength=groups))
        used = (sums["near"][1] > 0) & (sums["far"][1] > 0)
        where = self.group_pair[used]
        out = [np.bincount(where, x[self.group_lo[used]] * s[used] / n[used], self.pairs)
               for s, n in (sums["near"], sums["far"])]
        return (*out, np.bincount(where, minlength=self.pairs), used)

    def excess(self, choice, var, table):
        """W (near minus far) and V (near alone) over the exchange, with one-sided p values."""
        near, far, n, _ = table
        words = n[choice].sum(1)
        out = {"words": int(words[0]), "lines": len(self.first)}
        for name, p, values in (("W", "p", near - far), ("V", "pV", near)):
            stat = values[choice].sum(1) / words / var
            out[name] = float(stat[0] - stat[1:].mean())
            out[p] = float((1 + np.sum(stat[1:] >= stat[0] - 1e-12)) / len(stat))
            out[name + " raw"] = float(stat[0])
        return out

    def whole(self, choice, x):
        """The excess tie between a mid-line word and any mid-line word of the line above."""
        where = self.group_pair[self.group]
        products = np.bincount(where, x[self.lo] * x[self.up], self.pairs)[choice].sum(1)
        stat = products / np.bincount(where, minlength=self.pairs)[choice].sum(1) / self.text.var
        return float(stat[0] - stat[1:].mean())


def call(got):
    if got["W"] >= BAR and got["p"] <= ALPHA:
        return "supported"
    if got["W"] < BAR and got["p"] > ALPHA:
        return "refuted"
    return "undecided"


class Neighbor:
    """The left-neighbor tie on the lower words used, against words exchanged within page and position."""

    def __init__(self, pairs, rng, draws):
        text = self.text = pairs.text
        used = pairs.table()[3]
        low = pairs.group_lo[used & np.isin(pairs.group_pair, pairs.first)]
        low = low[text.readable[low - 1]]
        self.low, self.left = low, low - 1
        self.null = np.array([self.product(text.x[text.shuffle(rng)]) for _ in range(draws)])

    def product(self, x):
        return np.mean(x[self.low] * x[self.left])

    def __call__(self, x):
        s = self.product(x)
        return {"words": len(self.low), "tie": float((s - self.null.mean()) / self.text.var),
                "p": float((1 + np.sum(self.null >= s - 1e-12)) / (1 + len(self.null)))}


def assign(text, score):
    """Within each cell, hand the words to the slots in the order of the score."""
    out = np.arange(len(text.words))
    slots = text.slots
    takers = slots[np.lexsort((score[slots], text.cell[slots]))]
    out[takers] = slots[np.lexsort((text.x[slots], text.cell[slots]))]
    return out


def plant_side(text, weight, rng):
    """Words re-ordered within their cells so that neighbors in the running text are alike."""
    e = rng.standard_normal(len(text.words) + 1)
    score = np.sqrt(weight) * (e[:-1] + e[1:]) / np.sqrt(2)
    return assign(text, score + np.sqrt(1 - weight) * rng.standard_normal(len(text.words)))


def plant_line(text, weight, rng):
    """Words re-ordered within their cells so that a line and the line above share a level."""
    e = rng.standard_normal(len(text.lines) + 1)
    score = np.sqrt(weight) * ((e[:-1] + e[1:]) / np.sqrt(2))[text.line]
    return assign(text, score + np.sqrt(1 - weight) * rng.standard_normal(len(text.words)))


def plant_column(text, weight, rng):
    """Words dealt top to bottom, each mid-line word leaning to the words placed just above it."""
    x = text.x.tolist()
    pools = {}
    for i in text.slots[np.argsort(text.x[text.slots], kind="stable")].tolist():
        pools.setdefault(int(text.cell[i]), []).append(i)
    noise = rng.standard_normal(len(text.words)).tolist()
    out = list(range(len(text.words)))
    mid, readable, cell, length = (a.tolist() for a in (text.mid, text.readable, text.cell, text.length))
    keep, lean = math.sqrt(1 - weight), math.sqrt(weight) / math.sqrt(text.var)
    placed = []  # per line, the (column, x) of its mid-line words
    for row in text.lines:
        above = None if row["above"] is None or row["gap"] or text.lines[row["above"]]["gap"] else placed[row["above"]]
        column, here = 0, []
        for i in range(row["first"], row["first"] + row["size"]):
            if readable[i]:
                z = noise[i]
                if above and mid[i]:
                    near = [v for c, v in above if abs(c - column) <= NEAR]
                    if near:
                        z = lean * sum(near) / len(near) + keep * z
                pool = pools[cell[i]]
                out[i] = pool.pop(min(int(len(pool) * .5 * (1 + math.erf(z / math.sqrt(2)))), len(pool) - 1))
                if mid[i]:
                    here.append((column, x[out[i]]))
            column += length[out[i]] + 1
        placed.append(here)
    return np.array(out)


PLANTS = {"column": plant_column, "side": plant_side, "whole line": plant_line}


class Gate:
    def __init__(self, text):
        self.text, self.pairs = text, Pairs(text)
        self.neighbor = Neighbor(self.pairs, stream("neighbor null"), DRAWS)
        self.choice = self.pairs.choices(stream("exchange"), DRAWS)

    def moved(self, arm, weight, rng):
        """One run's lower length and x, and the upper ones where they differ."""
        text = self.text
        if arm == "rotated":
            source = text.rotation(rng)
            up = text.length[source]
            return text.length, text.x, up, np.where(text.readable, text.value[source] - text.offset, 0.)
        source = text.shuffle(rng)
        if arm in PLANTS:
            # exchange first, so that nothing real is left before the plant
            mixed = Moved(text, source)
            source = source[PLANTS[arm](mixed, weight, rng)]
        return text.length[source], text.x[source], None, None

    def size(self, arm, x_and_table):
        """The quantity each plant is calibrated on."""
        length, x, table = x_and_table
        if arm == "column":
            return self.pairs.excess(self.choice[:1 + SIZING], self.text.var, table)["W"]
        if arm == "side":
            return self.neighbor(x)["tie"]
        return self.pairs.whole(self.choice[:1 + SIZING], x)

    def calibrate(self, arm, target):
        low, high = 0., 1.
        for _ in range(12):
            mid, rng = (low + high) / 2, stream("pilot", arm)
            got = []
            for _ in range(20):
                length, x, _, _ = self.moved(arm, mid, rng)
                got.append(self.size(arm, (length, x, self.pairs.table(length, x) if arm == "column" else None)))
            low, high = (mid, high) if np.mean(got) < target else (low, mid)
        t.check(.001 < mid < .999, f"the {arm} plant cannot reach {target}")
        return mid

    def arm(self, name, weight):
        rng, got, sizes = stream("gate", name), [], []
        for _ in range(RUNS):
            length, x, up_length, up_x = self.moved(name, weight, rng)
            table = self.pairs.table(length, x, up_length, up_x)
            got.append(self.pairs.excess(self.choice, self.text.var, table))
            if name in PLANTS:
                sizes.append(self.size(name, (length, x, table)))
        calls = [call(g) for g in got]
        out = {"W": float(np.mean([g["W"] for g in got])), "V": float(np.mean([g["V"] for g in got])),
               "words": float(np.mean([g["words"] for g in got])),
               **{c: calls.count(c) for c in ("supported", "refuted", "undecided")}}
        if name in PLANTS:
            out |= {"weight": weight, "planted size": float(np.mean(sizes))}
        return out


class Moved:
    """A text whose words have changed places; columns and cells stay those of the places."""

    def __init__(self, text, source):
        self.__dict__.update(text.__dict__)
        self.length, self.x = text.length[source], text.x[source]


ARMS = {"column": COLUMN, "nothing": None, "side": SIDE, "whole line": WHOLE, "rotated": None}


def gate(ivtff, out):
    tool = Gate(Text(load(ivtff, "ZL", "B")))
    result = {"runs": RUNS, "bar": BAR, "arms": {}}
    for name, target in ARMS.items():
        weight = None if target is None else tool.calibrate(name, target)
        result["arms"][name] = tool.arm(name, weight)
        print(name, result["arms"][name], flush=True)
    result["pass"] = all(arm["supported"] >= RIGHT if name == "column" else arm["supported"] <= WRONG
                         for name, arm in result["arms"].items())
    print("pass", result["pass"])
    t.save(out, "gate", result)


def measure(text, label, drop=False):
    pairs = Pairs(text, drop)
    return pairs.excess(pairs.choices(stream("exchange", label), DRAWS), text.var, pairs.table())


def score(ivtff, out):
    path = out / "gate.json"
    t.check(path.exists() and json.loads(path.read_text())["pass"], "the gate has not passed")
    zl = load(ivtff, "ZL", "B")
    main = measure(Text(zl), "ZL B")
    neighbor = Neighbor(Pairs(Text(zl)), stream("neighbor", "ZL B"), DRAWS)(Text(zl).x)
    checked = neighbor["tie"] >= CHECK_BAR and neighbor["p"] <= ALPHA
    result = {"ZL B": main, "code check": {**neighbor, "pass": checked},
              "beside": {"IT2a B": measure(Text(load(ivtff, "IT", "B")), "IT B"),
                         "ZL A": measure(Text(load(ivtff, "ZL", "A")), "ZL A"),
                         "ZL B, first glyph removed": measure(Text(zl, bare=True), "bare"),
                         "ZL B, pairs within one edit dropped": measure(Text(zl), "one edit", drop=True)},
              "verdict": call(main) if checked else "no verdict: the code check failed"}
    print(json.dumps(result, indent=1))
    t.save(out, "score", result)


def counts(ivtff, out):
    result = {}
    for reading in t.FILES:
        for language in "BA":
            pages = load(ivtff, reading, language)
            text = Text(pages)
            pairs = Pairs(text)
            used = pairs.table()[3]
            true = used & np.isin(pairs.group_pair, pairs.first)
            odd = [i for i in pairs.group_lo[true] for n in [text.line[i]]
                   if {text.lines[n]["kind"], text.lines[text.lines[n]["above"]]["kind"]} & {"Pc", "Pr", "Pt"}]
            result[f"{reading} {language}"] = {
                "pages": len(pages), "paragraph lines": len(text.lines),
                "lines with a drawing gap": sum(r["gap"] for r in text.lines),
                "lower lines": len(pairs.lower), "stand-in lines per lower line": float(pairs.count.mean()),
                "lower words": int(true.sum()), "of them on centered, right or title lines": len(odd)}
    print(json.dumps(result, indent=1))
    t.save(out, "counts", result)


def fixture(ivtff, out):
    page = ["<f1r>  <! $L=B>",
            "<f1r.1,@P0>  <%>aa.bbb.cc.ddddddddddd.ee.ff",
            "<f1r.2,+P0>  aaaa.b.cccccc.d.ee<$>",
            "<f1r.3,+P0>  <%>x.y.z<$>",
            "<f1r.4,+P0>  <%>aa.b<->b.cc",
            "<f1r.5,+P0>  cc.dd.ee<$>"]
    text = Text(read(page, "B"))
    pairs = Pairs(text)
    t.check([text.lines[n]["above"] for n in pairs.lower] == [0], f"lower lines {pairs.lower}")
    t.check(pairs.count.tolist() == [2], f"stand-ins {pairs.count}")
    gap = np.abs(text.starts(text.length)[pairs.lo] - text.starts(text.length)[pairs.up])
    seen = {}
    for i, j, g, group in zip(pairs.lo, pairs.up, gap, pairs.group):
        if pairs.group_pair[group] == 0:
            near, far = seen.setdefault("".join(text.words[i]), ([], []))
            if g <= NEAR or g >= FAR:
                (near if g <= NEAR else far).append("".join(text.words[j]))
    want = {"b": (["bbb", "cc"], ["ee"]), "cccccc": (["cc"], ["ee"]), "d": ([], ["bbb"])}
    t.check(seen == want, f"near and far {seen}")
    t.check(pairs.table()[2][0] == 2, "words used under the true pair")
    t.check([within_one(tuple(a), tuple(b)) for a, b in
             (("abc", "abc"), ("abc", "abd"), ("abc", "ac"), ("abc", "bca"), ("a", "abc"))]
            == [True, True, True, False, False], "one edit")

    made = Text(read(t.made_up(Random(SEED), 80, 24, False), "B"))
    pairs = Pairs(made)
    choice = pairs.choices(stream("fixture exchange"), DRAWS)
    result = {}
    for name in ("column", "whole line", "side"):
        rng = stream("fixture", name)
        source = PLANTS[name](made, .8, rng)
        t.check(np.array_equal(np.sort(source), np.arange(len(source))), f"{name}: a word was lost or doubled")
        t.check(np.array_equal(made.cell[source], made.cell), f"{name}: a word left its cell")
        got = pairs.excess(choice, made.var, pairs.table(made.length[source], made.x[source]))
        result[name] = {"W": got["W"], "V": got["V"], "whole": pairs.whole(choice, made.x[source])}
    t.check(result["column"]["W"] > .1, f"column plant {result}")
    t.check(result["whole line"]["V"] > .1 and abs(result["whole line"]["W"]) < .03, f"line plant {result}")
    t.check(abs(result["side"]["W"]) < .03 and abs(result["side"]["V"]) < .03, f"side plant {result}")

    source = made.rotation(stream("fixture rotation"))
    t.check(np.array_equal(made.line[source], made.line), "a rotated word left its line")
    t.check(np.array_equal(source[~made.mid], np.flatnonzero(~made.mid)), "an edge word moved")
    t.check((source[made.mid] != np.flatnonzero(made.mid)).all(), "a mid-line word stayed")
    got = [call({"W": W, "p": p}) for W, p in ((.03, .01), (.01, .3), (.01, .01), (.03, .2))]
    t.check(got == ["supported", "refuted", "undecided", "undecided"], f"calls {got}")
    t.save(out, "fixture", result)
    print("fixture pass", result)


def main():
    t.check(len(sys.argv) == 4 and sys.argv[3] in ("count", "fixture", "gate", "score"), __doc__)
    ivtff, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    {"count": counts, "fixture": fixture, "gate": gate, "score": score}[sys.argv[3]](ivtff, out)


if __name__ == "__main__":
    main()
