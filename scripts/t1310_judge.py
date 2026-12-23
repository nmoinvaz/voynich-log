"""Judge T348 under its code's conventions, then revert each unstated step alone and compare every
value: t1310_judge.py IVTFF_DIR RESULTS_DIR"""
import csv
import json
import math
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1310_recount as first  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
STEPS = {
    "language_pages": "only pages f<n>r/v with $L=A or B are read",
    "locator_set": "only loci with locator @ + * = ~ & are read",
    "letter_words": "a word with any character outside a-z is dropped",
    "tilde_joins": "<~> joins the words on both sides",
    "at_starts": "locator @ starts a paragraph, as <%> does",
    "first_gap_only": "only the first block after a gap is a post-gap opening",
    "space_offsets": "offsets count one per space; the shift wraps at length + 1",
    "alternate_halves": "shuffled pages alternate between the halves",
}
NAMES = {
    "openings": "Line openings (control)", "postgap": "Post-gap openings",
    "above": "Word straight above (no-gap lines)", "index": "Same word index (no-gap lines)",
    "shift": "Word half a line to the right (no-gap lines)",
}


def parse(path, on):
    """Lines as (page, blocks, starts, ends)."""
    lines, page, language = [], None, set()
    for raw in path.read_text(encoding="latin-1").splitlines():
        if raw.startswith("#"):
            continue
        header = re.match(r"<(f[^.>,]+)>(.*)", raw)
        if header:
            page = header.group(1)
            if re.fullmatch(r"f\d+[rv]\d?", page) and re.search(r"\$L=[AB]", header.group(2)):
                language.add(page)
            continue
        locus = re.match(r"<[^.>]+\.\d+,(.)P[^>]*>\s*(.*)", raw)
        if not locus:
            continue
        locator, text = locus.groups()
        if on["locator_set"] and locator not in "@+*=~&":
            continue
        if on["language_pages"] and page not in language:
            continue
        starts = "<%>" in text or (on["at_starts"] and locator == "@")
        ends = "<$>" in text
        if not on["tilde_joins"]:
            text = text.replace("<~>", ".")
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text)
        parts = []
        for part in text.split("<->"):
            part = re.sub(r"[{}\s]", "", re.sub(r"<[^>]*>", "", part))
            words = [w for w in re.split(r"[.,]", part) if w]
            if on["letter_words"]:
                words = [w for w in words if re.fullmatch(r"[a-z]+", w)]
            else:
                words = [w.replace("'", "") for w in words]
            words = [first.GLYPH.findall(w) for w in words if w]
            if words:
                parts.append(words)
        if parts:
            lines.append((page, parts, starts, ends))
    return lines


