"""T829. Is B's length tie between touching words more than the glyph junction? Plan: results/t829/plan.md.

Usage: t829_junction.py IVTFF_DIR OUTDIR fixture|gate|placebo|score
T806's units and statistic, with words exchanged only where the glyphs at every junction stay.
"""
import json
import sys
from multiprocessing import Pool
from pathlib import Path
from random import Random

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t806_tie as t
import t817_spaces as spaces

SEED, RUNS, DRAWS, BAR = 829, 200, 999, .035
MATCH, DRIFT = .095, .07
WORKERS = 3  # with the parent, four processes
PILOTS, PILOT_DRAWS, STEPS = 20, 199, 10
ARMS = ("match", "junction", "nothing", "drift", "line", "shorten")
STATE = {}


def stream(*parts):
    return np.random.default_rng(Random(" ".join(map(str, (SEED, *parts)))).getrandbits(64))


def starts_of(pages, layout):
    """Whether each slot is on a paragraph's first line."""
    return [pages[p][n][1] for p, n, _ in layout.slots]


def recell(layout, starts, words, length, tail):
    """A copy of the layout for these words: cells of page, paragraph line, first glyph and `tail` last glyphs."""
    out = object.__new__(t.Layout)
    out.__dict__.update(layout.__dict__)
    cells = {}
    out.cell = np.array([cells.setdefault((int(p), s, w[0], w[-tail:] if tail else ()), len(cells))
                         for p, s, w in zip(layout.page, starts, words)])
    out.order = np.argsort(out.cell, kind="stable")
    out.length = np.asarray(length, float)
    return out


def held_test(layout, starts, words, length, rng, tail=1, pairs=None, draws=DRAWS):
    cut = recell(layout, starts, words, length, tail)
    return t.test(cut, cut.length, cut.shuffles(rng, draws), pairs)


def verdict(got):
    """The filed rule for one file. A D call is T806's: p <= .05 and D >= E1/2."""
    if t.d_call(got) and got["D"] >= BAR:
        return "supported"
    return "refuted" if got["D"] < BAR and got["pD"] > t.ALPHA else "undecided"


def glyph_means(words, residual, end):
    """Each word's mean residual length over the words sharing its glyph at `end`, scaled to SD 1."""
    keys = [w[end] for w in words]
    total, count = {}, {}
    for k, v in zip(keys, residual):
        total[k], count[k] = total.get(k, 0) + v, count.get(k, 0) + 1
    out = np.array([total[k] / count[k] for k in keys])
    return (out - out.mean()) / out.std()


def chain(layout, last, first, beta, rng):
    """A word per slot, drawn from its page with odds set by the last glyph of the word before."""
    out = np.empty(len(layout.page), int)
    pools = {p: np.flatnonzero(layout.page == p) for p in np.unique(layout.page)}
    previous, at = 0, -2
    for slot, (p, index) in enumerate(zip(layout.page, layout.index)):
        pool = pools[p]
        if index != at + 1:
            previous = pool[rng.integers(len(pool))]
        odds = np.exp(beta * last[previous] * first[pool]).cumsum()
        previous = out[slot] = pool[min(np.searchsorted(odds, rng.random() * odds[-1], "right"), len(pool) - 1)]
        at = index
    return out


class Text:
    def __init__(self, ivtff, name, language):
        self.pages, self.layout, self.meta = t.load(ivtff, name, language)
        self.starts = starts_of(self.pages, self.layout)

    def plants(self, name):
        """What the gate needs, from single words only."""
        self.arm = t.Arm(self.layout, self.layout.shuffles(stream(name, "null"), DRAWS))
        residual = t.residuals(self.layout, self.layout.length[None], self.arm.mean)[0]
        self.last = glyph_means(self.layout.tokens, residual, -1)
        self.first = glyph_means(self.layout.tokens, residual, 0)
        return self

    def plant(self, kind, weight, rng):
        """The words and lengths of one planted text. No real neighbor survives in it."""
        layout = self.layout
        if kind == "junction":
            order = chain(layout, self.last, self.first, weight, rng)
        else:
            order = layout.shuffles(rng, 1)[0]
        if kind in ("match", "drift", "line"):
            score = t.latent(layout, kind, weight, rng)
            rank = np.empty(len(order), int)
            rank[np.lexsort((score, layout.cell))] = np.lexsort((layout.length[order], layout.cell))
            order = order[rank]
        words = [layout.tokens[k] for k in order]
        length = layout.length[order]
        if kind == "shorten":
            length = length - weight * (layout.pos - layout.pos.mean())
        return words, length

    def free(self, words, length, rng, draws=DRAWS):
        return held_test(self.layout, self.starts, words, length, rng, tail=0, draws=draws)


