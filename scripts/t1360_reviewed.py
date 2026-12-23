#!/usr/bin/env python3
"""T1360 recount under T167's conventions, with each unstated step switched back one at a time.

usage: t1360_reviewed.py ZL3b-n.txt results/t162_169.md findings.csv OUTDIR
"""
import ast
import collections
import csv
import importlib.util
import json
import math
import pathlib
import re
import sys

spec = importlib.util.spec_from_file_location(
    "blind", pathlib.Path(__file__).with_name("t1360_recount.py"))
blind = importlib.util.module_from_spec(spec)
spec.loader.exec_module(blind)

ALL_HANDS = blind.HANDS
ALL_SECTIONS = ["A", "B", "C", "H", "P", "S", "T", "Z"]
BIG = 100000

# True is T167's step, False the first-pass step
STEPS = {"alpha_only": True, "join_at_gap": True, "folios_only": True, "all_groups": True}


def read(path, steps):
    pages = {}
    with open(path, encoding="utf-8") as f:
        for raw in f:
            raw = raw.rstrip("\n")
            m = blind.PAGE.match(raw)
            if m:
                head = dict(re.findall(r"\$([A-Z])=(\w+)", m.group(2) or ""))
                pages[m.group(1)] = {"hand": head.get("H", "?"), "section": head.get("I", "?"),
                                     "lines": []}
                continue
            m = blind.LOCUS.match(raw)
            if not m or m.group(2) != "P":
                continue
            page = m.group(1)
            if steps["folios_only"] and not re.fullmatch(r"f\d+[rv]\d?", page):
                continue
            text = m.group(3)
            if steps["join_at_gap"]:
                text = text.replace("<~>", "")
            words = blind.words_of(text)
            if steps["alpha_only"]:
                words = [w for w in words
                         if re.fullmatch(r"[a-z]+", re.sub(r"\{([^}]*)\}", r"\1", w))]
            if words:
                pages[page]["lines"].append(["{" in w for w in words])
    return pages


def present(pages, key, groups):
    seen = {p[key] for p in pages.values() if p["lines"]}
    return [g for g in groups if g in seen]


def run(path, steps):
    pages = read(path, steps)
    sections = present(pages, "section", ALL_SECTIONS if steps["all_groups"] else blind.SECTIONS)
    return pages, {
        "hand": blind.page_test(pages, "hand", ALL_HANDS, blind.DRAWS, blind.seeded("hand")),
        "section": blind.page_test(pages, "section", sections, blind.DRAWS,
                                   blind.seeded("section")),
        "position": blind.position_test(pages, blind.DRAWS, blind.seeded("position")),
    }


def targets(report):
    """Table rows of the T167 section and the full values on the line below it, with line numbers."""
    rows, tests, full = [], {}, None
    inside = False
    for n, line in enumerate(report.read_text().splitlines(), 1):
        if line.startswith("## "):
            inside = line.startswith("## T167")
        if line.startswith("{('T166'"):
            full = (n, ast.literal_eval(line))
        if not inside:
            continue
        m = re.match(r"\| (hand|section|position) (\S+) \| ([\d,]+) \| ([\d.]+)% \|", line)
        if m:
            rows.append((n, m[1], m[2], int(m[3].replace(",", "")), m[4]))
        m = re.match(r"\| \*(\w+): chi-square (\d+), permutation p ([\d.]+)\* \|", line)
        if m:
            tests[m[1]] = (n, int(m[2]), m[3])
    return rows, tests, full


def p_tolerance(own, target_printed, target_hits):
    n = own["draws"]
    floor = 1 / (n + 1)
    if any(p in (floor, 1.0) for p in (own["p"], (target_hits + 1) / (n + 1))):
        pbar = (target_hits + own["hits"] + 1) / (2 * n + 2)
    else:
        pbar = own["p"]
    se = math.sqrt(pbar * (1 - pbar) / n)
    return 4 * math.sqrt(2) * se + 0.5 * 10 ** -len(target_printed.split(".")[1])


def compare(result, report):
    rows, tests, (full_line, full) = targets(report)
    assert len(rows) == 15 and len(tests) == 3
    out = []

    def add(name, line, target, own, tolerance, ok):
        out.append([name, f"{report.parent.name}/{report.name}:{line}", target, own, tolerance,
                    "yes" if ok else "no"])

    for n, test, group, words, share in rows:
        c = result[test]["groups"].get(group, {"words": 0, "ligature": 0})
        own = f"{100 * c['ligature'] / c['words']:.2f}" if c["words"] else "none"
        add(f"{test} {group} words", n, words, c["words"], "exact", words == c["words"])
        add(f"{test} {group} share %", n, share, own, "exact", share == own)
    for test, (n, chi_printed, p_printed) in tests.items():
        r = result[test]
        chi_full, p_full = full[("T167", test)]
        add(f"{test} chi-square printed", n, chi_printed, f"{r['chi_square']:.0f}", "exact",
            f"{r['chi_square']:.0f}" == str(chi_printed))
        add(f"{test} chi-square full", full_line, repr(chi_full), repr(r["chi_square"]),
            "relative 1e-9", math.isclose(chi_full, r["chi_square"], rel_tol=1e-9))
        tol = p_tolerance(r, p_printed, round(p_full * 501) - 1)
        add(f"{test} p", n, p_printed, f"{r['p']:.6f}", f"{tol:.6f}",
            abs(float(p_printed) - r["p"]) <= tol)
        add(f"{test} call p<.01", n, float(p_printed) < .01, r["p"] < .01, "same side",
            (float(p_printed) < .01) == (r["p"] < .01))
    return out


