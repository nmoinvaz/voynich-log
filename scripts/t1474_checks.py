#!/usr/bin/env python3
"""T1474: compare T412b's reports and F444 with the recount. Usage: t1474_checks.py RUNDIR OUT.csv CALLS.csv."""
import collections
import csv
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORT, COMMON = "results/t412b/t412b.md", "results/t412b2/t412b2.md"
rows = []


def load(rundir):
    got = {}
    for path in sorted(Path(rundir).glob("*.csv")):
        for r in csv.DictReader(open(path)):
            got[r["cell"], r["name"]] = r
    return got


def add(name, target, own, tol, ok, deciding, where):
    rows.append([name, target, own, tol, "pass" if ok else "FAIL", "yes" if deciding else "no", where])


def exact(name, target, own, where, deciding=True):
    add(name, target, own, "exact", str(target) == str(own), deciding, where)


def draw(name, target, own, se_t, se_o, half_digit, where, deciding=True):
    tol = 4 * math.hypot(se_t, se_o) + half_digit
    add(name, target, f"{own:.6f}", f"{tol:.6f}", abs(float(target) - own) <= tol, deciding, where)


def num(got, cell, name, column="value"):
    return float(got[cell, name][column])


def share_row(got, cell, name, target, where, deciding=True, target_draws=100):
    r = got[cell, name]
    draw(f"{cell} {name}", target, float(r["value"]), float(r["sd"]) / math.sqrt(target_draws), float(r["se"]),
         .0005, where, deciding)


def end_row(got, cell, name, target, where, deciding=True):
    r = got[cell, name]
    draw(f"{cell} {name}", target, float(r["value"]), float(r["sd"]), float(r["se"]), .0005, where, deciding)


def table(path):
    for n, line in enumerate((ROOT / path).read_text().splitlines(), 1):
        if line.startswith("|") and not line.startswith(("|---", "| Text")):
            yield f"{path}:{n}", [c.strip() for c in line.strip("|").split("|")]


def interval_text(text):
    return re.match(r"(-?[\d.]+) \((-?[\d.]+) to (-?[\d.]+)\)", text).groups()


def cell_name(text):
    text = text.replace("Voynich ", "")
    return {"Timm generator": "Timm", "Naibbe cipher": "Naibbe"}.get(text, text)


def report(got):
    natural = [float(r["value"]) for (c, n), r in got.items()
               if n == "R" and c.split()[0] in ("Latin", "Italian", "German")]
    half = num(got, "redrawn half", "R at T412b's redraw seed")
    mean_half = num(got, "redrawn half", "R")
    free = num(got, "redrawn all", "R at T412b's redraw seed")
    calls, mean_calls = {}, {}
    found = collections.defaultdict(list)
    for where, cols in table(REPORT):
        first = cols[0]
        if first.startswith("Latin,"):
            cell = "redrawn all" if "all runs" in first else "redrawn half"
            r = got[cell, "R"]
            draw(f"{cell} R", cols[-1], float(r["value"]), float(r["sd"]), float(r["se"]), .0005, where)
        elif len(cols) == 5:
            cell = f"{first} {cols[1]}"
            found[first].append(cols[1])
            exact(f"{cell} runs", cols[2], got[cell, "runs"]["value"], where)
            exact(f"{cell} shares", cols[3], got[cell, "shares"]["value"], where)
            r, low, high = interval_text(cols[4])
            share_row(got, cell, "R", r, where)
            end_row(got, cell, "low", low, where)
            end_row(got, cell, "high", high, where)
        elif len(cols) == 6 and " to " in cols[4]:
            cell = f"{cell_name(first)} {cols[1]}"
            exact(f"{cell} runs", cols[2], got[cell, "runs"]["value"], where)
            exact(f"{cell} shares", cols[3], got[cell, "shares"]["value"], where)
            r, low, high = interval_text(cols[4])
            share_row(got, cell, "R", r, where)
            end_row(got, cell, "low", low, where)
            end_row(got, cell, "high", high, where)
            if cols[5] != "descriptive":
                value = num(got, cell, "R")
                call = "spelled" if value >= min(natural) else "counted" if value <= half else "partly free"
                exact(f"{cell} reading", cols[5], call, where)
                calls[tuple(cell.split())] = call
                call = "spelled" if value >= min(natural) else "counted" if value <= mean_half else "partly free"
                exact(f"{cell} reading, bar = mean of 100 redraws", cols[5], call, where, False)
                mean_calls[tuple(cell.split())] = call
        elif len(cols) == 6:
            cell = f"explore {first} {cols[1]}"
            for name, text in zip(("last word", "next first", "prev last", "page"), cols[2:]):
                bits, z = re.match(r"([+-][\d.]+) \((-?[\d.]+)\)", text).groups()
                b = got[cell, f"{name} bits"]
                draw(f"{cell} {name} bits", bits, float(b["value"]), float(b["sd"]) / math.sqrt(40),
                     float(b["se"]), .00005, where, False)
                own = num(got, cell, f"{name} z")
                draw(f"{cell} {name} z", z, own, math.sqrt((1 + own * own / 2) / 40),
                     num(got, cell, f"{name} z", "se"), .05, where, False)
    for name in ("Latin", "Italian", "German"):
        exact(f"{name} letters tested", " ".join(found[name]), got[name, "letters"]["value"], f"{REPORT}:9")

    text = (ROOT / REPORT).read_text().splitlines()
    for n, line in enumerate(text, 1):
        where = f"{REPORT}:{n}"
        if line.startswith("Lowest natural R"):
            lowest = min((r for (c, x), r in got.items()
                          if x == "R" and c.split()[0] in ("Latin", "Italian", "German")),
                         key=lambda r: float(r["value"]))
            draw("lowest natural R", "0.580", float(lowest["value"]), float(lowest["sd"]) / 10,
                 float(lowest["se"]), .0005, where)
            gate = free <= .05 and min(natural) >= .5 and free < half < min(natural)
            exact("control gate", "pass", "pass" if gate else "FAIL", where)
        if line.startswith("Transcription check"):
            for g, rate, total in re.findall(r"([ei]) (\d\.\d+) of (\d+)", line):
                exact(f"agree {g} words", total, got[f"agree {g}", "pairs"]["value"], where)
                exact(f"agree {g} rate", rate, f"{num(got, f'agree {g}', 'rate'):.3f}", where)
        if line.startswith("Verdict:"):
            for g, lang, call in re.findall(r"([ei]) ([AB]): ([a-z ]+)", line):
                for table_, suffix, deciding in ((calls, "", True), (mean_calls, ", bar = mean of 100 redraws", False)):
                    a, b = table_["ZL", lang, g], table_["IT", lang, g]
                    exact(f"verdict {g} {lang}{suffix}", call, a if a == b else "undecided", where, deciding)


