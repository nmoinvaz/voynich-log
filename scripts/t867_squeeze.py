"""T867. Are e and i runs shorter in the last word of a B line? Plan: results/t867/plan.md.

Usage: t867_squeeze.py IVTFF_DIR OUTDIR fixture|power|gate|score
The power and gate copies exchange marks within frame before anything reads where a run sits.
"""
import hashlib
import re
import sys
from math import comb, erfc, sqrt
from pathlib import Path
from random import Random

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t806_tie as t
import t854_carry as c

ALPHA, BOUND, Z = .005, -.08, 1.645
CUT, HABIT = .10, .7
ARMS = {"unplanted": 200, "habit": 200, "plant": 20}
POWER = 1000
NAMES = sorted(t.FILES)


def stream(label):
    return np.random.default_rng(Random(f"867:{label}").getrandbits(64))


def load(lines):
    """Paragraph lines in file order: page number, Currier language, ends a paragraph, words."""
    pages, language, rows = {}, None, []
    for raw in lines:
        if m := t.HEADER.match(raw):
            language = dict(re.findall(r"\$(\w)=(\w)", m[2])).get("L")
        elif m := t.LOCUS.match(raw):
            words = [w for w, _ in t.parse(m[2])]
            rows.append((pages.setdefault(m[1], len(pages)), language, "<$>" in m[2], words))
    return rows


def runs(rows):
    """One record per e or i run of every readable word."""
    for line, (page, language, ends, words) in enumerate(rows):
        for k, w in enumerate(words):
            if any("?" in u for u in w):
                continue
            slot = 0 if k == 0 else 2 if k == len(words) - 1 else 1
            for g in "ei":
                frame, sizes = c.collapse(w, g)
                for i, n in enumerate(sizes):
                    yield (page, line, slot, len(words) >= 3, ends, k == len(words) // 2,
                           language == "B", language == "A", g == "e", int(n > 1), (g, frame, i))


class Text:
    def __init__(self, rows):
        *columns, keys = zip(*runs(rows))
        number = {f: i for i, f in enumerate(sorted(set(keys)))}
        self.frame = np.array([number[f] for f in keys])
        (self.page, self.line, self.slot, long, ends, middle,
         self.b, self.a, self.e, self.mark) = map(np.array, columns)
        self.pages, self.frames, self.lines = len({r[0] for r in rows}), len(number), len(rows)
        self.last = long & ~ends & (self.slot == 2)
        self.middle = long & ~ends & middle
        self.final = long & ends & (self.slot == 2)

    def measure(self, mark, tested, pool, leave_out=False):
        """D, its delete-one-page SE and p, for the tested runs of the pool against its mid-line runs."""
        inner, tested = self.slot == 1, tested & pool
        count = np.bincount(self.frame[inner], minlength=self.frames)[self.frame]
        total = np.bincount(self.frame[inner], mark[inner], self.frames)[self.frame]
        residual = mark - total / np.maximum(count, 1)
        if leave_out:
            own, seen = mark - (total - mark) / np.maximum(count - 1, 1), count >= 2
        else:
            own, seen = residual, count >= 1
        base = inner & pool & ~tested
        size = np.bincount(self.page[base], minlength=self.pages)
        level = np.bincount(self.page[base], residual[base], self.pages) / np.maximum(size, 1)
        use = tested & seen & (size[self.page] > 0)
        n = np.bincount(self.page[use], minlength=self.pages)
        s = np.bincount(self.page[use], own[use] - level[self.page[use]], self.pages)
        has = n > 0
        g = int(has.sum())
        t.check(g >= 2, "fewer than two pages")
        d = s.sum() / n.sum()
        loo = (s.sum() - s[has]) / (n.sum() - n[has])
        se = sqrt((g - 1) / g * ((loo - loo.mean()) ** 2).sum())
        return {"runs": int(n.sum()), "pages": g, "D": float(d), "SE": se,
                "p": .5 * erfc(-d / se / sqrt(2)) if se else float(d >= 0),
                "share of 2+": float(mark[use].mean()), "use": use}

    def pair(self, mark, pool, tested=None):
        """The line-end statistic (or another tested set) and the placebo at the middle word."""
        got = self.measure(mark, self.last if tested is None else tested, pool)
        return got, self.measure(mark, self.middle, pool, leave_out=True)

    def exchanged(self, rng):
        order = np.argsort(self.frame, kind="stable")
        mark = np.empty_like(self.mark)
        mark[order] = self.mark[np.lexsort((rng.random(len(mark)), self.frame))]
        return mark

    def habit(self, rng):
        """Each frame's marks go to its runs on the lines that lean long."""
        score = HABIT * rng.normal(size=self.lines)[self.line] + rng.normal(size=len(self.mark))
        mark = np.empty_like(self.mark)
        base = self.exchanged(rng)
        mark[np.lexsort((score, self.frame))] = base[np.lexsort((base, self.frame))]
        return mark

    def planted(self, rng):
        mark = self.exchanged(rng)
        use = self.measure(mark, self.last, self.b)["use"]
        long = np.flatnonzero(use & (mark == 1))
        mark[rng.choice(long, min(len(long), round(CUT * use.sum())), replace=False)] = 0
        return mark

    def copy(self, arm, rng):
        return {"unplanted": self.exchanged, "habit": self.habit, "plant": self.planted}[arm](rng)