def finding_rows(result, path):
    """The numbers in F169 as its own row words them."""
    for n, line in enumerate(path.read_text().splitlines(), 1):
        if line.startswith("F169,"):
            break
    key = next(csv.reader([line]))[5]
    assert key == ("hand 1 1.29% vs 0.55-0.57%; sections P 1.52%, C 1.23%, H 1.15%, B 0.42%; "
                   "p 0.002; position p 0.014"), key

    def share(test, group):
        c = result[test]["groups"][group]
        return 100 * c["ligature"] / c["words"]

    rest = [share("hand", h) for h in "235"]
    values = [("hand 1 share %", "1.29", f"{share('hand', '1'):.2f}"),
              ("hands 2 3 5 share % range", "0.55-0.57", f"{min(rest):.2f}-{max(rest):.2f}")]
    values += [(f"section {s} share %", t, f"{share('section', s):.2f}")
               for s, t in (("P", "1.52"), ("C", "1.23"), ("H", "1.15"), ("B", "0.42"))]
    values += [("hand p", "0.002", f"{result['hand']['p']:.3f}"),
               ("section p", "0.002", f"{result['section']['p']:.3f}"),
               ("position p", "0.014", f"{result['position']['p']:.3f}")]
    out = []
    for name, target, own in values:
        if name.endswith(" p"):
            test = name.split()[0]
            tol = p_tolerance(result[test], target, round(float(target) * 501) - 1)
            ok = abs(float(target) - result[test]["p"]) <= tol
            tol = f"{tol:.6f}"
        else:
            tol, ok = "exact", target == own
        out.append([f"F169 {name}", f"{path.name}:{n}", target, own, tol, "yes" if ok else "no"])
    ratios = [share("hand", "1") / s for s in rest]
    out.append(["F169 hand 1 twice as often as hands 2 3 5", f"{path.name}:{n}", "about 2",
                f"{min(ratios):.2f}-{max(ratios):.2f}", "at least 2",
                "yes" if min(ratios) >= 2 else "no"])
    return out


def main():
    path, report, findings, outdir = sys.argv[1], *map(pathlib.Path, sys.argv[2:5])
    pages, result = run(path, STEPS)
    checks = compare(result, report) + finding_rows(result, findings)
    with open(outdir / "checks.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name", "source", "T167", "recount", "tolerance", "pass"])
        w.writerows(checks)

    result["big"] = {
        "hand": blind.page_test(pages, "hand", ALL_HANDS, BIG, blind.seeded("hand", "big")),
        "section": blind.page_test(pages, "section", present(pages, "section", ALL_SECTIONS), BIG,
                                   blind.seeded("section", "big")),
        "position": blind.position_big(pages, BIG, blind.seeded("position", "big")),
    }
    result["big"] = {k: {f: v[f] for f in ("draws", "hits", "p")}
                     for k, v in result["big"].items()}
    with open(outdir / "reviewed.json", "w") as f:
        json.dump(result, f, indent=1, sort_keys=True)
        f.write("\n")

    described = {
        "alpha_only": ("words not all a-z once braces are removed are dropped, before positions",
                       "keep every word"),
        "join_at_gap": ("<~> is removed, which joins the words on both sides", "<~> breaks words"),
        "folios_only": ("only pages named f<number><r|v> are read, so fRos is skipped",
                        "read every page"),
        "all_groups": ("chi-square and permutation use sections A and Z, which the table omits",
                       "test only the listed groups"),
    }
    with open(outdir / "unstated.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["step", "T167", "first pass", "failing rows if set back alone",
                    "words", "ligature words", "hand chi-square", "section chi-square",
                    "position chi-square", "position p"])
        for step in [None] + list(STEPS):
            _, r = run(path, {k: v and k != step for k, v in STEPS.items()})
            failed = sum(row[-1] == "no" for row in compare(r, report))
            pos = r["position"]["groups"].values()
            w.writerow([step or "none", *(described[step] if step else ("", "")), failed,
                        sum(g["words"] for g in pos), sum(g["ligature"] for g in pos),
                        *(f"{r[t]['chi_square']:.3f}" for t in ("hand", "section", "position")),
                        f"{r['position']['p']:.6f}"])

    dropped = collections.Counter()
    loose = read(path, {**STEPS, "alpha_only": False})
    for line_all in loose.values():
        for line in line_all["lines"]:
            for i, lig in enumerate(line):
                dropped[blind.position(i, len(line)), lig] += 1
    for test in ("hand", "section", "position"):
        r = result[test]
        print(f"{test}: chi-square {r['chi_square']!r} p {r['p']:.6f} ({r['hits']} hits) "
              f"{BIG} draws p {result['big'][test]['p']:.6f}")
    kept = result["position"]["groups"]
    for pos in blind.POSITIONS:
        total = dropped[pos, True] + dropped[pos, False]
        print(f"position {pos}: {total} words before the a-z filter, {dropped[pos, True]} ligature; "
              f"{kept[pos]['words']} after, {kept[pos]['ligature']} ligature")
    bad = [row for row in checks if row[-1] == "no"]
    print(f"{len(checks)} checks, {len(bad)} failing")
    for row in bad:
        print("  ", row)


main()