def start(ivtff, names):
    for name in names:
        STATE[name] = Text(ivtff, name, "B").plants(name)


def pilot(task):
    name, beta, k = task
    text, rng = STATE[name], stream(name, "pilot", k)
    words, length = text.plant("junction", beta, rng)
    return text.free(words, length, rng, PILOT_DRAWS)["D"]


def tune(pool, name):
    """The junction plant's tilt that gives a free D of MATCH."""
    low, high = 0., 2.
    for _ in range(STEPS):
        mid = (low + high) / 2
        got = np.mean(pool.map(pilot, [(name, mid, k) for k in range(PILOTS)]))
        low, high = (mid, high) if got < MATCH else (low, mid)
    t.check(high < 2, "the junction plant cannot reach its target")
    return (low + high) / 2


def one(task):
    name, label, weight, run = task
    text, rng = STATE[name], stream(name, label, run)
    words, length = text.plant(label, weight, rng)
    held = held_test(text.layout, text.starts, words, length, rng)
    free = text.free(words, length, rng) if label in ("match", "junction") else None
    return held, free


def mean(got):
    return {k: float(np.mean([g[k] for g in got])) for k in ("E1", "E2", "E3", "D")} | {
        "SD_D": float(np.std([g["D"] for g in got]))}


def gate(ivtff, out):
    result = {"runs": RUNS, "draws": DRAWS, "bar": BAR, "pass": True}
    names = list(t.FILES)
    start(ivtff, names)
    with Pool(WORKERS, start, (ivtff, names)) as pool:
        for name in names:
            text = STATE[name]
            fine = recell(text.layout, text.starts, text.layout.tokens, text.layout.length, 1)
            size = np.bincount(fine.cell)[fine.cell]
            weights = {"nothing": 0, "shorten": t.SHORTEN[name], "junction": tune(pool, name)}
            for label, target in (("match", MATCH), ("drift", DRIFT), ("line", DRIFT)):
                weights[label] = text.arm.weight(label, target, Random(f"{SEED} {name} {label} pilot").getrandbits(64))
            result[name] = {"input": text.meta, "movable": float(np.mean(size > 1)), "arms": {}}
            for label in ARMS:
                got = pool.map(one, [(name, label, weights[label], run) for run in range(RUNS)])
                held = [h for h, _ in got]
                calls = {v: sum(verdict(h) == v for h in held) for v in ("supported", "refuted", "undecided")}
                arm = {"weight": weights[label], "held": mean(held), "calls": calls}
                passed = calls["supported"] >= 160 if label == "match" else calls["supported"] <= 20
                if got[0][1]:
                    free = [f for _, f in got]
                    arm["free"] = mean(free) | {"called": sum(map(t.d_call, free))}
                    if label == "junction":
                        passed &= arm["free"]["called"] >= 160
                arm["pass"] = bool(passed)
                result["pass"] &= bool(passed)
                result[name]["arms"][label] = arm
                print(name, label, calls, "held D %+.4f" % arm["held"]["D"],
                      "free %s" % ({k: round(v, 4) for k, v in arm["free"].items()} if "free" in arm else "-"),
                      "pass" if passed else "FAIL", flush=True)
    print("gate", "pass" if result["pass"] else "FAIL")
    t.save(out, "gate", result)


def placebo(ivtff, out):
    result = {"testable": True}
    for name in t.FILES:
        text = Text(ivtff, name, "B")
        layout = text.layout
        got = held_test(layout, text.starts, layout.tokens, layout.length, stream(name, "placebo"),
                        pairs=layout.apart)
        result[name] = {"pairs": [len(i) for i, _ in layout.apart], **got}
        result["testable"] &= got["pD"] > t.ALPHA
        print(name, {k: round(v, 4) for k, v in got.items()})
    print("testable", result["testable"])
    t.save(out, "placebo", result)


