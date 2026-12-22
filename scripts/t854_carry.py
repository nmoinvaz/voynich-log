"""T854. Do e runs carry over from a word to the words just after it? Plan: results/t854/plan.md.

Usage: t854_carry.py IVTFF_DIR OUTDIR fixture|power|gate|placebo|score
Word order is shuffled within each page; every word keeps its runs.
"""
import hashlib
import json
import re
import sys
from itertools import groupby
from math import comb
from multiprocessing import Pool
from pathlib import Path
from random import Random

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t806_tie as t

DRAWS, ALPHA, LOOSE, FLOOR = 999, .005, .05, .015
CARRY, HABIT, PLAIN, PLANTS, POWER = .15, .7, 200, 20, 100
NAMES = sorted(t.FILES)
WORKERS = 3  # with the parent, four processes
COUNTS = {"ZL": (13460, 30814), "IT": (13450, 31257)}  # filed e runs and near pairs
NEAR, MARK = (2, 8), "E*"
STATE = {}


def stream(label):
    return np.random.default_rng(Random(f"854:{label}").getrandbits(64))


def read(lines):
    """Pages in file order: (language, words), each word with its paragraph's number on the page."""
    pages, language = {}, None
    for line in lines:
        if m := t.HEADER.match(line):
            language = dict(re.findall(r"\$(\w)=(\w)", m[2])).get("L")
        elif m := t.LOCUS.match(line):
            if words := [w for w, _ in t.parse(m[2])]:
                page = pages.setdefault(m[1], (language, []))[1]
                paragraph = (page[-1][1] if page else 0) + ("<%>" in m[2])
                page += [(w, paragraph) for w in words]
    return list(pages.values())


def collapse(word, glyph):
    """The word with each run of the glyph written as one mark, and the lengths of those runs."""
    frame, sizes = [], []
    for unit, run in groupby(word):
        n = len(list(run))
        if unit == glyph:
            frame.append(MARK)
            sizes.append(n)
        else:
            frame += [unit] * n
    return tuple(frame), sizes


def distance(a, b):
    row = list(range(len(b) + 1))
    for n, u in enumerate(a, 1):
        last, row[0] = row[0], n
        for k, v in enumerate(b, 1):
            last, row[k] = row[k], min(row[k] + 1, row[k - 1] + 1, last + (u != v))
    return row[-1]


