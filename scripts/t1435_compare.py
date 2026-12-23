"""Judge T1435. Usage: t1435_compare.py IVTFF_DIR OUTDIR"""
import csv
import os
import re
import sys
from collections import Counter
from decimal import Decimal, getcontext

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import t1435_recount as rc  # noqa: E402

ROOT = os.path.dirname(HERE)
REPORT = "results/t101_104.md"
JUDGED = "committed"
getcontext().prec = 50


def printed():
    """T104 table rows of the report as {name: (line number, lines, first, last)}."""
    rows, inside = {}, False
    with open(os.path.join(ROOT, REPORT), encoding="utf-8") as fh:
        for number, raw in enumerate(fh, 1):
            if raw.startswith("## "):
                inside = raw.startswith("## T104")
            cells = [c.strip() for c in raw.strip().strip("|").split("|")]
            if inside and len(cells) == 4 and cells[1].replace(",", "").isdigit():
                rows[cells[0]] = (number, int(cells[1].replace(",", "")),
                                  cells[2].rstrip("%"), cells[3].rstrip("%"))
    return rows


def finding_line():
    with open(os.path.join(ROOT, "findings.csv"), encoding="utf-8") as fh:
        for number, raw in enumerate(fh, 1):
            if raw.startswith("F101,"):
                return f"findings.csv:{number}", next(csv.reader([raw]))
    raise SystemExit("F101 not found")


def results(lines, opt):
    out = {}
    for language in "AB":
        n, _, first, last, cf, cl = rc.measure(lines, language, opt)
        out[language] = {"lines": n, "first": 100 * first[0], "last": 100 * last[0],
                         "cells": (cf, cl)}
    return out


def decimal_share(cells):
    ln2 = Decimal(2).ln()

    def h(counts):
        n = sum(counts.values())
        return -sum(Decimal(c) / n * ((Decimal(c) / n).ln() / ln2) for c in counts.values())

    pos, sym = Counter(), Counter()
    for (p, s), c in cells.items():
        pos[p] += c
        sym[s] += c
    return 100 * (h(sym) + h(pos) - h(cells)) / h(sym)


def call(voynich, chant):
    """T104's rule for one chant row, against the A shares."""
    bars = [float(voynich[0]), float(voynich[1])]
    values = [float(chant[0]), float(chant[1])]
    if all(v >= b / 2 for v, b in zip(values, bars)):
        return "phrase-like"
    if all(v < b / 4 for v, b in zip(values, bars)):
        return "refuted"
    return "undecided"


def checks(own, target, verdict_field):
    """[(id, location, printed, own, passed)]"""
    a, b = target["Voynich A lines"], target["Voynich B lines"]
    word = target["Chant word, phrases (barlines)"]
    neume = target["Chant neume, phrases (barlines)"]
    out = []
    for cid, lang, row in (("D1", "A", a), ("D2", "B", b)):
        out.append((cid, f"{REPORT}:{row[0]}", str(row[1]), str(own[lang]["lines"]),
                    own[lang]["lines"] == row[1]))
    for cid, lang, row, edge, col in (("D3", "A", a, "first", 2), ("D4", "A", a, "last", 3),
                                      ("D5", "B", b, "first", 2), ("D6", "B", b, "last", 3)):
        value = own[lang][edge]
        out.append((cid, f"{REPORT}:{row[0]}", row[col], f"{value:.6f}", f"{value:.1f}" == row[col]))
    ratios = [own[lang][edge] / float(word[col]) for lang in "AB"
              for edge, col in (("first", 2), ("last", 3))]
    span = f"{round(min(ratios))}-{round(max(ratios))}x"
    out.append(("D7", f"{REPORT}:{word[0]}", "3-8x", f"{min(ratios):.3f}-{max(ratios):.3f}",
                span == "3-8x"))
    shares_a = (f"{own['A']['first']:.1f}", f"{own['A']['last']:.1f}")
    got = (call(shares_a, word[2:]), call(shares_a, neume[2:]))
    out.append(("D8", finding_line()[0], f"{verdict_field}; neume refuted",
                f"word {got[0]}; neume {got[1]}", got == (verdict_field, "refuted")))
    return out