def score(ivtff, out):
    for name, key in (("gate", "pass"), ("placebo", "testable")):
        path = out / f"{name}.json"
        t.check(path.exists() and json.loads(path.read_text())[key], f"{name} has not passed")
    earlier = json.loads((Path(__file__).resolve().parent.parent / "results/t806/score.json").read_text())
    result = {}
    for language in "BA":
        for name in t.FILES:
            text = Text(ivtff, name, language)
            layout, words, length = text.layout, text.layout.tokens, text.layout.length
            free_cells = recell(layout, text.starts, words, length, 0)
            t.check(np.array_equal(free_cells.cell, layout.cell), "free cells are not T806's")
            free = t.test(layout, length, layout.shuffles(t.stream(name, "null", language), t.DRAWS))
            t.check(abs(free["D"] - earlier[language][name]["D"]) < 1e-9, f"code check: free D {free['D']}")
            rows = {"held": held_test(layout, text.starts, words, length, stream(name, "null", language)),
                    "two last glyphs held": held_test(layout, text.starts, words, length,
                                                      stream(name, "two", language), tail=2)}
            _, doubt = spaces.read(spaces.lines_of(ivtff, name), language)
            certain = spaces.certain(text.pages, doubt)
            rows["certain spaces only"] = held_test(certain, text.starts, words, length,
                                                    stream(name, "null", language))
            for tail, label in ((1, "held"), (2, "two last glyphs held")):
                cut = recell(layout, text.starts, words, length, tail)
                rows[label]["movable"] = float(np.mean(np.bincount(cut.cell)[cut.cell] > 1))
            rows["certain spaces only"]["pairs"] = len(certain.pairs[0][0])
            result.setdefault(language, {})[name] = {
                "free": free, **rows, "pairs": len(layout.pairs[0][0]),
                "held over free": rows["held"]["D"] / free["D"], "call": verdict(rows["held"])}
            for label, got in (("free", free), *rows.items()):
                print(language, name, label, {k: round(v, 4) for k, v in got.items()})
    calls = {result["B"][name]["call"] for name in t.FILES}
    result["verdict"] = calls.pop() if len(calls) == 1 else "undecided"
    print("verdict", result["verdict"])
    t.save(out, "score", result)


def edged(rng, pages, lines):
    """Ten-word lines where only the glyphs at a junction tie: y words are long, and q words follow them."""
    out = []
    for p in range(1, pages + 1):
        out.append(f"<f{p}r>      <! $L=B>")
        for n in range(1, lines + 1):
            words, end = [], "n"
            for _ in range(10):
                head = "q" if rng.random() < (.95 if end == "y" else .05) else "d"
                end = rng.choice("yn")
                size = rng.randint(0, 3) + 3 * (head == "q") + 3 * (end == "y")
                words.append(head + "o" * size + end)
            out.append(f"<f{p}r.{n},@P0>   " + ".".join(words))
    return out


def fixture(ivtff, out):
    texts = {"middle": t.made_up(Random(SEED), 40, 20, True), "nothing": t.made_up(Random(SEED), 40, 20, False),
             "junction": edged(Random(SEED), 40, 20)}
    result = {}
    for label, lines in texts.items():
        pages = t.read(lines, "B")
        layout = t.Layout(pages)
        starts = starts_of(pages, layout)
        words, length = layout.tokens, layout.length
        t.check(np.array_equal(recell(layout, starts, words, length, 0).cell, layout.cell), "free cells")
        cut = recell(layout, starts, words, length, 1)
        for draw in cut.shuffles(stream("fixture keep"), 5):
            t.check(all((words[i][0], words[i][-1]) == (w[0], w[-1]) for i, w in zip(draw, words)),
                    "an exchange changed a junction")
        free = t.test(layout, length, layout.shuffles(stream("fixture free", label), DRAWS))
        held = held_test(layout, starts, words, length, stream("fixture held", label))
        result[label] = {"free": free, "held": held, "call": verdict(held)}
        print(label, "free D %+.4f held D %+.4f" % (free["D"], held["D"]), verdict(held))
    t.check(result["middle"]["call"] == "supported", "a tie past the junction was missed")
    t.check(result["nothing"]["call"] == "refuted", "a tie was seen where none is")
    t.check(t.d_call(result["junction"]["free"]) and result["junction"]["free"]["D"] > .1
            and result["junction"]["call"] == "refuted", "a junction tie was not removed")
    for got, want in (({"D": .04, "E1": .04, "pD": .001}, "supported"), ({"D": .02, "E1": .02, "pD": .001}, "undecided"),
                      ({"D": .02, "E1": .02, "pD": .2}, "refuted"), ({"D": .04, "E1": .09, "pD": .001}, "undecided")):
        t.check(verdict(got) == want, f"rule: {got} gave {verdict(got)}")
    t.save(out, "fixture", result)
    print("fixture pass")


def main():
    t.check(len(sys.argv) == 4 and sys.argv[3] in ("fixture", "gate", "placebo", "score"), __doc__)
    ivtff, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    {"fixture": fixture, "gate": gate, "placebo": placebo, "score": score}[sys.argv[3]](ivtff, out)


if __name__ == "__main__":
    main()
