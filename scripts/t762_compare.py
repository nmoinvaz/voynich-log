"""Write T762's side-by-side tables from the logged outputs and the reruns. Usage: t762_compare.py > results/t762/compare.md"""
import re
from pathlib import Path

RESULTS = Path(__file__).resolve().parents[1] / "results"
FILES = ("t413d/t413d", "t413d/t413d2", "t418a/t418a", "t418b/t418b", "t418f/t418f")
READINGS = ("logged", "rare", "written", "written-pf")


def blocks(path):
    """(title, [table rows]), [verdict lines]"""
    title, tables, verdicts, previous = "", [], [], False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            title = line[3:]
        is_row = line.startswith("|")
        if is_row and not previous:
            tables.append([])
        if is_row and not set(line) <= set("|-: "):
            tables[-1].append([c.strip() for c in line.strip("|").split("|")])
        if re.match(r"- |Controls:", line):
            verdicts.append(line.removeprefix("- ").strip())
        previous = is_row
    return title, tables, verdicts


def main():
    out, verdicts, moved, total = [], [], 0, 0
    for name in FILES:
        short = name.split("/")[1]
        runs = {"logged": blocks(RESULTS / f"{name}.md")}
        runs |= {r: blocks(RESULTS / "t762" / r / f"{short}.md") for r in READINGS[1:]}
        title, tables, logged_verdicts = runs["logged"]
        out.append(f"\n## {title}\n")
        for i, table in enumerate(tables):
            head = table[0]
            out += ["| " + " | ".join(["Words", *head]) + " |", "|" + "---|" * (len(head) + 1)]
            for j, row in enumerate(table[1:], 1):
                for reading in READINGS:
                    other = runs[reading][1][i]
                    assert len(other) == len(table) and other[0] == head, f"{name}: table {i} differs in {reading}"
                    out.append("| " + " | ".join([reading, *other[j]]) + " |")
                changed = runs["written"][1][i][j]
                total += sum(bool(re.search(r"\d", c)) for c in row)
                moved += sum(a != b for a, b in zip(row, changed) if re.search(r"\d", a))
            out.append("")
        for k, line in enumerate(logged_verdicts):
            others = [runs[r][2][k] for r in READINGS[1:]]
            strip = lambda v: v.rsplit(": ", 1)[-1] if ": " in v else v
            verdicts.append((short, line.split(":")[0].split(" (p")[0], [strip(v) for v in [line, *others]]))
    print("# T762 · Logged numbers beside the other readings\n")
    print(f"Every table row of the five logged outputs, once per reading. Under `written`, {moved} of {total} "
          "cells with a number differ from the logged one.\n")
    print("## Verdicts\n\n| Script | Line | " + " | ".join(READINGS) + " |\n|---|---|" + "---|" * len(READINGS))
    for script, line, got in verdicts:
        print(f"| {script} | {line} | " + " | ".join(got) + " |")
    print("\n".join(out).rstrip())


if __name__ == "__main__":
    main()