def write(path, header, rows):
    with open(path, "w", newline="\n", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def main(data, out):
    os.makedirs(out, exist_ok=True)
    path = os.path.join(data, "ZL3b-n.txt")
    target = printed()
    verdict_field = finding_line()[1][3]
    lines = {name: rc.read_lines(path, opt) for name, opt in rc.NAMED.items()}
    own = {name: results(lines[name], opt) for name, opt in rc.NAMED.items()}

    rows, cases = [], []
    for name in rc.NAMED:
        for cid, where, want, got, ok in checks(own[name], target, verdict_field):
            role = "judged" if name == JUDGED else "beside"
            rows.append((cid, name, role, where, want, got, "pass" if ok else "FAIL"))
            if ok:
                continue
            language = "A" if cid in ("D1", "D3", "D4") else "B"
            mine = {r[3]: r[2] for r in lines[name] if r[0] == language}
            ref = {r[3]: r[2] for r in lines[JUDGED] if r[0] == language}
            for number in sorted(set(mine) | set(ref)):
                if mine.get(number) != ref.get(number):
                    kind = ("extra line" if number not in ref else
                            "missing line" if number not in mine else "different words")
                    cases.append((name, cid, f"ZL3b-n.txt:{number}", kind))

    word = target["Chant word, phrases (barlines)"]
    quarter = float(target["Voynich A lines"][2]) / 4
    rows.append(("N1", JUDGED, "note", finding_line()[0], "chant words fall between the bars",
                 f"first {word[2]} against a quarter of A {quarter:.3f}",
                 "below quarter" if float(word[2]) < quarter else "between"))

    neume = target["Chant neume, phrases (barlines)"]
    ratios = [own[JUDGED][lang][edge] / float(neume[col]) for lang in "AB"
              for edge, col in (("first", 2), ("last", 3))]
    rows.append(("N2", JUDGED, "note", f"{REPORT}:{neume[0]}", "3-8x chant phrase values",
                 f"over neume phrases {min(ratios):.1f}-{max(ratios):.1f}x", "outside 3-8x"
                 if round(max(ratios)) > 8 else "inside"))

    for name in ("committed", "logged"):
        for language in "AB":
            for i, edge in enumerate(("first", "last")):
                exact = decimal_share(own[name][language]["cells"][i])
                value = own[name][language][edge]
                agree = abs(exact - Decimal(value)) < Decimal("1e-9")
                margin = Decimal("0.05") - abs(exact - exact.quantize(Decimal("0.1")))
                rows.append((f"X-{language}-{edge}", name, "precision", "", f"{value:.9f}",
                             f"{exact:.9f} margin {margin:.4f}", "pass" if agree else "FAIL"))

    perturbed = {"D1": ("Voynich A lines", 1, 1515), "D3": ("Voynich A lines", 2, "2.6"),
                 "D6": ("Voynich B lines", 3, "2.5")}
    for cid, (row_name, col, bad) in perturbed.items():
        wrong = dict(target)
        cells = list(wrong[row_name])
        cells[col] = bad
        wrong[row_name] = tuple(cells)
        caught = not {c[0]: c[4] for c in checks(own[JUDGED], wrong, verdict_field)}[cid]
        rows.append((f"NEG-{cid}", JUDGED, "control", "", f"perturbed {bad}", "",
                     "pass" if caught else "FAIL"))

    write(os.path.join(out, "checks.csv"),
          ["check", "reading", "role", "printed_at", "printed", "own", "result"], rows)
    write(os.path.join(out, "cases.csv"), ["reading", "check", "file_line", "difference"], cases)

    base = rc.NAMED[JUDGED]
    table = []
    for name, opt in rc.variants(base):
        if name == "base":
            continue
        got = results(rc.read_lines(path, opt), opt)
        failed = [c[0] for c in checks(got, target, verdict_field) if not c[4]]
        table.append((name, got["A"]["lines"], got["B"]["lines"],
                      *(f"{got[lang][e]:.3f}" for lang in "AB" for e in ("first", "last")),
                      " ".join(failed)))
    write(os.path.join(out, "unstated.csv"),
          ["one_step_from_judged", "lines_A", "lines_B", "A_first", "A_last", "B_first",
           "B_last", "fails"], table)
    bad = [r for r in rows if r[2] in ("judged", "control", "precision") and r[6] != "pass"]
    print("verdict:", "supported" if not bad else "refuted")
    for r in rows:
        print(*r, sep=" | ")


if __name__ == "__main__":
    main(*sys.argv[1:3])
