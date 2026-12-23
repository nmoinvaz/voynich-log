"""T1259: compare the recount with T725's published numbers. Usage: t1259_compare.py DL WT RUN OUT"""
import csv, math, re, sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1259_recount as R  # noqa: E402

DECIDING = ("ZL3b-B", "IT2a-B", "GC2a-B")


def rows_of(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


class Checks:
    def __init__(self):
        self.rows = []

    def add(self, scope, item, source, expected, got, ok=None, tol=""):
        ok = expected == got if ok is None else ok
        self.rows.append([scope, item, source, expected, got, tol, "pass" if ok else "FAIL"])

    def failed(self):
        return [r for r in self.rows if r[-1] == "FAIL"]


def md_rows(path):
    """(line number, section heading, cells) for every table data row."""
    head, seen = "", False
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.startswith("## "):
            head, seen = line[3:], False
        elif line.startswith("| "):
            if line.startswith("| ---"):
                seen = True
            elif seen:
                yield n, head, [c.strip() for c in line.split("|")[1:-1]]


def dash(x):
    return x if x not in ("", "-") else "—"


def tables(chk, wt, cells, words):
    by = {(r["sample"], r["cell"], r["unit"]): r for r in cells}
    first = {(r["sample"], r["cell"]): r for r in reversed(cells)}
    wby = {(r["sample"], r["cell"], r["unit"], r["word"]): r for r in words}
    seen_units, seen_words = set(), set()
    worder = {}
    for r in words:
        worder.setdefault((r["sample"], r["cell"], r["unit"]), []).append(r["word"])
    theirs = {}
    for n, head, c in md_rows(wt / "results/t725/tables.md"):
        src = f"results/t725/tables.md:{n}"
        if head.endswith("T715 reproduced"):
            samp = head.split(":")[0]
            m = first[samp, c[0]]
            scope = "decisive" if samp == "First" and c[0] in DECIDING else "beside"
            chk.add(scope, f"{samp} {c[0]} lines/pages/excess", src, " ".join(c[1:]),
                    f"{m['lines']} {m['pages']} {m['closer_excess']}")
        elif head == "Commonest opening words with each riser":
            samp, cell, unit, word = c[:4]
            m = wby.get((samp, cell, unit, word))
            theirs.setdefault((samp, cell, unit), []).append(word)
            seen_words.add((samp, cell, unit, word))
            scope = "decisive" if samp == "First" and cell in DECIDING else "beside"
            chk.add(scope, f"{samp} {cell} {unit} word {word}", src, " ".join(c[4:]),
                    f"{m['opens']} {m['expected']} {m['ratio']}" if m else "missing")
        elif head == "Without paragraph-first lines":
            cell, lines, unit = c[:3]
            m = by.get(("NoFirst", cell, unit))
            seen_units.add(("NoFirst", cell, unit))
            got = (" ".join([m["lines"], m["class"], m["opens"], m["ratio"], m["p"], m["bh_p"], dash(m["call"])])
                   if m else "missing")
            chk.add("beside", f"NoFirst {cell} {unit}", src, " ".join([lines] + c[3:]), got)
        else:
            samp, cell = head.split(" ", 1)
            unit = c[0]
            m = by.get((samp, cell, unit))
            seen_units.add((samp, cell, unit))
            got = "missing"
            if m:
                got = " ".join([m["class"], m["words"], m["opens"], m["open_share"] + "%", m["expected_share"] + "%",
                                dash(m["ratio"]), m["points"], m["length"], dash(m["p"]), dash(m["bh_p"]),
                                dash(m["call"])])
            scope = "decisive" if samp == "First" and cell in DECIDING else "beside"
            chk.add(scope, f"{samp} {cell} {unit}", src, " ".join(c[1:]), got)
    for r in cells:
        key = r["sample"], r["cell"], r["unit"]
        if key not in seen_units and (r["sample"] != "NoFirst" or r["p"]):
            chk.add("decisive" if r["sample"] == "First" and r["cell"] in DECIDING else "beside",
                    "row not in tables.md: " + " ".join(key), "results/t725/tables.md", "none", "present", False)
    for key, got in worder.items():
        scope = "decisive" if key[0] == "First" and key[1] in DECIDING else "beside"
        chk.add(scope, "word list " + " ".join(key), "results/t725/tables.md",
                " ".join(theirs.get(key, [])), " ".join(got))


def gate(chk, wt, mine, replay):
    g = {(r["sample"], r["cell"]): r for r in mine}
    rep = {(r["sample"], r["cell"]): r for r in replay}
    for n, head, c in md_rows(wt / "results/t725/gate.md"):
        src = f"results/t725/gate.md:{n}"
        samp = head.split()[0]
        cell, lines, unit, nwords, exp, added, done, found, other, noisy, verdict = c
        m, x = g[samp, cell], rep[samp, cell]
        scope = "decisive" if samp == "First" and cell in DECIDING else "beside"
        name = f"gate {samp} {cell}"
        chk.add(scope, name + " lines/unit/words/expected/added", src, " ".join([lines, unit, nwords, exp, added]),
                " ".join(m[k] for k in ("lines", "unit", "words", "expected", "added")))
        T = int(m["trials"])
        chk.add(scope, name + " completed", src, done, "20" if int(m["completed"]) == T else m["completed"])
        for label, value, hits in (("found", found, int(m["found"])), ("noisy", noisy, int(m["noisy"]))):
            q = (hits + .5) / (T + 1)
            tol, centre = 3 * math.sqrt(20 * q * (1 - q)), 20 * hits / T
            chk.add(scope, f"{name} {label} (draw)", src, value, f"{centre:.2f}", abs(int(value) - centre) <= tol,
                    f"{tol:.2f}")
            if label == "found":
                if abs(20 * q - 16) > tol:
                    call = "testable" if centre >= 16 else "untestable"
                    chk.add(scope, name + " call (draw)", src, verdict, call)
        mean, var = float(m["other_mean"]), max(float(m["other_var"]), .5 / (T + 1))
        tol = 3 * math.sqrt(20 * var)
        chk.add(scope, name + " other-risers (draw)", src, other, f"{20 * mean:.2f}", abs(int(other) - 20 * mean) <= tol,
                f"{tol:.2f}")
        chk.add("beside", name + " replay Random(725)", src, " ".join([done, found, other, noisy]),
                " ".join(x[k] for k in ("completed", "found", "other", "noisy")))


def claims(chk, wt, data, cells, extra):
    """Numbers in F817, the README and the issue, at their printed precision."""
    by = {(r["cell"], r["unit"]): r for r in cells if r["sample"] == "First"}
    f817 = next(f"findings.csv:{n}" for n, line in enumerate((wt / "findings.csv").read_text(encoding="utf-8")
                                                             .splitlines(), 1) if line.startswith("F817,"))

    def two(cell, unit, col="ratio"):
        return f"{float(by[cell, unit][col]):.2f}"

    for cell, want in zip(DECIDING, ("1.72", "1.67", "1.79")):
        chk.add("decisive", f"{cell} aiin ratio", f817, want, two(cell, "aiin"))
    for unit, want in (("ain", "1.22"), ("ar", "1.20"), ("al", "0.74"), ("y", "0.80")):
        chk.add("decisive", f"ZL3b-B {unit} ratio", f817, want, two("ZL3b-B", unit))
    zl = by["ZL3b-B", "aiin"]
    chk.add("decisive", "ZL aiin share of closing excess", f817, "+0.265 of +0.242",
            f"{float(zl['length']):+.3f} of {float(zl['closer_excess']):+.3f}")
    for cell in DECIDING:
        r = by[cell, "aiin"]
        chk.add("decisive", f"{cell} aiin carries the whole excess", "results/t725/README.md", "yes",
                "yes" if float(r["length"]) >= float(r["closer_excess"]) else "no")
        rising = [u for (c, u), x in by.items() if c == cell and x["class"] == "short" and x["call"] == "rise"]
        chk.add("decisive", f"{cell} no one-glyph unit rises", f817, "none", " ".join(rising) or "none")
        chk.add("decisive", f"{cell} y falls", f817, "fall", by[cell, "y"]["call"])
    for cell, want in zip(DECIDING, ("68 of 85", "61 of 80", "54 of 76")):
        r = by[cell, "aiin"]
        total = int(r["opens"]) - float(r["expected"])
        two_words = sum(float(x["extra"]) for x in extra
                        if x["cell"] == cell and x["unit"] == "aiin" and x["word"] in ("daiin", "saiin"))
        chk.add("decisive", f"{cell} extra aiin openers from daiin+saiin", f817 if cell == "ZL3b-B" else
                "results/t725/README.md", want, f"{two_words:.0f} of {total:.0f}")

    common = [{u for (c, u), x in by.items() if c == cell and x["call"] == "rise"} for cell in DECIDING]
    common = set.intersection(*common)
    lengths = {by["ZL3b-B", u]["class"] for u in common}
    chk.add("decisive", "long-unit habit: a long unit rises in all three and no short one", f817, "yes",
            "yes" if "long" in lengths and "short" not in lengths else "no")
    for unit, want in (("or", "1.95"), ("ol", "1.53")):
        chk.add("decisive", f"ZL3b-B {unit} rises too", f817, "rise " + want,
                by["ZL3b-B", unit]["call"] + " " + two("ZL3b-B", unit))
    listed = [float(w["ratio"]) for w in rows_of(RUN / "words.csv")
              if w["sample"] == "First" and w["cell"] in DECIDING and w["word"] in ("sol", "sar", "sain", "sor")]
    chk.add("decisive", "sol sar sain sor ratio range", f817, "3.8-7.8", f"{min(listed):.1f}-{max(listed):.1f}")
    allq = []
    for cell in DECIDING:
        c = R.Cell(R.sample(data[cell[:4]], "B", "First"))
        for w in ("qokain", "qokaiin", "okaiin"):
            opens = sum(x["words"][0] == w for x in c.rows)
            exp = sum(Fraction(x["words"].count(w), len(x["words"])) for x in c.rows)
            allq.append((float(opens / exp), cell, w))
    lo, hi = min(allq), max(allq)
    chk.add("decisive", f"qokain qokaiin okaiin ratio range (min {lo[2]} {lo[1]} {lo[0]:.3f})", f817, "0.4-1.6",
            f"{lo[0]:.1f}-{hi[0]:.1f}")


def beside(chk, data, cells):
    by = {(r["sample"], r["cell"], r["unit"]): r for r in cells}
    src = "results/t725/README.md"

    def span(samp, sec, unit, col="ratio"):
        v = [float(by[samp, f"{x}-{sec}", unit][col]) for x in R.FILES]
        return f"{min(v):.2f}-{max(v):.2f}"

    chk.add("beside", "NoFirst B aiin ratio range", src, "1.81-1.91", span("NoFirst", "B", "aiin"))
    chk.add("beside", "NoFirst IT2a-B ain BH p", src, "0.094", f"{float(by['NoFirst', 'IT2a-B', 'ain']['bh_p']):.3f}")
    chk.add("beside", "NoFirst B ar passes nowhere", src, "- - -",
            " ".join(by["NoFirst", f"{x}-B", "ar"]["call"] for x in R.FILES))
    chk.add("beside", "A or ratio range", src, "1.78-1.83", span("First", "A", "or"))
    chk.add("beside", "A aiin ratio range", src, "1.08-1.13", span("First", "A", "aiin"))
    chk.add("beside", "Final B y ratio range", src, "1.16-1.20", span("Final", "B", "y"))
    chk.add("beside", "Final B aiin ratio range", src, "0.88-0.99", span("Final", "B", "aiin"))
    chk.add("beside", "Final GC2a-B am ratio", src, "5.4", f"{float(by['Final', 'GC2a-B', 'am']['ratio']):.1f}")
    for reading, want in (("ZL3b", "25 5.6"), ("IT2a", "29 6.5")):
        c = R.Cell(R.sample(data[reading], "B", "Final"))
        opens = sum(x["units"][0] == "am" for x in c.rows)
        chk.add("beside", f"Final {reading}-B am openers and expected", src, want,
                f"{opens} {float(c.expected['am']):.1f}")
    chk.add("beside", "GC2a-B air expected", src, "12.7", f"{float(by['First', 'GC2a-B', 'air']['expected']):.1f}")


def run_all(wt, data, cells, words):
    chk = Checks()
    tables(chk, wt, cells, words)
    gate(chk, wt, rows_of(RUN / "gate.csv"), rows_of(RUN / "replay.csv"))
    claims(chk, wt, data, cells, rows_of(RUN / "extra.csv"))
    beside(chk, data, cells)
    return chk


def main():
    global RUN
    dl, wt, RUN, out = map(Path, sys.argv[1:5])
    R.low_priority()
    data = {r: R.load(dl, r) for r in R.FILES}
    cells, words = rows_of(RUN / "cells.csv"), rows_of(RUN / "words.csv")
    chk = run_all(wt, data, cells, words)
    bent = [dict(r) for r in cells]
    target = next(r for r in bent if r["sample"] == "First" and r["cell"] == "ZL3b-B" and r["unit"] == "ol")
    target["opens"] = str(int(target["opens"]) + 1)
    extra = len(run_all(wt, data, bent, words).failed()) - len(chk.failed())
    assert extra == 1, extra
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "checks.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["scope", "item", "source", "expected", "got", "tolerance", "result"])
        w.writerows(chk.rows)
    for scope in ("decisive", "beside"):
        rows = [r for r in chk.rows if r[0] == scope]
        draws = [r for r in rows if "(draw)" in r[1]]
        print(scope, "checks", len(rows), "failed", sum(r[-1] == "FAIL" for r in rows), "draw-based", len(draws),
              "failed", sum(r[-1] == "FAIL" for r in draws))
    for r in chk.failed():
        print(" | ".join(map(str, r)))


if __name__ == "__main__":
    main()
