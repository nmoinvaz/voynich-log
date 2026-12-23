"""T978: judge the recount against T949's published numbers, under T949's code convention.

usage: python3 -I -B t978_compare.py DATA_DIR RECOUNT_DIR SCORE_JSON OUT_DIR [DRAWS]
"""
import csv
import json
import math
import os
import random
import re
import sys
from collections import defaultdict
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t978_recount as R

FIRST = dict(any_count=True, keep_apostrophe=True, space_ignored=True, all_tags=True,
             bare_bracket=True, comment_free_opener=True)
CODE = dict.fromkeys(FIRST, False)
FILES = dict((cell, (file, language)) for cell, file, language in R.CELLS)
STEPS = (
    ("any_count", "count of g in a placebo pair",
     "A has as many as L, B as many as S", "any k in A, k - 1 in B"),
    ("keep_apostrophe", "apostrophe in a word", "removed", "kept, so the word is never a form"),
    ("space_ignored", "blank inside the locus text", "splits words", "ignored"),
    ("all_tags", "tags other than <!> <-> <~> <%> <$>", "kept in the word", "removed"),
    ("bare_bracket", "bracket with no colon", "kept in the word", "brackets removed"),
    ("comment_free_opener", "where <%> is looked for", "the raw text", "the text without comments"),
)
SAME = (
    ("forms and their counts n", "slot words of the page only"),
    ("a unit reached by deleting at two places", "counted once"),
    ("d for a pair", "n uncapped; only the match key is capped at 4"),
    ("V", "mean over units, pooled across pages"),
    ("sd", "ddof 0"),
    ("page language", "$L of each file's own page header"),
)
# T949's README: V to 4 decimals, units and left-out pairs.
README = {"ZL3b_B": ("+0.0038", 5281, 443), "IT2a_B": ("-0.0004", 5095, 387),
          "ZL3b_A": ("+0.0061", 1715, 253)}


def words(text, c):
    text = re.sub(r"<!.*?>", "", text).replace("<->", ".").replace("<~>", "")
    text = re.sub(r"<[^>]*>" if c["all_tags"] else r"<[%$]>", "", text)
    colon = "?" if c["bare_bracket"] else ""
    text = re.sub(r"\[([^:\]]*)(?::[^\]]*)%s\]" % colon, r"\1", text)
    text = re.sub(r"[{}]" if c["keep_apostrophe"] else r"[{}']", "", text)
    if c["space_ignored"]:
        text = re.sub(r"\s", "", text)
    return [w for w in re.split(r"[.,\s]+", text) if w]


def loci(path):
    """(line number, page, locus text, language of the page) for every P locus."""
    language = {}
    with open(path, encoding="utf-8") as handle:
        for line_no, line in enumerate(handle.read().split("\n"), 1):
            line = line.rstrip("\r")
            if line.startswith("#"):
                continue
            head = R.HEADER.match(line)
            if head:
                value = re.search(r"\$L=([^\s>]+)", head[2])
                language[head[1]] = (value[1] if value else "", line_no)
                continue
            m = R.LOCUS.match(line)
            if m and m[4].startswith("P"):
                yield line_no, m[1], m[5], language[m[1]]


def line_slots(text, c):
    seen = re.sub(r"<!.*?>", "", text) if c["comment_free_opener"] else text
    return [] if "<%>" in seen else words(text, c)[1:-1]


def build(data_dir, cell, c):
    file, language = FILES[cell]
    slots, header = defaultdict(list), {}
    for _, page, text, (lang, line) in loci(os.path.join(data_dir, file + ".txt")):
        if lang == language:
            slots[page] += line_slots(text, c)
            header[page] = line
    pages = [(p, (language, header[p], s)) for p, s in slots.items() if len(s) >= 2]
    built, units, left = R.cell_units(pages, not c["any_count"])
    v = R.mean(u[1] - u[2] for u in units)
    glyphs = {}
    for glyph in sorted({u[0] for u in units}):
        own = [u[1] - u[2] for u in units if u[0] == glyph]
        rest = [u[1] - u[2] for u in units if u[0] != glyph]
        glyphs[glyph] = (len(own), R.mean(own), R.mean(rest))
    return {"pages": len(pages), "slots": sum(b[2] for b in built), "units": len(units),
            "left": left, "pairs": len(units) + left, "V": v,
            "X": R.mean(u[1] for u in units), "placebo": R.mean(u[2] for u in units),
            "glyphs": glyphs, "built": built}