def pairs(lines, on):
    out = {row: [] for row in first.ROWS}
    gap = 1 if on["space_offsets"] else 0
    for (page, upper, _, ended), (other, lower, started, _) in zip(lines, lines[1:]):
        if page != other or started or ended:
            continue

        def add(row, a, b):
            if a[0] != "?" and b[0] != "?":
                out[row].append((page, a[0], b[0]))

        add("openings", upper[0][0], lower[0][0])
        for a, b in list(zip(upper[1:], lower[1:]))[: 1 if on["first_gap_only"] else None]:
            add("postgap", a[0], b[0])
        if len(upper) > 1 or len(lower) > 1:
            continue
        a_words, b_words = upper[0], lower[0]
        padded = [w + [None] * gap for w in a_words]
        length = sum(map(len, padded)) - gap
        offset = 0
        for i, word in enumerate(b_words):
            if i:
                add("above", first.covering(padded, offset)[0:1], word)
                if i < len(a_words):
                    add("index", a_words[i], word)
                add("shift", first.covering(padded, (offset + length // 2) % (length + gap)), word)
            offset += len(word) + gap
    return out


def halves(pages, on):
    rng = random.Random(348)
    if not on["alternate_halves"]:
        return first.split(pages, rng)
    order = list(pages)
    rng.shuffle(order)
    return set(order[::2])


def exact(path, on):
    """n, O/E and z of every row and group from the exact permutation null."""
    lines = parse(path, on)
    pages = sorted({line[0] for line in lines})
    half1 = halves(pages, on)
    result = {}
    for row, items in pairs(lines, on).items():
        by_page = {}
        for page, a, b in items:
            entry = by_page.setdefault(page, ([], []))
            entry[0].append(a)
            entry[1].append(b)
        result[row] = {}
        for group in ("all", "half1", "half2"):
            names = [p for p in sorted(by_page)
                     if group == "all" or (p in half1) == (group == "half1")]
            _, oe, z = first.ratio([first.exact_page(*by_page[p]) for p in names])
            result[row][group] = {"n": sum(len(by_page[p][0]) for p in names), "oe": oe, "z": z}
    return result


def judged(path, on, name):
    lines = parse(path, on)
    pages = sorted({line[0] for line in lines})
    half1 = halves(pages, on)
    rows = pairs(lines, on)
    return {row: first.measure(rows[row], half1, pages, f"{name}:{row}", 10) for row in first.ROWS}


def reported():
    """T348's values from its two reports, as (file, line, row, group, key, text)."""
    for name in first.FILES:
        path = ROOT / "results" / f"t348_{name}.md"
        for number, line in enumerate(path.read_text().splitlines(), 1):
            cells = [c.strip() for c in line.strip("|").split("|")]
            row = next((r for r, label in NAMES.items() if cells[0] == label), None)
            if not row:
                continue
            where = f"results/t348_{name}.md:{number}"
            yield where, name, row, "all", "n", cells[1]
            yield where, name, row, "all", "oe", cells[2]
            yield where, name, row, "all", "z", cells[3]
            for group, cell in (("half1", cells[4]), ("half2", cells[5])):
                oe, z = cell.split(", ")
                yield where, name, row, group, "oe", oe
                yield where, name, row, group, "z", z


def deciding(name, row, group, key):
    if key == "n":
        return True
    if name == "IT2a-n":
        return key == "oe" and group == "all"
    return group == "all" or row == "postgap"


def in_finding(name, row, group, key):
    if key == "n":
        return name == "ZL3b-n" and row == "above"
    if name == "IT2a-n":
        return key == "oe" and group == "all"
    return group == "all" or row == "postgap"


def compare(value, text, key, split_se=False):
    """Recounted value, tolerance and pass against a reported text."""
    if key == "n":
        return str(value["n"]), "0", value["n"] == int(text)
    se = value[f"se_{key}"]
    if split_se:
        se = math.hypot(se, value.get(f"split_sd_{key}", 0.0))
    tolerance = 3 * se + (0.005 if key == "oe" else 0.05)
    return f"{value[key]:.4f}", f"{tolerance:.4f}", abs(float(text) - value[key]) <= tolerance


def write(path, header, rows):
    with path.open("w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def main():
    data, results = Path(sys.argv[1]), Path(sys.argv[2])
    on = dict.fromkeys(STEPS, True)
    main_run = {name: judged(data / f"{name}.txt", on, name) for name in first.FILES}
    (results / "judged.json").write_text(json.dumps(main_run, indent=1) + "\n")
    plan = json.loads((results / "counts.json").read_text())

    values = list(reported())
    found = next(i for i, line in enumerate((ROOT / "findings.csv").read_text().splitlines(), 1)
                 if line.startswith("F350,"))
    finding = f"findings.csv:{found}"
    checks = []
    for where, name, row, group, key, text in values:
        value = main_run[name][row][group]
        mine, tolerance, passed = compare(value, text, key)
        before, before_tol, before_pass = compare(
            plan[name]["rows"][row][group], text, key, split_se=True)
        checks.append([
            f"{name} {row} {group} {key}", text, mine, tolerance, "pass" if passed else "FAIL",
            "yes" if deciding(name, row, group, key) else "no",
            f"{value['oe_exact' if key == 'oe' else 'z_exact']:.4f}" if key != "n" else "",
            before, before_tol, "pass" if before_pass else "FAIL",
            where + (f" {finding}" if in_finding(name, row, group, key) else ""),
        ])
    for name in first.FILES:
        for group in ("half1", "half2"):
            value = main_run[name]["openings"][group]
            passed = value["oe"] <= 0.5 and value["z"] <= -5
            checks.append([f"{name} openings {group} O/E<=.5 and z<=-5", "holds",
                           f"{value['oe']:.4f} {value['z']:.2f}", "",
                           "pass" if passed else "FAIL", "yes", "", "", "", "", finding])
            value = main_run[name]["above"][group]
            checks.append([f"{name} above {group} O/E>1", "holds", f"{value['oe']:.4f}", "",
                           "pass" if value["oe"] > 1 else "FAIL", "yes", "", "", "", "",
                           finding])
    write(results / "checks.csv",
          ["name", "T348", "recount", "tolerance", "pass", "deciding", "exact_null",
           "plan_recount", "plan_tolerance", "plan_pass", "source"], checks)

    base = {name: exact(data / f"{name}.txt", on) for name in first.FILES}
    effects = []
    for step, text in STEPS.items():
        other = {name: exact(data / f"{name}.txt", {**on, step: False}) for name in first.FILES}
        for name in first.FILES:
            if base[name] == other[name]:
                effects.append([step, text, name, "no row changes"] + [""] * 9 + [0])
            for row in first.ROWS:
                a, b = base[name][row], other[name][row]
                moved = max(("all", "half1", "half2"), key=lambda g: abs(a[g]["z"] - b[g]["z"]))
                if a == b:
                    continue
                broken = sum(
                    not (b[g]["n"] == int(t) if key == "n" else
                         abs(float(t) - b[g][key]) <= 3 * main_run[nm][r][g][f"se_{key}"]
                         + (0.005 if key == "oe" else 0.05))
                    for _, nm, r, g, key, t in values
                    if nm == name and r == row and deciding(nm, r, g, key))
                effects.append([
                    step, text, name, row, a["all"]["n"], b["all"]["n"],
                    f"{a['all']['oe']:.4f}", f"{b['all']['oe']:.4f}",
                    f"{a['all']['z']:.2f}", f"{b['all']['z']:.2f}",
                    moved, f"{a[moved]['z']:.2f}", f"{b[moved]['z']:.2f}", broken,
                ])
    write(results / "unstated.csv",
          ["step", "reviewed_code", "file", "row", "n", "n_without", "oe", "oe_without", "z",
           "z_without", "most_moved_group", "group_z", "group_z_without", "deciding_fails_without"],
          effects)

    for label, column in (("judged", 4), ("plan only", 9)):
        scored = [c for c in checks if c[column]]
        for flag in ("yes", "no"):
            subset = [c for c in scored if c[5] == flag]
            print(f"{label}, deciding={flag}: {sum(c[column] == 'pass' for c in subset)}/{len(subset)}")
    for c in checks:
        if c[4] == "FAIL":
            print("FAIL", c)
    print("verdict:", "supported" if all(c[4] == "pass" for c in checks if c[5] == "yes")
          else "refuted")


if __name__ == "__main__":
    main()