class Text:
    """Every run of one glyph in one reading, and the pairs of runs that may be compared."""

    def __init__(self, pages, glyph="e"):
        page, word, place, frames, marks, lengths, paragraph = [], [], [], [], [], [], []
        here = []  # per page: its runs as (run, place, frame word)
        known = {}
        for p, (_, words) in enumerate(pages):
            rows = []
            for k, (w, para) in enumerate(words):
                if not any("?" in u for u in w):
                    frame, sizes = collapse(w, glyph)
                    for s, n in enumerate(sizes):
                        rows.append((len(marks), k, frame))
                        page.append(p)
                        word.append(len(paragraph))
                        place.append(k)
                        frames.append((frame, s))
                        marks.append(int(n > 1))
                paragraph.append(para)
            here.append(rows)
            lengths.append(len(words))
        number = {f: i for i, f in enumerate(sorted(set(frames)))}
        self.frame = np.array([number[f] for f in frames])
        self.mark, self.page, self.word, self.place = map(np.array, (marks, page, word, place))
        self.language = [language for language, _ in pages]
        self.paragraph, self.lengths = np.array(paragraph), np.array(lengths)
        self.pages = np.repeat(np.arange(len(pages)), self.lengths)  # per word
        self.places = np.arange(len(self.pages)) - (np.cumsum(self.lengths) - self.lengths)[self.pages]
        self.order = np.argsort(self.frame, kind="stable")
        self.mean = np.bincount(self.frame, self.mark) / np.bincount(self.frame)

        def differ(f, g):
            if (f, g) not in known:
                known[f, g] = distance(f, g) >= 3
            return known[f, g]

        same, across, prior = [], [], np.full(len(marks), -1)
        for p, rows in enumerate(here):
            for x, (i, k, f) in enumerate(rows):
                for j, kj, g in rows[:x]:
                    if k != kj and differ(f, g):
                        same.append((i, j))
                        if NEAR[0] <= k - kj <= NEAR[1]:
                            prior[i] = j
                if p + 1 < len(here):
                    across += [(i, j) for j, _, g in here[p + 1] if differ(f, g)]
        self.same = np.array(same, np.int32).reshape(-1, 2).T  # later run, earlier run
        self.across = np.array(across, np.int32).reshape(-1, 2).T  # run, run on the next page
        self.prior = prior

    def residual(self, mark):
        return mark - self.mean[self.frame]

    def sets(self, rng, windows, draws=DRAWS):
        """Per window, the pairs inside it in the text as written and in each shuffle of word order.

        A window is (first lag, last lag, "same" or "other" paragraph or None, "same" or "next" page).
        """
        out = [[] for _ in windows]
        for draw in range(draws + 1):
            place = self.places
            if draw:
                order = np.argsort(self.pages + rng.random(len(self.pages)) * .999999)
                place = np.empty_like(self.places)
                place[order] = self.places
            for got, (lo, hi, paragraph, where) in zip(out, windows):
                i, j = self.same if where == "same" else self.across
                a, b = place[self.word[i]], place[self.word[j]]
                lag = np.abs(a - b) if where == "same" else a - b
                keep = np.flatnonzero((lag >= lo) & (lag <= hi))
                if paragraph:
                    start = self.word[i] - self.place[i]
                    alike = self.paragraph[start[keep] + a[keep]] == self.paragraph[start[keep] + b[keep]]
                    keep = keep[alike if paragraph == "same" else ~alike]
                got.append(keep.astype(np.int32))
        return [(np.concatenate(got), np.array([len(s) for s in got])) for got in out]

    def measure(self, mark, sets, where="same", language=None):
        """r and its one-sided p for one set of marks."""
        i, j = self.same if where == "same" else self.across
        residual = self.residual(mark)
        product = residual[i] * residual[j]
        flat, sizes = sets
        runs = np.ones(len(mark), bool)
        if language:
            runs = np.array([self.language[p] == language for p in self.page])
            keep = runs[i][flat]
            flat, sizes = flat[keep], np.add.reduceat(keep.astype(int), np.cumsum(sizes) - sizes)
        t.check(sizes.min() > 0, "an empty window")
        means = np.add.reduceat(product[flat], np.cumsum(sizes) - sizes) / sizes
        real, null = means[0], means[1:]
        scale = np.mean(residual[runs] ** 2)
        return {"pairs": int(sizes[0]), "mean": float(real), "null": float(null.mean()), "r": float((real - null.mean()) / scale),
                "sd": float(null.std() / scale), "p": float((1 + np.sum(null >= real)) / (1 + len(null)))}

    def exchanged(self, rng):
        """The marks exchanged within frame over the whole book."""
        out = np.empty_like(self.mark)
        out[self.order] = self.mark[np.argsort(self.frame + rng.random(len(out)) * .999999)]
        return out

    def habit(self, rng):
        """Each frame's marks handed to its runs by a level per page plus noise."""
        mark = self.exchanged(rng)
        level = rng.standard_normal(self.page.max() + 1)[self.page] * HABIT + rng.standard_normal(len(mark))
        out = np.empty_like(mark)
        out[np.lexsort((level, self.frame))] = mark[np.lexsort((mark, self.frame))]
        return out

    def carried(self, rng):
        """With chance CARRY a run takes the length of the nearest earlier eligible run."""
        mark = self.exchanged(rng)
        members = {}
        for i, f in enumerate(self.frame):
            members.setdefault(int(f), []).append(i)
        done = np.zeros(len(mark), bool)
        for i, j in enumerate(self.prior):
            if j >= 0 and not done[i] and rng.random() < CARRY and mark[i] != mark[j]:
                pool = [k for k in members[int(self.frame[i])] if k > i and not done[k] and mark[k] == mark[j]]
                if pool:
                    k = pool[rng.integers(len(pool))]
                    mark[i], mark[k] = mark[k], mark[i]
            done[i] = True
        t.check(np.array_equal(np.bincount(self.frame, mark), np.bincount(self.frame, self.mark)), "frame counts moved")
        return mark