def shuffle(cell, result, draws):
    nulls = [R.Null(page, found, result["units"])
             for _, _, _, page, found, _ in result["built"] if found]
    v = float(result["V"])
    assert math.isclose(sum(n.value(n.first) for n in nulls), v, abs_tol=1e-9), cell
    rnd = random.Random("978:" + cell).random
    values = [sum(n.draw(rnd) for n in nulls) for _ in range(draws)]
    centre = sum(values) / draws
    sd = math.sqrt(sum((x - centre) ** 2 for x in values) / draws)
    p = (1 + sum(abs(x) >= abs(v) - 1e-12 for x in values)) / (draws + 1)
    return centre, sd, p


class Related(R.Page):
    """Negative control: the placebo pool keeps the deletion pairs."""

    def __init__(self, *args):
        super().__init__(*args)
        self.near = defaultdict(list)


def read_rows(path):
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


class Score:
    def __init__(self, path):
        with open(path, encoding="utf-8") as handle:
            text = handle.read()
        self.lines = text.split("\n")
        self.cells = json.loads(text, parse_float=str)["cells"]

    def at(self, *keys):
        line = 0
        for key in keys:
            line = next(i for i in range(line, len(self.lines))
                        if self.lines[i].lstrip().startswith('"%s":' % key))
        return "results/t949/score.json:%d" % (line + 1)


