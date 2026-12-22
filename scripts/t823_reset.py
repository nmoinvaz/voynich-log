"""T823. Does the length tie reset at the line break? Plan: results/t823/plan.md.

Usage: t823_reset.py IVTFF_DIR OUTDIR count|fixture|gate|score
A view is one word shared by two pairs: W ties it to a neighbor across a certain space, X to the
word across a line break (or a drawing gap).
"""
import json
import re
import sys
from pathlib import Path
from random import Random

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t806_tie as t
import t817_spaces as spaces

SEED, RUNS, DRAWS, ALPHA, TARGET = 823, 200, 999, .05, .07
RIGHT, WRONG = 120, 20  # gate bars out of RUNS
VIEWS = ("line break", "opener", "drawing gap")


def read(lines, language):
    """Pages of one Currier language, each a list of paragraph-text lines."""
    pages, keep = {}, None
    for line in lines:
        if m := t.HEADER.match(line):
            keep = m[1] if dict(re.findall(r"\$(\w)=(\w)", m[2])).get("L") == language else None
        elif (m := t.LOCUS.match(line)) and m[1] == keep:
            if words := spaces.parse(m[2]):
                pages.setdefault(keep, []).append(
                    {"words": words, "starts": "<%>" in m[2], "ends": "<$>" in m[2], "tilde": "<~>" in m[2]})
    return list(pages.values())


def readable(word):
    return not any("?" in u for u in word[0])


def tied(words, i, j):
    """Words i and j touch across a certain space."""
    return words[i][1] == words[j][1] and not words[min(i, j)][2]


def position(k, size, view):
    if k == 0:
        return "first"
    if k == size - 1:
        return "last"
    if view == "line break" and k == size - 2:
        return "penultimate"
    if view == "opener" and k == 1:
        return "second"
    return k


class View:
    """The readable words, their page and position cells, and the (partner, shared, across) triples."""

    def __init__(self, pages, name, bare=False):
        """`bare` takes each first glyph's mean length off its words before anything else."""
        page, cell, length, index, start, cells, classes, glyph = [], [], [], [], [], {}, [], []
        triples, self.page_of_triple = [], []
        running = 0
        for p, rows in enumerate(pages):
            at = {}
            gaps = []
            for n, row in enumerate(rows):
                words = row["words"]
                if name == "drawing gap" and not row["tilde"]:
                    gaps += [(n, g) for g in range(1, len(words)) if words[g][1] != words[g - 1][1]]
            role = {}
            for n, g in gaps:
                for k, r in ((g - 2, "second before"), (g - 1, "before"), (g, "after")):
                    if k >= 0:
                        role.setdefault((n, k), r)
            for n, row in enumerate(rows):
                for k, word in enumerate(row["words"]):
                    running += 1
                    if not readable(word):
                        continue
                    where = position(k, len(row["words"]), name)
                    if (n, k) in role:
                        where = (role[n, k], k == 0, k == len(row["words"]) - 1)
                    at[n, k] = len(length)
                    page.append(p)
                    classes.append(where)
                    cell.append(cells.setdefault((p, where), len(cells)))
                    length.append(len(word[0]))
                    glyph.append(word[0][0])
                    index.append(running)
                    start.append(k == 0)
            found = []
            if name == "drawing gap":
                for n, g in gaps:
                    if g >= 2 and tied(rows[n]["words"], g - 2, g - 1):
                        found.append(((n, g - 2), (n, g - 1), (n, g)))
            else:
                for n in range(len(rows) - 1):
                    upper, lower = rows[n], rows[n + 1]
                    if upper["ends"] or lower["starts"]:
                        continue
                    a, b = len(upper["words"]), len(lower["words"])
                    if name == "line break" and a >= 3 and b >= 2 and tied(upper["words"], a - 2, a - 1):
                        found.append(((n, a - 2), (n, a - 1), (n + 1, 0)))
                    if name == "opener" and a >= 2 and b >= 3 and tied(lower["words"], 0, 1):
                        found.append(((n + 1, 1), (n + 1, 0), (n, a - 1)))
            for triple in found:
                if all(slot in at for slot in triple):
                    triples.append([at[slot] for slot in triple])
                    self.page_of_triple.append(p)
        self.triples = np.array(triples).reshape(-1, 3).T
        self.page, self.cell, self.index = map(np.array, (page, cell, index))
        self.start = np.array(start)
        self.length = np.array(length, float)
        self.glyph = np.array(glyph)
        if bare:
            for g in set(glyph):
                self.length[self.glyph == g] -= self.length[self.glyph == g].mean()
        self.order = np.argsort(self.cell, kind="stable")
        mean = np.bincount(self.page, self.length) / np.maximum(np.bincount(self.page), 1)
        centered = self.length - mean[self.page]
        of_class = {}
        for where, value in zip(classes, centered):
            of_class.setdefault(where, []).append(value)
        of_class = {where: np.mean(v) for where, v in of_class.items()}
        self.offset = mean[self.page] + np.array([of_class[where] for where in classes])

    def shuffles(self, rng, draws):
        """Index arrays that exchange the words within page and position."""
        out = np.empty((draws, len(self.cell)), np.int32)
        for d in range(draws):
            out[d, np.argsort(self.cell + rng.random(len(self.cell)) * .999999)] = self.order
        return out


