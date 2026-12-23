"""Recount of the opening glyphs of adjacent lines in IT2a and ZL3b.

The parse follows T635's code. Each step named in STEPS can be reverted to the first-pass choice.
"""

import argparse
import csv
import itertools
import json
import math
import random
import re
import sys
from collections import Counter
from pathlib import Path

GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|.")
GALLOWS = frozenset("k t p f cth ckh cph cfh".split())
PAIRS = {
    "A": "o>q q>ch y>o k>d d>t t>o d>q d>sh y>d t>y",
    "B": "d>q q>ch p>o q>sh o>q y>d s>p p>d p>y s>q",
}
SOURCES = {"ZL3b": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
PAGE = re.compile(r"^<(f[0-9A-Za-z]+)>\s*(<!.*>)?")
LOCUS = re.compile(r"^<(f[0-9A-Za-z]+)\.[^,>]+,(.)(.)[^>]*>\s*(.*)$")


def opening(text, off):
    text = re.sub(r"<![^>]*>", "", text)
    text = re.sub(r"<->", ".", text)
    text = re.sub(r"<[^>]*>", "." if "tags" in off else "", text)
    text = re.sub(r"\[([^:\]]*)[^\]]*\]", r"\1", text)
    if "words" in off:
        text = re.sub(r"@\d+;?", "?", text)
        text = re.sub(r"[{}']", "", text).lower()
        tokens = [t for t in re.split(r"[.,\s]+", text) if t]
    else:
        text = re.sub(r"[{}]", "", text).replace(",", ".")
        tokens = [t for t in text.split(".") if re.fullmatch(r"[a-z]+", t)]
    return GLYPH.match(tokens[0]).group() if tokens else None


def read_pages(path, off=frozenset()):
    """Return {section: [page lines]}, each line a (glyph, noninitial) pair."""
    sections = {"A": [], "B": []}
    section, lines = None, None
    for raw in path.read_text(encoding="utf-8").splitlines():
        page = PAGE.match(raw)
        if page:
            language = re.search(r"\$L=(\w)", page.group(2) or "")
            section = language.group(1) if language else None
            if "rosettes" not in off and not re.fullmatch(r"f\d+[rv]\d?", page.group(1)):
                section = None
            lines = []
            if section in sections:
                sections[section].append(lines)
            continue
        locus = LOCUS.match(raw)
        if not locus or locus.group(3) != "P" or section not in sections:
            continue
        glyph = opening(locus.group(4), off)
        if glyph is None:
            continue
        start = "<%>" in locus.group(4) or ("at" not in off and locus.group(2) == "@")
        if "first" not in off and not lines:
            start = True
        lines.append((glyph, not start))
    return {s: [lines for lines in pages if lines] for s, pages in sections.items()}


def measured(pages, noninitial=True):
    return [(a[0], b[0]) for lines in pages for a, b in zip(lines, lines[1:])
            if b[1] is noninitial]


def expected(pages, above, below, noninitial=True, exclude_self=True):
    total = 0.0
    for lines in pages:
        lower = [line for line in lines if line[1] is noninitial]
        n_above = sum(line[0] in above for line in lines)
        n_below = sum(line[0] in below for line in lower)
        both = sum(line[0] in above and line[0] in below for line in lower) if exclude_self else 0
        if lines:
            total += (n_above * n_below - both) / len(lines)
    return total


def enumeration_check():
    lines = [("k", False), ("k", True), ("o", True), ("t", False), ("k", True), ("o", True)]
    worst = {True: 0.0, False: 0.0}
    for noninitial in (True, False):
        for above, below in itertools.product(("k", "o", "t", "kt"), repeat=2):
            orders = list(itertools.permutations(lines))
            count = sum(a in above and b in below
                        for order in orders for a, b in measured([order], noninitial))
            for exclude in (True, False):
                value = expected([lines], above, below, noninitial, exclude)
                worst[exclude] = max(worst[exclude], abs(value - count / len(orders)))
    return {"with_self_exclusion": worst[True] < 1e-12, "mutant_fails": worst[False] > 1e-3}


def mutual_information(joint):
    total = sum(joint.values())
    above, below = Counter(), Counter()
    for (a, b), n in joint.items():
        above[a] += n
        below[b] += n
    return sum(n * math.log2(n * total / (above[a] * below[b]))
               for (a, b), n in joint.items()) / total


def unequal_mi(pages):
    return mutual_information(Counter(p for p in measured(pages) if p[0] != p[1]))


def null_draws(pages, draws, seed):
    rng = random.Random(seed)
    shuffled = [list(lines) for lines in pages]
    values = []
    for _ in range(draws):
        for lines in shuffled:
            rng.shuffle(lines)
        values.append(unequal_mi(shuffled))
    return values


def mean_sd(values):
    mean = sum(values) / len(values)
    return mean, math.sqrt(sum((v - mean) ** 2 for v in values) / len(values))


def jackknife(observed, values):
    """Delete-one standard errors of the null mean and of z."""
    n = len(values)
    mean, sd = mean_sd(values)
    total, squares = n * mean, sum((v - mean) ** 2 for v in values)
    zs, means = [], []
    for v in values:
        m = (total - v) / (n - 1)
        s2 = (squares - (v - mean) ** 2 * n / (n - 1)) / (n - 1)
        means.append(m)
        zs.append((observed - m) / math.sqrt(s2))
    return [math.sqrt(n - 1) * mean_sd(x)[1] for x in (means, zs)]


def count(pages, pairs, draws, seed):
    inside = measured(pages)
    observed = unequal_mi(pages)
    values = null_draws(pages, draws, seed)
    mean, sd = mean_sd(values)
    se_mean, se_z = jackknife(observed, values)
    result = {
        "pages": len(pages), "lines": sum(map(len, pages)),
        "all": len(inside), "unequal": sum(a != b for a, b in inside),
        "mi": observed, "null_mi": mean, "null_sd": sd, "z": (observed - mean) / sd,
        "se_null_mi": se_mean, "se_z": se_z,
    }
    for name, noninitial in (("inside", True), ("across", False)):
        seen = sum(a in GALLOWS and b in GALLOWS for a, b in measured(pages, noninitial))
        want = expected(pages, GALLOWS, GALLOWS, noninitial)
        result[name] = {"observed": seen, "expected": want, "ratio": seen / want}
    tally = Counter(inside)
    directed = []
    for pair in pairs.split():
        a, b = pair.split(">")
        forward = expected(pages, {a}, {b})
        directed.append({"above": a, "below": b, "observed": tally[a, b], "expected": forward,
                         "ratio": tally[a, b] / forward,
                         "reverse": tally[b, a] / expected(pages, {b}, {a})})
    result["directed"] = directed
    result["above_1.3"] = sum(d["ratio"] > 1.3 for d in directed)
    return result


STEPS = {
    "words": ("Which words give a line's opening",
              "first word made of a-z only; words with ?, @nnn; or ' are dropped, then empty lines",
              "first token of the line, ? kept as a glyph, lowercased"),
    "at": ("What starts a paragraph", "<%> or an @ locus", "<%> only"),
    "first": ("First kept line of a page", "always paragraph-initial", "initial only with <%>"),
    "tags": ("Tags other than <->", "removed, joining the text around them", "turned into a break"),
    "rosettes": ("The Rosettes foldout fRos ($L=B in ZL3b, no lines in IT2a)",
                 "skipped, page names must read f<number><r or v>", "counted as a B page"),
}
F710 = [
    ("IT2a A MI z", ("IT2a", "A", "z"), "8.2"), ("IT2a B MI z", ("IT2a", "B", "z"), "11.8"),
    ("IT2a A pairs over 1.3", ("IT2a", "A", "above_1.3"), "10"),
    ("IT2a B pairs over 1.3", ("IT2a", "B", "above_1.3"), "10"),
    ("ZL3b A gallows O/E inside", ("ZL3b", "A", "inside", "ratio"), ".446"),
    ("ZL3b B gallows O/E inside", ("ZL3b", "B", "inside", "ratio"), "1.070"),
    ("IT2a A gallows O/E inside", ("IT2a", "A", "inside", "ratio"), ".495"),
    ("IT2a B gallows O/E inside", ("IT2a", "B", "inside", "ratio"), "1.063"),
    ("IT2a A gallows O/E inside, 2 places", ("IT2a", "A", "inside", "ratio"), ".50"),
    ("IT2a B gallows O/E inside, 2 places", ("IT2a", "B", "inside", "ratio"), "1.06"),
    ("ZL3b B across observed", ("ZL3b", "B", "across", "observed"), "31"),
    ("ZL3b B across expected", ("ZL3b", "B", "across", "expected"), "101.5"),
    ("ZL3b B inside observed", ("ZL3b", "B", "inside", "observed"), "52"),
    ("ZL3b B inside expected", ("ZL3b", "B", "inside", "expected"), "48.6"),
    ("ZL3b A across observed", ("ZL3b", "A", "across", "observed"), "5"),
    ("ZL3b A across expected", ("ZL3b", "A", "across", "expected"), "26.9"),
]
SUMMARY = [("all", ("all",)), ("unequal", ("unequal",)), ("unequal MI", ("mi",)),
           ("null MI", ("null_mi",)), ("MI z", ("z",)),
           ("gallows pairs", ("inside", "observed")), ("gallows expected", ("inside", "expected")),
           ("gallows O/E", ("inside", "ratio")), ("pairs over 1.3", ("above_1.3",))]
DRAWN = {"z": "se_z", "null_mi": "se_null_mi"}


def table_targets(path):
    """Yield (name, key, printed value, file line) for every number in t635.md."""
    source, seen = None, Counter()
    for number, line in enumerate(path.read_text().splitlines(), 1):
        if line.startswith("## "):
            source = line[3:].strip()
        cells = [c.strip() for c in line.strip("|").split("|")]
        if cells[0] not in ("A", "B"):
            continue
        section, where = cells[0], f"results/t635/t635.md:{number}"
        if len(cells) == 10:
            for (label, key), value in zip(SUMMARY, cells[1:], strict=True):
                yield f"{source} {section} {label}", (source, section, *key), value, where
        elif len(cells) == 7:
            index = seen[source, section]
            seen[source, section] += 1
            for field, value in zip(("observed", "expected", "ratio", "reverse"), cells[3:],
                                    strict=True):
                yield (f"{source} {section} {cells[1]}>{cells[2]} {field}",
                       (source, section, "directed", index, field), value, where)


def lookup(report, key):
    for part in key:
        report = report[part]
    return report


def check(report, name, key, printed, where, deciding):
    value = lookup(report, key)
    text = printed.lstrip("+")
    places = len(text.partition(".")[2])
    if key[-1] in DRAWN:
        se = report[key[0]][key[1]][DRAWN[key[-1]]]
        half = 0.5 * 10 ** -places
        band, strict = 4 * math.sqrt(2) * se + half, 3 * se
        difference = abs(value - float(printed))
        shown = f"{value:.{places + 2}f}"
        passed, strict_passed = difference <= band, difference <= strict
        tolerance, strict_tolerance = f"{band:.{places + 2}f}", f"{strict:.{places + 2}f}"
    else:
        shown = f"{value:.{places}f}"
        if text.startswith(".") and shown.startswith("0."):
            shown = shown[1:]
        passed = strict_passed = shown == text
        tolerance = strict_tolerance = "exact"
    return {"name": name, "T635": printed, "recount": shown, "tolerance": tolerance,
            "pass": "yes" if passed else "no", "deciding": "yes" if deciding else "no",
            "strict_tolerance": strict_tolerance,
            "strict_pass": "yes" if strict_passed else "no", "where": where}


def call(report):
    it = [report["IT2a"][s] for s in "AB"]
    if all(r["z"] >= 4 and r["inside"]["ratio"] < .7 and r["above_1.3"] >= 3 for r in it):
        return "replicated"
    return "not replicated" if all(r["z"] < 2 for r in it) else "partial"


def run(data, draws, seed, off=frozenset()):
    report = {}
    for source, name in SOURCES.items():
        sections = read_pages(data / name, off)
        report[source] = {s: count(sections[s], PAIRS[s], draws, seed) for s in PAIRS}
    return report


def effect(report, other):
    """Deciding values that change when one step is reverted."""
    changes = []
    for name, key, printed in F710:
        places = len(printed.partition(".")[2])
        old, new = (f"{lookup(r, key):.{places}f}" for r in (report, other))
        if old != new:
            changes.append(f"{name} {old} to {new}")
    lines = [f"{s} {x} lines {report[s][x]['lines']} to {other[s][x]['lines']}"
             for s in SOURCES for x in PAIRS if report[s][x]["lines"] != other[s][x]["lines"]]
    return "; ".join(lines + (changes or ["no F710 value changes"]))


def write_csv(path, rows):
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path, help="folder with the IVTFF files")
    parser.add_argument("target", type=Path, help="results/t635/t635.md")
    parser.add_argument("out", type=Path, help="output folder")
    parser.add_argument("--draws", type=int, default=2000)
    parser.add_argument("--seed", type=int, default=586)
    args = parser.parse_args()
    enumeration = enumeration_check()
    if not all(enumeration.values()):
        sys.exit(f"enumeration check failed: {enumeration}")
    report = run(args.data, args.draws, args.seed)
    rows = [check(report, name, key, printed, "findings.csv:711", True)
            for name, key, printed in F710]
    rows += [check(report, *target, False) for target in table_targets(args.target)]
    rows.append({"name": "call by T635's rule", "T635": "partial", "recount": call(report),
                 "tolerance": "exact", "pass": "yes" if call(report) == "partial" else "no",
                 "deciding": "yes", "strict_tolerance": "exact",
                 "strict_pass": "yes" if call(report) == "partial" else "no",
                 "where": "findings.csv:711"})
    unstated = [{"step": step, "question": question, "T635_code": theirs, "first_pass": mine,
                 "effect_of_first_pass_choice":
                     effect(report, run(args.data, args.draws, args.seed, frozenset({step})))}
                for step, (question, theirs, mine) in STEPS.items()]
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "counts.json").write_text(json.dumps(
        {"draws": args.draws, "seed": args.seed, "enumeration": enumeration, **report},
        indent=1, sort_keys=True) + "\n")
    write_csv(args.out / "checks.csv", rows)
    write_csv(args.out / "unstated.csv", unstated)
    for label, column in (("issue band", "pass"), ("strict band", "strict_pass")):
        for group in ("yes", "no"):
            chosen = [r for r in rows if r["deciding"] == group]
            failed = [r["name"] for r in chosen if r[column] == "no"]
            print(f"{label}, deciding={group}: {len(chosen) - len(failed)}/{len(chosen)}", failed)
    print("call:", call(report))


if __name__ == "__main__":
    main()
