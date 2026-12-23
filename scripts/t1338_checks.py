"""Compare T327's report and F325 with a recount.

Usage: t1338_checks.py RECOUNT.json OUT.csv"""
import csv
import json
import math
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / "results/t327.md"
F325 = next(f"findings.csv:{n}" for n, line in enumerate((ROOT / "findings.csv").read_text().splitlines(), 1)
            if line.startswith("F325,"))
NAMES = {"word i -> word i+1": "h1", "word i -> word i+2": "h2", "word i -> word i+3": "h3",
         "line start -> next line start": "ss", "line start -> start two lines down": "ss2",
         "line end -> next line end": "ee", "line end -> next line start": "es",
         "word above -> word below (same rank)": "ab"}
JUNCTION = [("y", "q", 1), ("r", "a", 1), ("s", "a", 1), ("o", "l", 1), ("o", "r", 1), ("l", "k", 1),
            ("n", "ch", 1), ("n", "o", 1), ("y", "a", -1), ("n", "q", -1), ("r", "q", -1), ("l", "q", -1),
            ("n", "k", -1), ("n", "l", -1), ("n", "r", -1)]
OPENINGS = [("o", "q"), ("y", "o"), ("q", "ch"), ("q", "sh"), ("d", "q")]
TOL = 4 * math.sqrt(2)