def test(view, x, shuffles):
    """W and X against the exchange null, as correlations, with one-sided p values."""
    partner, shared, across = view.triples
    rows = {k: np.vstack([x[i], x[shuffles[:, i]]]) - view.offset[i]
            for k, i in zip("psa", (partner, shared, across))}
    out = {}
    for name, other in (("W", "p"), ("X", "a")):
        s = (rows["s"] * rows[other]).mean(1)
        scale = np.sqrt(np.mean(rows["s"][0] ** 2) * np.mean(rows[other][0] ** 2))
        out[name] = float((s[0] - s[1:].mean()) / scale)
        out["p" + name] = float((1 + np.sum(s[1:] >= s[0] - 1e-12)) / len(s))
    return out


def call(got):
    if got["pW"] > ALPHA:
        return "untestable"
    if got["X"] <= got["W"] / 3 and got["pX"] > ALPHA:
        return "resets"
    if got["X"] >= 2 * got["W"] / 3 and got["pX"] <= ALPHA:
        return "carries"
    return "undecided"


def plant(view, kind, weight, rng):
    """Exchanged words re-ordered so neighbors are alike: over the running text, or line by line."""
    x = view.length[view.shuffles(rng, 1)[0]]
    if kind == "nothing":
        return x
    left, fresh = rng.standard_normal((2, view.index.max() + 2))
    before = left[view.index]
    if kind == "line only":
        before = np.where(view.start, fresh[view.index], before)
    score = np.sqrt(weight) * (before + left[view.index + 1]) / np.sqrt(2)
    score += np.sqrt(1 - weight) * rng.standard_normal(len(x))
    out = np.empty_like(x)
    out[np.lexsort((score, view.cell))] = x[np.lexsort((x, view.cell))]
    return out


def calibrate(view, shuffles, seed):
    """The weight that gives the planted text-level tie a mean W of TARGET."""
    low, high = 0., 1.
    for _ in range(14):
        mid, rng = (low + high) / 2, np.random.default_rng(seed)
        got = np.mean([test(view, plant(view, "text", mid, rng), shuffles[:200])["W"] for _ in range(40)])
        low, high = (mid, high) if got < TARGET else (low, mid)
    return mid


def stream(*parts):
    return np.random.default_rng(Random(" ".join(map(str, (SEED, *parts)))).getrandbits(64))


def lines_of(ivtff, name):
    return (ivtff / t.FILES[name]).read_bytes().decode("latin-1").splitlines()


def counts(ivtff, out):
    result = {}
    for reading in t.FILES:
        pages = read(lines_of(ivtff, reading), "B")
        rows = [r for page in pages for r in page]
        continuing = sum(not a["ends"] and not b["starts"] for page in pages for a, b in zip(page, page[1:]))
        result[reading] = {"pages": len(pages), "lines": len(rows), "continuing line pairs": continuing,
                           "gaps": sum(a[1] != b[1] for r in rows for a, b in zip(r["words"], r["words"][1:]))}
        for name in VIEWS:
            view = View(pages, name)
            result[reading][f"{name} units"] = view.triples.shape[1]
            result[reading][f"{name} pages"] = len(set(view.page_of_triple))
    print(json.dumps(result, indent=1))
    t.save(out, "counts", result)


