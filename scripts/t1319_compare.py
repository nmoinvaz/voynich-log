"""Judge T1319's counts against results/t089.md and measure each unstated convention.
Usage: t1319_compare.py REPO DL OUT"""
import csv
import os
import re
import sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1319_recount as rc  # noqa: E402

LABELS = {"-dy": "dy", "-in": "in", "other -y": "y", "-m": "m", "-l/-r": "lr", "other": "other"}
COLUMNS = ["final.short", "final.long", "change", "mid.short", "mid.long"]
TOLERANCE = Fraction(1, 20)

TOGGLES = [
    ("loci", "all", "which loci are lines"),
    ("pages", "all", "pages named without r or v (fRos)"),
    ("comma", "join", "uncertain space `,`"),
    ("gap", "join", "drawing gap `<->`"),
    ("tilde", "split", "drawing gap `<~>`"),
    ("alt", "last", "alternative reading `[a:b]`"),
    ("braces", "keep", "letters inside `{...}`"),
    ("bad", "keep", "words with `?`, `@NNN;` or `'`"),
    ("length", "all", "dropped words and line length"),
    ("mid", "notlast", "mid-line includes the first word"),
    ("mid", "notfirst", "mid-line includes the last word"),
]


def published(repo):
    """Deciding rows D01-D33 as (id, key, value text, file:line)."""
    with open(os.path.join(repo, "results", "t089.md"), encoding="utf-8") as f:
        text = f.read().splitlines()
    shares, changes = [], []
    lines = None
    for number, line in enumerate(text, 1):
        at = f"results/t089.md:{number}"
        cells = [c.strip() for c in line.strip("|").split("|")]
        if cells[0] in LABELS:
            e = LABELS[cells[0]]
            for column, cell in zip(COLUMNS, cells[1:]):
                value = re.sub(r"\s*(%|pts)$", "", cell)
                if column == "change":
                    changes.append((f"{e}.change", value, at))
                else:
                    shares.append((f"{e}.{column}", value, at))
        found = re.match(r"lines: short (\d+), long (\d+)", line)
        if found:
            lines = [("lines.short", found[1], at), ("lines.long", found[2], at)]
    with open(os.path.join(repo, "findings.csv"), encoding="utf-8", newline="") as f:
        for row in csv.reader(f):
            if row and row[0] == "F086":
                number = next(i for i, t in enumerate(open(f.name, encoding="utf-8"), 1)
                              if t.startswith("F086,"))
                gain = re.search(r"gain ([\d.]+) points", ",".join(row))[1]
                last = [("one_glyph_gain", gain, f"findings.csv:{number}")]
    rows = lines + shares + changes + last
    if len(rows) != 33:
        raise ValueError(f"expected 33 deciding rows, found {len(rows)}")
    return [(f"D{i:02d}", *row) for i, row in enumerate(rows, 1)]


def matches(key, value, computed):
    if key.startswith("lines."):
        return computed == Fraction(value)
    return abs(computed - Fraction(value)) <= TOLERANCE


def evaluate(dl, conv):
    lines = list(rc.read_lines(dl, conv))
    n_lines, cells, _ = rc.count(lines, conv)
    return lines, rc.values(n_lines, cells)


def contributions(lines, conv, key):
    """Per source line, what it adds to the numerators and denominators behind one row."""
    out = {}
    for row in lines:
        n_lines, cells, members = rc.count([row], conv)
        if not members:
            continue
        parts = key.split(".")
        if key.startswith("lines."):
            item = n_lines[parts[1]]
        else:
            if key == "one_glyph_gain":
                wanted = [(g, "final", ["y", "m", "lr"]) for g in rc.GROUPS]
            elif parts[1] == "change":
                wanted = [(g, "final", [parts[0]]) for g in rc.GROUPS]
            else:
                wanted = [(parts[2], parts[1], [parts[0]])]
            item = tuple((sum(cells[g, p, e] for e in es), sum(cells[g, p, e] for e in rc.ENDINGS))
                         for g, p, es in wanted)
            if not any(b for _, b in item):
                continue
        if item:
            out[row[0]] = item
    return out


def main():
    rc.below_normal()
    repo, dl, out = sys.argv[1:4]
    os.makedirs(out, exist_ok=True)
    rows = published(repo)
    readings = {"judged": rc.JUDGED, "committed_reader": dict(rc.JUDGED, braces="keep"),
                "blind": rc.BLIND}
    done = {name: evaluate(dl, conv) for name, conv in readings.items()}

    with open(os.path.join(out, "checks.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["reading", "row", "name", "published", "published_at", "computed", "exact",
                    "result", "cases"])
        for name, (lines, values) in done.items():
            for row_id, key, value, at in rows:
                ok = matches(key, value, values[key])
                cases = ""
                if not ok:
                    # ZL3b lines whose share of this row differs from the judged reading
                    mine = contributions(lines, readings[name], key)
                    base = contributions(done["judged"][0], rc.JUDGED, key)
                    differ = sorted(n for n in set(mine) | set(base) if mine.get(n) != base.get(n))
                    cases = " ".join(f"ZL3b-n.txt:{n}" for n in differ)
                w.writerow([name, row_id, key, value, at, f"{float(values[key]):.4f}",
                            str(values[key]), "match" if ok else "FAIL", cases])
            passed = sum(matches(k, v, values[k]) for _, k, v, _ in rows)
            print(f"{name}\t{passed} of {len(rows)} match")

    for name, (_, v) in done.items():
        print(f"{name}: one-glyph gain {float(v['one_glyph_gain']):.4f}, "
              f"{float(v['one_glyph_gain'] + v['dy.change']):.4f} if -dy words counted as one-glyph")

    ties = [(r, k) for r, k, v, _ in rows if not k.startswith("lines.")
            and abs(done["judged"][1][k] - Fraction(v)) == TOLERANCE]
    print(f"exact ties in judged reading: {ties}")

    # Negative control: every published value moved by one printed step must fail.
    caught = sum(not matches(k, str(Fraction(v) + step), done["judged"][1][k])
                 for _, k, v, _ in rows
                 for step in [1 if k.startswith("lines.") else Fraction(1, 10) * sign
                              for sign in (1, -1)])
    print(f"negative control: {caught} of {2 * len(rows)} shifted values fail")

    with open(os.path.join(out, "toggles.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["step", "key", "judged", "other", "short_lines", "long_lines", "rows_matching",
                    "m_final_short", "m_final_long", "dy_change", "in_change", "one_glyph_gain"])
        for key, other, step in TOGGLES:
            _, v = evaluate(dl, dict(rc.JUDGED, **{key: other}))
            passed = sum(matches(k, value, v[k]) for _, k, value, _ in rows)
            w.writerow([step, key, rc.JUDGED[key], other, int(v["lines.short"]),
                        int(v["lines.long"]), passed] +
                       [f"{float(v[k]):.2f}" for k in ["m.final.short", "m.final.long",
                                                       "dy.change", "in.change",
                                                       "one_glyph_gain"]])
            print(f"{key}={other}\t{int(v['lines.short'])}/{int(v['lines.long'])}\t{passed}")


if __name__ == "__main__":
    main()