def call(got, placebo):
    return {"supported": bool(got["p"] <= ALPHA and placebo["D"] > got["D"] / 2),
            "refuted": bool(got["D"] - Z * got["SE"] > BOUND)}


def verdict(calls):
    for word in ("supported", "refuted"):
        if all(x[word] for x in calls):
            return word
    return "undecided"


def arm(text, name, what, copies, label):
    rng = stream(f"{name} {label} {what}")
    got = [text.pair(text.copy(what, rng), text.b) for _ in range(copies)]
    calls = [call(*g) for g in got]
    d = [g[0]["D"] for g in got]
    return {"runs": copies, "supported": sum(x["supported"] for x in calls), "refuted": sum(x["refuted"] for x in calls),
            "p at most .005": sum(g[0]["p"] <= ALPHA for g in got), "mean D": float(np.mean(d)), "sd D": float(np.std(d)),
            "mean SE": float(np.mean([g[0]["SE"] for g in got])), "mean placebo D": float(np.mean([g[1]["D"] for g in got]))}


def passes(what, got):
    if what == "plant":
        return got["supported"] >= 16
    return got["supported"] <= 5 and (what == "habit" or got["refuted"] >= 180)


def tail(n, k, rate):
    return sum(comb(n, i) * rate ** i * (1 - rate) ** (n - i) for i in range(k, n + 1))


def fails(found):
    """The chance each gate arm fails, from the rates of the power runs."""
    rate = lambda what, word: found[what][word] / found[what]["runs"]
    return {"unplanted supported": tail(200, 6, rate("unplanted", "supported")),
            "unplanted refuted": 1 - tail(200, 180, rate("unplanted", "refuted")),
            "habit": tail(200, 6, rate("habit", "supported")),
            "plant": 1 - tail(20, 16, rate("plant", "supported"))}