def brute(pages, glyph="e", lo=NEAR[0], hi=NEAR[1]):
    """Near pairs and their mean residual product, recounted from the words alone."""
    rows, sums = [], {}
    for _, words in pages:
        page = []
        for k, (w, _) in enumerate(words):
            if any("?" in u for u in w):
                continue
            frame, sizes = collapse(w, glyph)
            for s, n in enumerate(sizes):
                page.append((k, frame, s, int(n > 1)))
                total = sums.setdefault((frame, s), [0, 0])
                total[0] += n > 1
                total[1] += 1
        rows.append(page)
    pairs, total = 0, 0.
    for page in rows:
        for x, (k, f, s, mark) in enumerate(page):
            for kj, g, sj, other in page[:x]:
                if lo <= k - kj <= hi and distance(f, g) >= 3:
                    pairs += 1
                    total += (mark - sums[f, s][0] / sums[f, s][1]) * (other - sums[g, sj][0] / sums[g, sj][1])
    return pairs, total / pairs


MAIN, NEXT = (*NEAR, None, "same"), (*NEAR, None, "next")


def call(got, placebo):
    """One reading's share of the filed rule."""
    return got["p"] <= ALPHA and got["r"] >= FLOOR and placebo["r"] < got["r"] / 2


def verdict(rows):
    """rows: (main, placebo) for each reading."""
    if all(call(*row) for row in rows):
        return "supported"
    if all(got["p"] > LOOSE for got, _ in rows):
        return "refuted"
    return "undecided"


def load(ivtff, name):
    raw = (ivtff / t.FILES[name]).read_bytes()
    return read(raw.decode("latin-1").splitlines()), hashlib.sha256(raw).hexdigest()


def checked(text, name, near):
    t.check((len(text.mark), near) == COUNTS[name], f"{name}: {len(text.mark)} runs, {near} near pairs")


def start(ivtff):
    """The gate's texts, each with one set of shuffles that every copy of that reading is tested on."""
    for name in NAMES:
        text = Text(load(ivtff, name)[0])
        sets = text.sets(stream(f"{name} gate shuffles"), [MAIN, NEXT])
        checked(text, name, int(sets[0][1][0]))
        STATE[name] = text, sets


def one(task):
    name, arm, run = task
    text, (main, across) = STATE[name]
    make = {"unplanted": text.exchanged, "habit": text.habit, "plant": text.carried}[arm.split()[0]]
    mark = make(stream(f"{name} {arm} {run}"))
    got = text.measure(mark, main)
    placebo = text.measure(mark, across, "next")
    return got | {"placebo r": placebo["r"], "call": bool(call(got, placebo))}


def summary(got):
    r = [g["r"] for g in got]
    return {"runs": len(got), "supported": sum(g["call"] for g in got), "p at most .005": sum(g["p"] <= ALPHA for g in got),
            "r at least .015": sum(g["r"] >= FLOOR for g in got), "mean r": float(np.mean(r)), "sd r": float(np.std(r)),
            "r range": [min(r), max(r)], "mean placebo r": float(np.mean([g["placebo r"] for g in got]))}


def power(ivtff, out):
    """How often one planted copy is supported, on runs of its own."""
    result = {"runs": POWER}
    with Pool(WORKERS, start, (ivtff,)) as pool:
        for name in NAMES:
            got = pool.map(one, [(name, "plant power", run) for run in range(POWER)])
            row = summary(got)
            q = row["supported"] / POWER
            row["chance the plant arm fails"] = sum(comb(PLANTS, k) * q ** k * (1 - q) ** (PLANTS - k) for k in range(18))
            result[name] = row
            print(name, json.dumps(row), flush=True)
    t.save(out, "power", result)


