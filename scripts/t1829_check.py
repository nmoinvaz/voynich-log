"""Verify the citation table against the saved locations and ledger text."""

import argparse
import csv
import re
import sys
from collections import Counter
from pathlib import Path

from check_ledger import read_rows


ROOT = Path(__file__).resolve().parents[1]
FIELDS = ("line", "column", "old_id", "new_id", "new_id_2", "sentence_start",
          "sentence", "old_finding", "new_finding", "new_finding_2",
          "decision", "reason", "replacement")
HIT = re.compile(r"STRUCTURE.md:(\d+):(\d+) (F\d+) corrected or replaced by (F\d+)(?:, (F\d+))?")
REF = re.compile(r"\b[FT]\d+\b")
NUMBER = re.compile(r"(?<!\d)[+−-]?(?:(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?|\.\d+)%?")


def sources(root):
    lines = (root / "STRUCTURE.md").read_text(encoding="utf-8").splitlines()
    findings = {}
    for row in read_rows(root / "findings.csv", {"id", "finding"}):
        fid = row["id"]
        if not fid or fid in findings:
            raise ValueError(f"empty or duplicate finding {fid}")
        findings[fid] = row["finding"]
    report = (root / "results/t1824/structure.txt").read_text(encoding="utf-8").splitlines()
    if len(report) < 2 or report[-1] != f"{len(report) - 1} hits":
        raise ValueError("invalid hit total")
    hits = {}
    for entry in report[:-1]:
        match = HIT.fullmatch(entry)
        if not match:
            raise ValueError(f"invalid hit {entry}")
        line, column, old, new, other = match.groups("")
        pos = int(line), int(column)
        if pos in hits or not 1 <= pos[0] <= len(lines) or pos[1] < 1:
            raise ValueError(f"invalid or duplicate location {pos}")
        text = lines[pos[0] - 1]
        ref = REF.match(text, pos[1] - 1)
        if not ref or ref[0] != old:
            raise ValueError(f"citation moved at {pos}")
        hits[pos] = dict(old_id=old, new_id=new, new_id_2=other,
                         old_finding=findings[old], new_finding=findings[new],
                         new_finding_2=findings[other] if other else "")
    return lines, hits


def numbers(text):
    return set(NUMBER.findall(REF.sub(" ", text)))


def errors(rows, lines, hits):
    seen = set()
    for row in rows:
        pos = int(row["line"]), int(row["column"])
        if pos not in hits or pos in seen:
            yield f"{pos} unexpected or repeated location"
            continue
        seen.add(pos)
        source = hits[pos]
        for field, expected in source.items():
            if row[field] != expected:
                yield f"{pos} incorrect {field}"
        start = int(row["sentence_start"]) - 1
        sentence = row["sentence"]
        end = start + len(sentence)
        if not (0 <= start < pos[1] and pos[1] - 1 + len(source["old_id"]) <= end
                and lines[pos[0] - 1][start:end] == sentence):
            yield f"{pos} sentence does not cover the source citation"
        decision = row["decision"]
        wording = row["replacement"].strip()
        if decision not in {"keep", "update", "unclear"} or not row["reason"].strip():
            yield f"{pos} missing decision or reason"
        if (decision == "update") != bool(wording):
            yield f"{pos} inconsistent replacement"
        if wording:
            allowed = {source["new_id"], source["new_id_2"]}
            evidence = source["new_finding"] + " " + source["new_finding_2"]
            allowed.update(REF.findall(evidence))
            if set(REF.findall(wording)) - allowed:
                yield f"{pos} unsupported citation"
            extra = numbers(wording) - numbers(evidence)
            if extra:
                yield f"{pos} unsupported numbers {', '.join(sorted(extra))}"
    for pos in sorted(hits.keys() - seen):
        yield f"{pos} missing location"


def verify(root, path):
    lines, hits = sources(root)
    rows = read_rows(path, set(FIELDS))
    problems = list(errors(rows, lines, hits))
    if problems:
        for problem in problems:
            print(problem)
        return 1
    counts = Counter(row["decision"] for row in rows)
    print(f"{len(hits)} hits covered once, {len({row['old_id'] for row in rows})} original findings")
    print(", ".join(f"{key} {counts[key]}" for key in ("keep", "update", "unclear")))
    print("Source text, locations and replacement numbers verified")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", nargs="?", type=Path, default=ROOT / "results/t1829/citations.csv")
    try:
        sys.exit(verify(ROOT, parser.parse_args().table))
    except (OSError, ValueError, KeyError, csv.Error) as error:
        print(f"Cannot verify citations: {error}", file=sys.stderr)
        sys.exit(2)