def main():
    data = json.loads(Path(sys.argv[1]).read_text())
    cells = {(lang, c["rel"], c["pairing"], c["a"], c["b"]): c for lang in data for c in data[lang]["cells"]}
    rows, listed = [], set()

    def add(source, name, target, got, tol, deciding, ok=None):
        if ok is None:
            ok = abs(float(target) - got) <= tol + 1e-9
        rows.append([source, name, target, f"{got:.4g}" if isinstance(got, float) else got,
                     "exact" if tol == 0 else ("" if tol is None else f"{tol:.3f}"),
                     "yes" if deciding else "no", "pass" if ok else "FAIL"])

    def z(source, name, target, got, deciding):
        add(source, name, target, got, TOL * math.sqrt((1 + got * got / 2) / 200) + .05, deciding)

    def ratio(source, name, target, got, e, sd, deciding):
        add(source, name, target, got, TOL * got * sd / (e * math.sqrt(200)) + .005, deciding)

    def mean(source, name, target, got, sd, deciding):
        add(source, name, target, got, TOL * sd / math.sqrt(200) + .05, deciding)

    def relation(source, lang, rel, pairing, what, target, deciding):
        r = data[lang]["relations"][f"{rel} {pairing}"]
        name = f"{lang} {rel} {pairing} {what}"
        if what == "same_oe":
            ratio(source, name, target, r["same_oe"], r["same_E"], r["same_sd"], deciding)
        else:
            z(source, name, target, r[what], deciding)

    totals = None
    for n, line in enumerate(REPORT.read_text().splitlines(), 1):
        source = f"results/t327.md:{n}"
        col = [c.strip() for c in line.strip().strip("|").split("|")]
        if col[0] in NAMES and len(col) == 10:
            rel, pairing = NAMES[col[0]], col[1].replace(" -> ", "-")
            for lang, at in (("A", 2), ("B", 4)):
                if col[at]:
                    relation(source, lang, rel, pairing, "mi_z", col[at],
                             pairing == {"h1": "L-F", "es": "L-F", "ss": "F-F"}.get(rel))
                oe, sz = col[at + 1].replace("(", "").replace(")", "").split()
                relation(source, lang, rel, pairing, "same_oe", oe,
                         (rel, pairing) in (("h1", "L-F"), ("ss", "F-F")))
                relation(source, lang, rel, pairing, "same_z", sz, (rel, pairing) == ("h1", "L-F"))
        elif col[0] in NAMES and len(col) == 8:
            rel, pairing, lang = NAMES[col[0]], col[1].replace(" -> ", "-"), col[2]
            a, b = col[3].split(" -> ")
            key = (lang, rel, pairing, a, b)
            listed.add(key)
            named = (rel, pairing) == ("h1", "L-F") and (a, b) in [j[:2] for j in JUNCTION] \
                or (rel, pairing) == ("ss", "F-F") and (a, b) in OPENINGS
            name = f"{lang} {rel} {pairing} {a}->{b}"
            c = cells[key]
            add(source, name + " observed", col[4], c["obs"], 0, named, int(col[4]) == c["obs"])
            mean(source, name + " expected", col[5], c["E"], c["sd"], named)
            ratio(source, name + " O/E", col[6], c["obs"] / c["E"], c["E"], c["sd"], False)
            z(source, name + " z", col[7], c["z"], named)
            sign = float(col[7]) > 0
            add(source, name + " odd call", "odd", "odd" if c["odd"] else "not odd", None, named,
                c["odd"] and (c["z"] > 0) == sign)
        elif line.startswith("- Controls"):
            totals = source, line
    for key, c in sorted(cells.items()):
        if c["odd"] and key not in listed:
            lang, rel, pairing, a, b = key
            add(totals[0], f"{lang} {rel} {pairing} {a}->{b} odd call (E {c['E']:.1f}, z {c['z']:.2f})",
                "not listed", "odd", None, False, False)
    for lang, target in (("A", 35), ("B", 92)):
        got = sum(c["odd"] and c["pairing"] != "nw-nw" for c in data[lang]["cells"])
        add(totals[0], f"{lang} odd cells", target, got, 0, False, got == target)

    def rel_f(lang, rel, pairing, what, target, deciding):
        relation(F325, lang, rel, pairing, what, target, deciding)

    for lang, i in (("A", 0), ("B", 1)):
        rel_f(lang, "h1", "L-F", "mi_z", ("33.3", "102.2")[i], True)
        rel_f(lang, "h1", "L-F", "same_oe", (".73", ".80")[i], True)
        rel_f(lang, "es", "L-F", "mi_z", ("-1.3", "0.8")[i], True)
        sub = data[lang]["subsample"]
        for end, f, target in (("minimum", min, ("10.1", "28.1")[i]), ("maximum", max, ("17.0", "35.8")[i])):
            add(F325, f"{lang} subsample {end}", target, f(sub), TOL * statistics.stdev(sub) + .05, True)
        rel_f(lang, "ss", "F-F", "mi_z", ("15.3", "11.6")[i], True)
        rel_f(lang, "ss", "F-F", "same_oe", (".48", ".77")[i], True)
        rel_f(lang, "ss2", "F-F", "same_oe", ("1.20", "1.21")[i], False)
        rel_f(lang, "h1", "L-L", "mi_z", (".5", "7.9")[i], False)
        rel_f(lang, "h1", "word-word", "same_oe", (".94", ".89")[i], False)
        for case, target in (("L-L given next F", ("1.9", "2.8")[i]), ("F-F given L", ("5.2", "10.2")[i])):
            z(F325, f"{lang} {case} MI z (no committed code)", target, data[lang]["conditional"][case], False)
    for lang, a, b, target in (("A", "o", "o", ".59"), ("B", "o", "o", ".48"), ("B", "r", "r", ".38"), ("B", "y", "y", ".83")):
        c = cells[lang, "h1", "L-F", a, b]
        ratio(F325, f"{lang} junction {a}->{b} O/E", target, c["obs"] / c["E"], c["E"], c["sd"], False)
    for lang, g, obs, e in (("A", "o", 4, "55.9"), ("A", "q", 2, "36.6"), ("B", "q", 21, "77.3"), ("B", "d", 36, "80.9")):
        c = cells[lang, "ss", "F-F", g, g]
        add(F325, f"{lang} opening {g}->{g} observed", obs, c["obs"], 0, False, obs == c["obs"])
        mean(F325, f"{lang} opening {g}->{g} second number after the slash", e, c["E"], c["sd"], False)
    for a, b, target in (("2", "6", ".68"), ("1", "6", ".60")):
        c = cells["B", "h1", "len-len", a, b]
        ratio(F325, f"B length {a}->{b} O/E", target, c["obs"] / c["E"], c["E"], c["sd"], False)
    for a, b, sign in JUNCTION:
        found = [lang for lang in "AB" if (c := cells.get((lang, "h1", "L-F", a, b))) and c["odd"] and c["z"] * sign > 0]
        add(F325, f"junction {a}->{b} {'favored' if sign > 0 else 'avoided'}", "odd in A or B",
            "odd in " + "".join(found) if found else "not odd", None, True, bool(found))
    for a, b in OPENINGS:
        found = [lang for lang in "AB" if (c := cells.get((lang, "ss", "F-F", a, b))) and c["odd"] and c["z"] > 0]
        add(F325, f"opening {a}->{b} favored", "odd in A or B",
            "odd in " + "".join(found) if found else "not odd", None, True, bool(found))
    for lang in "AB":
        r = data[lang]["relations"]
        low = min(data[lang]["subsample"])
        for name, ok, got in (("junction MI z >= 4", r["h1 L-F"]["mi_z"] >= 4, r["h1 L-F"]["mi_z"]),
                              ("line-break MI z < 4 and below subsample minimum",
                               r["es L-F"]["mi_z"] < min(4, low), r["es L-F"]["mi_z"]),
                              ("opening same O/E < 1", r["ss F-F"]["same_oe"] < 1, r["ss F-F"]["same_oe"])):
            add(F325, f"{lang} call: {name}", "yes", got, None, True, ok)
    with open(sys.argv[2], "w", newline="") as out:
        w = csv.writer(out, lineterminator="\n")
        w.writerow(["source", "name", "T327", "recount", "tolerance", "deciding", "pass"])
        w.writerows(rows)
    for flag in ("yes", "no"):
        sel = [r for r in rows if r[5] == flag]
        print(f"deciding={flag}: {sum(r[6] == 'pass' for r in sel)}/{len(sel)} pass")


main()
