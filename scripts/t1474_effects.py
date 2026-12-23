#!/usr/bin/env python3
"""T1474: put one unstated step back to the plan's choice at a time. Usage: t1474_effects.py OUT.csv."""
import collections
import csv
import difflib
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1474_code as code  # noqa: E402
import t1474_count as plan  # noqa: E402

CONTROLS = (("Latin", "r"), ("Italian", "l"), ("German", "n"))


def all_runs(lines, letter):
    pattern = re.compile(re.escape(letter) + "+")
    return [(page, w[:m.start()] + "#" + w[m.end():], min(len(m[0]), 4), 0, 0)
            for page, _, words in lines for w in words for m in pattern.finditer(w)]


def pour(words, layout):
    words = iter(words)
    return [(page, lang, [next(words) for _ in old]) for page, lang, old in layout]


def accented(name):
    raw = (plan.DL / "bible" / f"{name}.xml").read_text(encoding="utf-8")
    for seg in re.findall(r"""<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>""", raw, flags=re.S):
        yield from re.findall(r"[^\W\d_]+", code.html.unescape(seg).lower())


def measure(out, step, cell, rows):
    group = plan.Group(rows)
    r = group.share(random.Random(f"1474e:{step}:{cell}"), 1000)[0]
    out(step, cell, group.n, f"{r:.6f}")


def main():
    zl, it = code.ivtff("ZL3b-n.txt"), code.ivtff("IT2a-n.txt")
    zl_all = [(page, lang, words) for page, lang, _, words in plan.ivtff("ZL3b-n.txt")]
    voynich = list(code.voynich_cells(zl, it))
    with open(sys.argv[1], "w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["step put back", "cell", "n", "R"])

        def out(*row):
            writer.writerow(row)
            handle.flush()

        for name, g in CONTROLS:
            cell = f"{name} {g}"
            lines = code.pour(name, zl)
            measure(out, "none", cell, code.runs(lines, g))
            measure(out, "every run", cell, all_runs(lines, g))
            measure(out, "pages without A or B poured too", cell, code.runs(pour(code.bible(name), zl_all), g))
            measure(out, "accents kept", cell, code.runs(pour(accented(name), zl), g))
            measure(out, "every seg, accents kept", cell, code.runs(pour(plan.bible(name), zl), g))
        for label, part, rows in voynich:
            g = label[-1]
            measure(out, "none", label, rows)
            measure(out, "every run", label, all_runs(part, g))
        timm = [(page, "", words) for page, _, _, words in plan.timm()]
        naibbe = [(page, lang, words) for page, lang, words in
                  pour_short(plan.NAIBBE.read_text().split(), zl_all)]
        for name, words, lines in (("Timm", code.words_source(plan.TIMM, False), timm),
                                   ("Naibbe", code.words_source(plan.NAIBBE, True), naibbe)):
            for g in "ei":
                measure(out, "none", f"{name} {g}", code.runs(code.pseudo(words), g))
                measure(out, "plan's pages", f"{name} {g}", code.runs(lines, g))
        for g in "ei":
            out("none", f"agree {g}", *agreement(by_order(zl, it), g))
            out("lines matched by locus, words by difflib", f"agree {g}", *agreement(by_locus(), g))
        for label, _, rows in voynich:
            if label in ("ZL A e", "IT A i"):
                out("none", f"{label} interval half-width", 200, half_width(rows, label, 5))
                out("20 shuffles per half draw", f"{label} interval half-width", 200, half_width(rows, label, 20))
        latin = code.pour("Latin", zl)
        for step, pool in (("none", code.runs(latin, "r")), ("redraw lengths pooled over every run", all_runs(latin, "r"))):
            dist = [r[2] for r in pool]
            rng = random.Random("1474e:redraw")
            values = [plan.Group(code.runs(code.redrawn(latin, "r", dist, 0.5, rng), "r")).share(rng, 100)[0]
                      for _ in range(100)]
            out(step, "Latin r half redrawn, mean of 100", 100, f"{sum(values) / len(values):.6f}")


def half_width(rows, label, shuffles):
    rng = random.Random(f"1474e:half:{label}:{shuffles}")
    by_page = collections.defaultdict(list)
    for x in rows:
        by_page[x[0]].append(x)
    pages = list(by_page)
    draws = []
    for _ in range(200):
        sub = plan.Group([x for p in rng.sample(pages, len(pages) // 2) for x in by_page[p]])
        draws.append(sub.share(rng, shuffles)[0])
    return f"{1.96 * plan.mean_sd(draws)[1]:.6f}"


def pour_short(words, layout):
    words = iter(words)
    lines = [(page, lang, [w for _, w in zip(old, words)]) for page, lang, old in layout]
    return [l for l in lines if l[2]]


def by_order(zl, it):
    sides = [collections.defaultdict(list), collections.defaultdict(list)]
    for side, lines in zip(sides, (zl, it)):
        for line in lines:
            side[line[0]].append(line[2])
    for page, mine in sides[0].items():
        theirs = sides[1].get(page, [])
        if len(mine) == len(theirs):
            for a, b in zip(mine, theirs):
                if len(a) == len(b):
                    yield from zip(a, b)


def by_locus():
    theirs = {l[2]: l[3] for l in plan.ivtff("IT2a-n.txt")}
    for _, _, locus, words in plan.ivtff("ZL3b-n.txt"):
        other = theirs.get(locus, [])
        sm = difflib.SequenceMatcher(None, list(map(plan.collapse, words)), list(map(plan.collapse, other)),
                                     autojunk=False)
        for i, j, n in sm.get_matching_blocks():
            yield from zip(words[i:i + n], other[j:j + n])


def agreement(pairs, letter):
    total = differ = 0
    for a, b in pairs:
        x, y = (code.runs([("", "", [w])], letter) for w in (a, b))
        if x and y and x[0][1] == y[0][1]:
            total += 1
            differ += x[0][2] != y[0][2]
    return total, f"{differ / total:.6f}"


main()