def brute(rows, placebo=False):
    """D, SE and the run count again, from the words alone."""
    def split(word):
        for g in "ei":
            frame, sizes, before = [], [], None
            for u in word:
                if u != g:
                    frame.append(u)
                elif before == g:
                    sizes[-1] += 1
                else:
                    frame.append("*")
                    sizes.append(1)
                before = u
            for i, n in enumerate(sizes):
                yield (g, " ".join(frame), i), int(n > 1)

    mid, tested, base = {}, [], []
    for page, language, ends, words in rows:
        for k, w in enumerate(words):
            if any("?" in u for u in w):
                continue
            inner = 0 < k < len(words) - 1
            chosen = len(words) >= 3 and not ends and k == (len(words) // 2 if placebo else len(words) - 1)
            for key, mark in split(w):
                if inner:
                    seen = mid.setdefault(key, [0, 0])
                    seen[0] += 1
                    seen[1] += mark
                if language == "B" and chosen:
                    tested.append((page, key, mark))
                elif language == "B" and inner:
                    base.append((page, key, mark))
    level = {}
    for page, key, mark in base:
        level.setdefault(page, []).append(mark - mid[key][1] / mid[key][0])
    per = {}
    for page, key, mark in tested:
        n, total = mid.get(key, (0, 0))
        if placebo:
            n, total = n - 1, total - mark
        if n > 0 and page in level:
            got = per.setdefault(page, [0, 0.0])
            got[0] += 1
            got[1] += mark - total / n - sum(level[page]) / len(level[page])
    count, value = sum(v[0] for v in per.values()), sum(v[1] for v in per.values())
    left = [(value - s) / (count - n) for n, s in per.values()]
    mean = sum(left) / len(left)
    se = sqrt((len(left) - 1) / len(left) * sum((x - mean) ** 2 for x in left))
    return count, value / count, se


def reading(ivtff, name):
    path = ivtff / t.FILES[name]
    return load(path.read_text().splitlines()), {"file": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def show(got):
    return {k: v for k, v in got.items() if k != "use"}


def score(ivtff, out):
    result = {"input": {}, "main": {}, "beside": {}}
    calls = []
    for name in NAMES:
        rows, result["input"][name] = reading(ivtff, name)
        text = Text(rows)
        got, placebo = text.pair(text.mark, text.b)
        calls.append(call(got, placebo))
        recount = {"line end": brute(rows), "placebo": brute(rows, True)}
        for key, found in (("line end", got), ("placebo", placebo)):
            n, d, se = recount[key]
            t.check(n == found["runs"] and abs(d - found["D"]) < 1e-9 and abs(se - found["SE"]) < 1e-9, f"{name} {key} recount")
        mean = np.bincount(text.frame[text.slot == 1], text.mark[text.slot == 1], text.frames) / np.maximum(
            np.bincount(text.frame[text.slot == 1], minlength=text.frames), 1)
        result["main"][name] = {"line end": show(got), "placebo": show(placebo), **calls[-1],
                                "share expected from the frames": float(mean[text.frame[got["use"]]].mean()),
                                "line-end runs": int((text.last & text.b).sum()),
                                "lower bound": got["D"] - Z * got["SE"], "recount": "matches"}
        beside = {"e runs": (text.last, text.b & text.e), "i runs": (text.last, text.b & ~text.e),
                  "Currier A": (text.last, text.a), "paragraph-final lines": (text.final, text.b)}
        result["beside"][name] = {k: show(text.measure(text.mark, tested, pool)) for k, (tested, pool) in beside.items()}
        print(name, {k: result["main"][name]["line end"][k] for k in ("runs", "D", "SE", "p")}, flush=True)
    result["verdict"] = verdict(calls)
    t.save(out, "score", result)
    print("verdict", result["verdict"])


def power(ivtff, out):
    result = {"runs": POWER}
    for name in NAMES:
        text = Text(reading(ivtff, name)[0])
        found = {what: arm(text, name, what, POWER, "power") for what in ARMS}
        result[name] = {**found, "chance an arm fails": fails(found)}
        print(name, result[name]["chance an arm fails"], flush=True)
    t.save(out, "power", result)


def gate(ivtff, out):
    result = {"cut": CUT, "habit": HABIT, "pass": True}
    for name in NAMES:
        text = Text(reading(ivtff, name)[0])
        result[name] = {}
        for what, copies in ARMS.items():
            got = arm(text, name, what, copies, "gate")
            got["pass"] = passes(what, got)
            result["pass"] &= got["pass"]
            result[name][what] = got
            print(name, what, got, flush=True)
    t.save(out, "gate", result)
    print("gate", "passes" if result["pass"] else "fails")


def fixture(out):
    """A text small enough to work by hand, the parser's gap marks, and each beside row."""
    def page(name, language, *lines):
        return [f"<{name}>      <! $L={language}>"] + [f"<{name}.{n},@P0>   {x}" for n, x in enumerate(lines, 1)]

    words = lambda line: ["".join(w) for w, _ in t.parse(line)]
    got = words("<%>daiin<->chedy<~>qokeey.ol<!note><$>")
    t.check(got == ["daiin", "chedy", "qokeey", "ol"], f"gap marks: {got}")

    def small(one, two):
        other = lambda x: x.replace(one, "shey").replace(two, "sheey")
        b = page("f1r", "B", f"<%>{one}.{two}<->{one}", f"{one}.{one}<~>{one}", f"{one}.{two}.{two}<$>")
        b += page("fRos", "B", f"<%>{one}.{one}.{two}", f"{one}.{one}.{one}<$>", f"{one}.qokchy.qokeey", f"{two}.{two}", f"{one}.ch?dy")
        a = page("f2r", "A", other(f"<%>{one}.{two}.{two}"), other(f"{one}.{one}.{one}<$>"))
        a += page("f2v", "A", other(f"<%>{one}.{one}.{one}"), other(f"{one}.{two}.{one}<$>"))
        return load(b + a)

    result = {}
    for label, rows, pool in (("e", small("chedy", "cheedy"), "e"), ("i", small("dain", "daiin"), "i")):
        text = Text(rows)
        mine = text.b & (text.e if pool == "e" else ~text.e)
        end, placebo = text.pair(text.mark, mine)
        final = text.measure(text.mark, text.final, mine)
        for found, want in ((end, (3, -1 / 9, 5 / 6)), (placebo, (3, -.35, .1875))):
            t.check(found["runs"] == want[0] and abs(found["D"] - want[1]) < 1e-9 and abs(found["SE"] - want[2]) < 1e-9,
                    f"{label}: {show(found)} against {want}")
        t.check(final["runs"] == 2 and abs(final["D"] - 1 / 6) < 1e-9, f"{label} final: {show(final)}")
        result[label] = {"line end": show(end), "placebo": show(placebo), "paragraph-final lines": show(final)}
        if pool == "e":
            result["Currier A"] = show(text.measure(text.mark, text.last, text.a))
            for flag in (False, True):
                found = placebo if flag else end
                n, d, se = brute(rows, flag)
                t.check(n == found["runs"] and abs(d - found["D"]) < 1e-9 and abs(se - found["SE"]) < 1e-9, "recount")
            rng = stream("fixture")
            for name, mark in (("exchanged", text.exchanged(rng)), ("habit", text.habit(rng))):
                same = all(np.array_equal(np.sort(mark[text.frame == f]), np.sort(text.mark[text.frame == f])) for f in range(text.frames))
                t.check(same, f"{name} changes a frame's marks")
    base = {"D": -.1, "SE": .02, "p": .0001}
    t.check(call(base, {"D": 0})["supported"] and not call(base, {"D": -.06})["supported"], "placebo condition")
    t.check(not call(base, {"D": 0})["refuted"] and call({"D": -.04, "SE": .02, "p": .02}, {"D": 0})["refuted"], "bound")
    t.check(verdict([{"supported": True, "refuted": False}, {"supported": False, "refuted": True}]) == "undecided", "verdict")
    t.save(out, "fixture", result)
    print("fixture passes")


def main():
    ivtff, out, mode = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    out.mkdir(parents=True, exist_ok=True)
    if mode == "fixture":
        fixture(out)
    else:
        {"power": power, "gate": gate, "score": score}[mode](ivtff, out)


if __name__ == "__main__":
    main()