def gate(ivtff, out):
    result = {"draws": DRAWS, "carry": CARRY, "habit": HABIT, "pass": True}
    with Pool(WORKERS, start, (ivtff,)) as pool:
        for name in NAMES:
            result[name] = {}
            for arm, runs in (("unplanted", PLAIN), ("habit", PLAIN), ("plant", PLANTS)):
                row = summary(pool.map(one, [(name, arm, run) for run in range(runs)]))
                row["pass"] = row["supported"] >= 18 if arm == "plant" else row["supported"] <= 2
                result["pass"] &= row["pass"]
                result[name][arm] = row
                print(name, arm, json.dumps(row), flush=True)
    print("gate", "pass" if result["pass"] else "FAIL")
    t.save(out, "gate", result)


def placebo(ivtff, out):
    result = {}
    for name in NAMES:
        text = Text(load(ivtff, name)[0])
        got = text.measure(text.mark, text.sets(stream(f"{name} placebo"), [NEXT])[0], "next")
        result[name] = got
        print(name, json.dumps(got), flush=True)
    t.save(out, "placebo", result)


def score(ivtff, out):
    gate = json.loads((out / "gate.json").read_text())
    across = json.loads((out / "placebo.json").read_text())
    t.check(gate["pass"], "the gate has not passed")
    result = {"input": {}, "main": {}, "beside": {}}
    windows = {"lag 1": (1, 1, None, "same"), "lags 9 to 16": (9, 16, None, "same"),
               "lags 17 to 40": (17, 40, None, "same"), "same paragraph": (*NEAR, "same", "same"),
               "other paragraph": (*NEAR, "other", "same")}
    for name in NAMES:
        pages, digest = load(ivtff, name)
        text = Text(pages)
        sets = text.sets(stream(f"{name} score"), [MAIN])[0]
        got = text.measure(text.mark, sets)
        checked(text, name, got["pairs"])
        recount = brute(pages)
        t.check(recount[0] == got["pairs"] and abs(recount[1] - got["mean"]) < 1e-12, f"recount {recount}")
        result["input"][name] = {"file": t.FILES[name], "sha256": digest}
        result["main"][name] = got | {"call": bool(call(got, across[name])), "placebo r": across[name]["r"],
                                      "recount": recount}
        print(name, "main", json.dumps(result["main"][name]), flush=True)
        more = text.sets(stream(f"{name} beside"), [*windows.values(), MAIN])
        rows = {label: text.measure(text.mark, s) for label, s in zip(windows, more)}
        rows |= {f"Currier {x}": text.measure(text.mark, more[-1], language=x) for x in "AB"}
        other = Text(pages, "i")
        rows["i runs"] = other.measure(other.mark, other.sets(stream(f"{name} i"), [MAIN])[0]) | {"runs": len(other.mark)}
        result["beside"][name] = rows
        for label, row in rows.items():
            print(name, label, json.dumps(row), flush=True)
    result["verdict"] = verdict([(result["main"][name], across[name]) for name in NAMES])
    print("verdict", result["verdict"])
    t.save(out, "score", result)


HAND = ["<f1r>      <! $L=A>",
        "<f1r.1,@P0>   <%>keo.ok.sheee.?.deal",  # deal is near keo and sheee; sheee is 2 edits from keo
        "<f1v>      <! $L=B>",
        "<f1v.1,@P0>   <%>keeo.ok.she.?.deeal"]


SPLIT = ["<f1r>      <! $L=A>",
         "<f1r.1,@P0>   <%>keo.ok.deal",
         "<f1r.2,@P0>   <%>ok.sheee"]  # deal and sheee are near across the paragraph break