def common(got):
    for where, cols in table(COMMON):
        cell = f"common {cell_name(cols[0])} {cols[1]}"
        exact(f"{cell} runs", cols[2], got[cell, "runs"]["value"], where, False)
        exact(f"{cell} kept", cols[3], f"{num(got, cell, 'kept'):.2f}", where, False)
        share_row(got, cell, "R all", cols[4], where, False)
        r, low, high = interval_text(cols[5])
        share_row(got, cell, "R", r, where, False)
        end_row(got, cell, "low", low, where, False)
        end_row(got, cell, "high", high, where, False)


def finding(got):
    lines = (ROOT / "findings.csv").read_text().splitlines()
    where = f"findings.csv:{next(n for n, l in enumerate(lines, 1) if l.startswith('F444,'))}"

    def ends(label, cells, low, high, name="R", draws=100, deciding=True, digits=2):
        values = sorted((got[c, name] for c in cells), key=lambda r: float(r["value"]))
        for end, target, r in (("lowest", low, values[0]), ("highest", high, values[-1])):
            draw(f"F444 {label} {end}", target, float(r["value"]), float(r["sd"]) / math.sqrt(draws),
                 float(r["se"]), .5 * 10 ** -digits, where, deciding)

    voynich = [f"{t} {a} {{}}" for t in ("ZL", "IT") for a in "AB"]
    natural = sorted({c for c, n in got if n == "letters"})
    cells = [f"{lang} {g}" for lang in natural for g in got[lang, "letters"]["value"].split()]
    ends("e frame share", [v.format("e") for v in voynich], ".13", ".17")
    ends("i frame share", [v.format("i") for v in voynich], ".09", ".14")
    ends("natural", cells, ".58", ".77")
    ends("Timm", ["Timm e", "Timm i"], ".09", ".10")
    ends("Naibbe", ["Naibbe e", "Naibbe i"], ".24", ".27")
    for label, cell, target, digits in (("half redrawn", "redrawn half", ".124", 3),
                                        ("all redrawn", "redrawn all", "-.004", 3),
                                        ("half redrawn, text", "redrawn half", ".12", 2)):
        r = got[cell, "R"]
        draw(f"F444 {label}", target, float(r["value"]), float(r["sd"]), float(r["se"]), .5 * 10 ** -digits, where)
    for g, target in (("e", "0.3"), ("i", "1.8")):
        exact(f"F444 disagreement {g} %", target, f"{100 * num(got, f'agree {g}', 'rate'):.1f}", where)
    ends("common natural", [f"common {c}" for c in cells], ".63", ".94", deciding=False)
    ends("common e", [f"common {v.format('e')}" for v in voynich], ".18", ".20", deciding=False)
    ends("common i", [f"common {v.format('i')}" for v in voynich], ".08", ".10", deciding=False)
    zl, it = num(got, "agree i", "zl_longer"), num(got, "agree i", "it_longer")
    exact("F444 caveat ZL longer", "52", f"{zl:.0f}", where, False)
    exact("F444 caveat IT longer", "19", f"{it:.0f}", where, False)
    exact("F444 caveat differing", "71", f"{zl + it:.0f}", where, False)


def calls(got, out):
    """Each verdict under every one of the recount's redraws taken as the "counted" bar."""
    bars = [float(x) for x in got["redrawn half", "draws"]["value"].split()]
    with open(out, "w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["glyph", "language", "R ZL", "R IT", "partly free", "undecided", "counted"])
        for g in "ei":
            for lang in "AB":
                zl, it = (num(got, f"{t} {lang} {g}", "R") for t in ("ZL", "IT"))
                writer.writerow([g, lang, f"{zl:.6f}", f"{it:.6f}",
                                 sum(min(zl, it) > b for b in bars) / len(bars),
                                 sum(min(zl, it) <= b < max(zl, it) for b in bars) / len(bars),
                                 sum(max(zl, it) <= b for b in bars) / len(bars)])


def main():
    got = load(sys.argv[1])
    report(got)
    common(got)
    finding(got)
    calls(got, sys.argv[3])
    with open(sys.argv[2], "w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["name", "T412", "recount", "tolerance", "pass", "deciding", "source"])
        writer.writerows(rows)
    total = collections.Counter((r[5], r[4]) for r in rows)
    for key in sorted(total):
        print(f"deciding={key[0]} {key[1]}: {total[key]}")
    for r in rows:
        if r[4] == "FAIL":
            print(*r, sep=" | ")


main()