def main(data_dir, recount_dir, score_path, out_dir, draws="10000"):
    R.below_normal()
    os.makedirs(out_dir, exist_ok=True)
    draws = int(draws)
    score = Score(score_path)
    code = {cell: build(data_dir, cell, CODE) for cell in FILES}
    first = {cell: build(data_dir, cell, FIRST) for cell in FILES}
    null = {}
    for cell in FILES:
        null[cell] = shuffle(cell, code[cell], draws)
        print(cell, "units", code[cell]["units"], "left", code[cell]["left"],
              "V", R.places(code[cell]["V"], 5), "sd %.5f" % null[cell][1], flush=True)

    checks, deciding = [], []

    def check(name, file, results, decides):
        """results: (passed, case cited on failure)."""
        cases = [case for passed, case in results if not passed]
        checks.append((name, file, len(results), len(cases), "yes" if decides else "no",
                       ";".join(cases)))
        if decides:
            deciding.append(not cases)

    recorded = {(r["cell"], r["page"]): r for r in read_rows(os.path.join(recount_dir, "pages.csv"))}
    mine_first = {(cell, b[0]): b for cell in FILES for b in first[cell]["built"]}
    check("the first-pass switches rebuild the recount's pages", "results/t978/pages.csv",
          [(key in mine_first and key in recorded
            and (mine_first[key][2], len(mine_first[key][4]), mine_first[key][5])
            == tuple(int(recorded[key][k]) for k in ("slots", "units", "left_out")), ":".join(key))
           for key in sorted(set(recorded) | set(mine_first))], False)

    for cell, (file, language) in FILES.items():
        name = file.split("-")[0] + " " + language
        source = "dl/ivtff/%s.txt" % file
        theirs, mine = score.cells[name], code[cell]
        v4, units, left = README[cell]
        check(cell + " units", source,
              [(mine["units"] == units == theirs["units"], score.at(name, "units"))], True)
        check(cell + " left out", source,
              [(mine["left"] == left == theirs["pairs"] - theirs["units"],
                score.at(name, "pairs"))], True)
        check(cell + " V to 4 decimals", source,
              [(R.places(mine["V"], 4) == v4 == R.places(Fraction(theirs["V"]), 4),
                score.at(name, "V"))], True)
        sd = Fraction(theirs["sd"])
        check(cell + " sd within 15%", source,
              [(abs(Fraction(null[cell][1]) - sd) <= sd * 15 / 100, score.at(name, "sd"))], True)
        check(cell + " pages and slots", source,
              [(mine[k] == theirs[k], score.at(name, k)) for k in ("pages", "slots")], False)
        check(cell + " X, placebo and V to 5 decimals", source,
              [(Fraction(R.places(mine[k], 5)) == Fraction(theirs[k]), score.at(name, k))
               for k in ("X", "placebo", "V")], False)
        by = theirs["by_glyph"]
        rows = []
        for glyph in sorted(set(by) | set(mine["glyphs"])):
            ok = glyph in by and glyph in mine["glyphs"]
            if ok:
                u, own, rest = mine["glyphs"][glyph]
                ok = (u == by[glyph]["units"]
                      and Fraction(R.places(own, 5)) == Fraction(by[glyph]["V"])
                      and Fraction(R.places(rest, 5)) == Fraction(by[glyph]["V_without"]))
            rows.append((ok, score.at(name, "by_glyph", glyph) if glyph in by else glyph))
        check(cell + " units, V and V without, by dropped glyph", source, rows, False)

        pages = {b[0]: b for b in mine["built"]}
        for label, key, at in (("units", "units", 4), ("left out", "left_out", 5)):
            results = []
            for page, built in pages.items():
                row = recorded.get((cell, page))
                value = len(built[at]) if at == 4 else built[at]
                results.append((row is not None and int(row[key]) == value,
                                "%s:%d" % (source, built[1])))
            check("%s first pass, %s by page" % (cell, label), source, results, False)
        check(cell + " first pass, units, left out and V", source,
              [(first[cell]["units"] == units, score.at(name, "units")),
               (first[cell]["left"] == left, score.at(name, "pairs")),
               (R.places(first[cell]["V"], 4) == v4, score.at(name, "V"))], False)

    kept, R.Page = R.Page, Related
    caught = []
    for cell in FILES:
        mutant = build(data_dir, cell, CODE)
        v4, units, left = README[cell]
        caught += [mutant["units"] != units, mutant["left"] != left,
                   R.places(mutant["V"], 4) != v4]
    R.Page = kept
    check("control: placebo pool that keeps deletion pairs is caught, %d of %d comparisons fail"
          % (sum(caught), len(caught)), "dl/ivtff",
          [(any(caught), "no check failed")], True)

    unstated = []
    for switch, step, theirs, mine in STEPS:
        flipped = dict(CODE, **{switch: True})
        cells = {cell: build(data_dir, cell, flipped) for cell in FILES}
        lines = []
        if switch != "any_count":
            for file in ("ZL3b-n", "IT2a-n"):
                for line_no, _, text, (lang, _) in loci(os.path.join(data_dir, file + ".txt")):
                    used = lang in [l for f, l in FILES.values() if f == file]
                    if used and line_slots(text, CODE) != line_slots(text, flipped):
                        lines.append("dl/ivtff/%s.txt:%d" % (file, line_no))
        effect = ["%d/%d/%s" % (r["units"], r["left"], R.places(r["V"], 4))
                  for r in cells.values()]
        unstated.append((step, theirs, mine, *effect, len(lines), ";".join(lines)))
    base = ["%d/%d/%s" % (r["units"], r["left"], R.places(r["V"], 4)) for r in code.values()]
    unstated += [(step, value, "same", *base, 0, "") for step, value in SAME]

    R.write(out_dir, "code_reading.csv",
            ("cell", "pages", "slots", "units", "left_out", "V", "placebo_mean", "X", "null_mean",
             "sd", "p", "bound", "draws"),
            [(cell, r["pages"], r["slots"], r["units"], r["left"], R.places(r["V"], 8),
              R.places(r["placebo"], 8), R.places(r["X"], 8), "%.6f" % null[cell][0],
              "%.6f" % null[cell][1], "%.4f" % null[cell][2],
              "%.4f" % (abs(float(r["V"])) + 1.96 * null[cell][1]), draws)
             for cell, r in code.items()])
    R.write(out_dir, "checks.csv", ("check", "file", "compared", "failed", "decides", "cases"),
            checks)
    R.write(out_dir, "unstated.csv",
            ("step", "T949_code", "first_pass", *("%s_units/left/V" % c for c in FILES),
             "lines_changed", "lines"), unstated)
    print("deciding checks", len(deciding), "failed", deciding.count(False))
    print("verdict", "supported" if all(deciding) else "refuted")


if __name__ == "__main__":
    main(*sys.argv[1:])
