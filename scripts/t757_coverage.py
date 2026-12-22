"""Check input coverage independently of the worker's locus pattern."""
from collections import Counter
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t757_edits import LOCUS, runner, verify
from t757_rows import check_gate


def classify(line):
    if not line.strip() or line.startswith("#"):
        return "Comment", 0
    head, sep, tail = line.partition(">")
    text = re.sub(r"<[^>]*>", "", tail if sep else line)
    n = text.count(",")
    if not LOCUS.match(line):
        verify(n == 0, "uncovered comma")
        return "Outside", n
    numeric = bool(re.match(r"^<f\d+[rv]\d?\.", head))
    kind = "Paragraph" if head.split(",", 1)[1].lstrip("@+*=~&/!").startswith("P") else "Other"
    return ("Numeric" if numeric else "Named")+"-"+kind, n


def main(source, fault):
    check_gate(source, "original")
    totals, commas = Counter(), Counter()
    for line in source.read_text().splitlines():
        kind, n = classify(line)
        totals[kind] += 1
        commas[kind] += n
        verify(n == len(line)-len(runner.join_line(line)), "unaccounted separator")
    if fault:
        classify("<fExample.no-index,@P0>abc,def")
    verify(sum(commas.values()) == 2748 and commas["Numeric-Paragraph"] == 2460, "source coverage")
    print("# T757 · Comma coverage outside markup")
    print("\n| Record kind | Lines | Text commas |\n|---|---:|---:|")
    for key in sorted(totals):
        print(f"| {key} | {totals[key]} | {commas[key]} |")


if __name__ == "__main__":
    main(Path(sys.argv[1]) / runner.base.ZL, "--mutate=record" in sys.argv)