def gate(ivtff, out):
    view = View(read(lines_of(ivtff, "ZL"), "B"), "line break")
    shuffles = view.shuffles(stream("null"), DRAWS)
    weight = calibrate(view, shuffles, Random(f"{SEED} pilot").getrandbits(64))
    result = {"runs": RUNS, "target": TARGET, "weight": weight, "units": view.triples.shape[1], "arms": {}}
    for kind in ("text", "line only", "nothing"):
        rng = stream(kind)
        got = [test(view, plant(view, kind, weight, rng), shuffles) for _ in range(RUNS)]
        calls = [call(g) for g in got]
        result["arms"][kind] = {
            "W": float(np.mean([g["W"] for g in got])), "X": float(np.mean([g["X"] for g in got])),
            "W calls": sum(g["pW"] <= ALPHA for g in got),
            **{c: calls.count(c) for c in ("resets", "carries", "undecided", "untestable")}}
    arms = result["arms"]
    result["pass"] = (arms["text"]["carries"] >= RIGHT and arms["text"]["resets"] <= WRONG
                      and arms["line only"]["resets"] >= RIGHT and arms["line only"]["carries"] <= WRONG
                      and arms["nothing"]["W calls"] <= WRONG)
    print(json.dumps(result, indent=1))
    t.save(out, "gate", result)


def score(ivtff, out):
    path = out / "gate.json"
    t.check(path.exists() and json.loads(path.read_text())["pass"], "the gate has not passed")
    result = {}
    for reading in t.FILES:
        pages = read(lines_of(ivtff, reading), "B")
        for name, bare in (*((v, False) for v in VIEWS), ("line break", True)):
            view = View(pages, name, bare)
            label = f"{name}, first glyph removed" if bare else name
            got = test(view, view.length, view.shuffles(stream("null", reading, label), DRAWS))
            result[f"{reading}, {label}"] = {"units": view.triples.shape[1], **got, "call": call(got)}
    result["verdict"] = result["ZL, line break"]["call"]
    print(json.dumps(result, indent=1))
    t.save(out, "score", result)


def fixture(ivtff, out):
    text = ["<f1r>  <! $L=B>",
            "<f1r.1,@P0>  <%>aa.bb.cc.dd", "<f1r.2,+P0>  ee.ff,gg.hh", "<f1r.3,+P0>  ii.jj.<->kk.ll<$>",
            "<f1r.4,+P0>  <%>mm.nn.oo", "<f1r.5,+P0>  pp.q?.rr<$>"]
    pages = read(text, "B")
    at = lambda view: [tuple(int(view.index[i]) for i in triple) for triple in view.triples.T]
    got = {name: at(View(pages, name)) for name in VIEWS}
    t.check(got["line break"] == [(3, 4, 5), (7, 8, 9), (14, 15, 16)], f"line break {got['line break']}")
    t.check(got["opener"] == [(6, 5, 4), (10, 9, 8)], f"opener {got['opener']}")
    t.check(got["drawing gap"] == [(9, 10, 11)], f"gap {got['drawing gap']}")

    pages = read(t.made_up(Random(SEED), 80, 24, False), "B")
    view = View(pages, "line break")
    moved = view.shuffles(stream("fixture"), 1)[0]
    total = lambda v: np.bincount(view.cell, v)
    t.check(np.array_equal(total(view.length[moved]), total(view.length)), "an exchange left its cell")
    shuffles = view.shuffles(stream("fixture null"), DRAWS)
    mixed = read(["<f1r>  <! $L=B>", "<f1r.1,@P0>  <%>aaa.a.bb.bbbb.aa<$>"], "B")
    bare = View(mixed, "line break", bare=True).length
    t.check(np.allclose(bare, [1, -1, -1, 1, 0]), f"first glyph removal {bare}")
    result = {}
    for kind in ("text", "line only"):
        rng = stream("fixture", kind)
        got = [test(view, plant(view, kind, .9, rng), shuffles) for _ in range(20)]
        result[kind] = {k: float(np.mean([g[k] for g in got])) for k in ("W", "X")}
    t.check(result["text"]["W"] > .25 and result["text"]["X"] > .25, f"text plant {result}")
    t.check(result["line only"]["W"] > .25 and abs(result["line only"]["X"]) < .05, f"line plant {result}")
    got = {(W, X, pX): call({"W": W, "pW": .001, "X": X, "pX": pX})
           for W, X, pX in ((.09, .02, .2), (.09, .07, .001), (.09, .04, .02), (.09, .02, .03))}
    t.check(list(got.values()) == ["resets", "carries", "undecided", "undecided"], f"calls {got}")
    t.check(call({"W": .02, "pW": .2, "X": 0, "pX": .5}) == "untestable", "untestable")
    t.save(out, "fixture", result)
    print("fixture pass", result)


def main():
    t.check(len(sys.argv) == 4 and sys.argv[3] in ("count", "fixture", "gate", "score"), __doc__)
    ivtff, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    {"count": counts, "fixture": fixture, "gate": gate, "score": score}[sys.argv[3]](ivtff, out)


if __name__ == "__main__":
    main()