def made(rng, kind, pages=60, words=80):
    """Pages of words that differ by 3 edits or more, their e runs written as `kind` says."""
    stems = []
    while len(stems) < 30:
        stem = [rng.choice("odklqptfaymnsr") for _ in range(4)]
        stem.insert(rng.randrange(1, 4), MARK)
        if all(distance(stem, other) >= 3 for other in stems):
            stems.append(stem)
    out = []
    for p in range(1, pages + 1):
        out.append(f"<f{p}r>      <! $L=B>")
        level, long, row = rng.choice((.1, .6)), [], []
        for k in range(words):
            if kind == "habit":
                long.append(rng.random() < level)
            elif kind == "layout":
                long.append(rng.random() < (.6 if k < words // 2 else .1))
            elif kind == "carried" and k >= 8 and rng.random() < .4:
                long.append(long[k - rng.randint(2, 8)])
            else:
                long.append(rng.random() < .35)
            row.append("".join("ee" if u == MARK and long[k] else "e" if u == MARK else u for u in rng.choice(stems)))
        out += [f"<f{p}r.{n},@P0>   " + ".".join(row[n * 8 - 8:n * 8]) for n in range(1, words // 8 + 1)]
    return out


def fixture(ivtff, out):
    pages = read(HAND)
    text = Text(pages)
    sets = text.sets(stream("hand"), [MAIN, NEXT, (1, 1, None, "same")], draws=20)
    got = text.measure(text.mark, sets[0])
    t.check(text.mark.tolist() == [0, 1, 0, 1, 0, 1] and text.place.tolist() == [0, 2, 4, 0, 2, 4], f"hand runs {text.mark}")
    t.check((got["pairs"], got["mean"]) == (4, 0.) == brute(pages), f"hand near pairs {got} {brute(pages)}")
    t.check(text.prior.tolist() == [-1, -1, 1, -1, -1, 4], f"hand prior {text.prior}")
    t.check(int(sets[1][1][0]) == 2 and text.across.shape[1] == 4, f"hand next page {sets[1][1][0]} {text.across.shape}")
    split = Text(read(SPLIT)).sets(stream("split"), [(*NEAR, "same", "same"), (*NEAR, "other", "same")], draws=5)
    t.check([int(sizes[0]) for _, sizes in split] == [1, 1], f"paragraph split {split}")
    result = {"hand": got}
    for kind, want in (("carried", "supported"), ("unplanted", "refuted"), ("habit", "refuted"), ("layout", "undecided")):
        pages = read(made(Random(f"854:{kind}"), kind))
        text = Text(pages)
        rng = stream(f"fixture {kind}")
        main, across = text.sets(rng, [MAIN, NEXT])
        got = text.measure(text.mark, main)
        placebo = text.measure(text.mark, across, "next")
        t.check(brute(pages)[0] == got["pairs"] and abs(brute(pages)[1] - got["mean"]) < 1e-12, f"{kind}: recount")
        result[kind] = got | {"placebo r": placebo["r"], "verdict": verdict([(got, placebo)])}
        print(kind, json.dumps(result[kind]))
        t.check(result[kind]["verdict"] == want, f"{kind}: {result[kind]['verdict']}")
    t.check(result["layout"]["r"] >= FLOOR and result["layout"]["p"] <= ALPHA, "the layout arm has no carry to explain")
    base, quiet = {"p": .001, "r": .03}, {"r": .001}
    for rows, want in (([(base, quiet), (base, quiet)], "supported"),
                       ([(base, quiet), (base, {"r": .02})], "undecided"),
                       ([(base, quiet), (base | {"r": .014}, quiet)], "undecided"),
                       ([(base, quiet), (base | {"p": .02}, quiet)], "undecided"),
                       ([(base | {"p": .2}, quiet), (base | {"p": .06}, quiet)], "refuted"),
                       ([(base | {"p": .2}, quiet), (base, quiet)], "undecided")):
        t.check(verdict(rows) == want, f"rule: {rows}")
    t.save(out, "fixture", result)
    print("fixture pass")


def main():
    modes = {"fixture": fixture, "power": power, "gate": gate, "placebo": placebo, "score": score}
    t.check(len(sys.argv) == 4 and sys.argv[3] in modes, __doc__)
    ivtff, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    modes[sys.argv[3]](ivtff, out)


if __name__ == "__main__":
    main()
