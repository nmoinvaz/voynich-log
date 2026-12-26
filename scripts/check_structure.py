"""Check explicit task and finding citations in STRUCTURE.md."""

import csv
import re
import sys
from bisect import bisect_right
from pathlib import Path

from check_ledger import read_rows


ROOT = Path(__file__).resolve().parents[1]
TASK = r"(?P<task>T[0-9]+)(?:[a-z][0-9]*)?"
FINDING = r"(?P<finding>F[0-9]+)"
CITATION = re.compile(rf"\b(?:{TASK}|{FINDING})\b")
PAIR = re.compile(rf"\(\s*{TASK}\s*,\s*{FINDING}\s*\)")
STATE = (r"(?:planned|pending|queued|running|underway|in progress|open|blocked|"
         r"dropped|superseded|unfinished|proposed|todo|to do|cancelled|canceled)")
BEFORE = re.compile(rf"\b{STATE}\b[\s:*-]*(?:task\s+)?\(?\s*$", re.I)
PLAN_LIST = re.compile(r"\b(?:next|planned|pending|queued|todo|to do)\s*:[^.;\n]*$", re.I)
AFTER = re.compile(rf"^\s*(?:\([^()\n]*\)\s*)?[( :]*"
                   rf"(?:(?:is|was|still|remains)\s+)*(?:{STATE}|not done)\b", re.I)

# Keep the direction explicit. A correction to an older finding points backward.
FORWARD = re.compile(
    r"\b(?:(?:corrected|replaced|superseded|retracted|amended|fixed)\s+(?:by|in|at|after)"
    r"|replaced by [^.;()\n]+\(\s*see|(?:corrections?|replacements?)(?:\s+in)?)\b"
    r"[\s:(]*(?:see\s+)?(?:T[0-9]+[\s,(:]*)?"
    r"(?P<ids>F[0-9]+\b(?:\s*(?:,|and|&)\s*(?:and\s+)?F[0-9]+\b)*)", re.I)
SUBJECT = re.compile(r"\b(F[0-9]+)\s+(?:corrects|replaces|supersedes|retracts)"
                     r"\s+(this|it|F[0-9]+)\b", re.I)
SEE = re.compile(r"\bsee\s+(F[0-9]+)\s+for\s+(?:(?:a|the)\s+)?"
                 r"(?:correction|replacement)\b", re.I)


def ledger(path, required):
    rows = {}
    for row in read_rows(path, required | {"id"}):
        key = row["id"]
        if not key or key in rows:
            raise ValueError(f"{path.name} empty or duplicate ID {key!r}")
        if any(not row[field].strip() for field in required):
            raise ValueError(f"{path.name} missing value for {key}")
        rows[key] = row
    return rows


def corrections(row, findings):
    targets = set()
    for field in ("finding", "key_numbers", "controls", "caveats"):
        text = row.get(field, "")
        for match in FORWARD.finditer(text):
            if not re.search(r"\b(?:not|never)\s+$", text[:match.start()], re.I):
                targets.update(re.findall(r"F[0-9]+", match["ids"]))
        for later, earlier in SUBJECT.findall(text):
            if earlier.lower() in {"this", "it"} or earlier == row["id"]:
                targets.add(later)
        targets.update(SEE.findall(text))
    return sorted((fid for fid in targets if fid in findings and int(fid[1:]) > int(row["id"][1:])),
                  key=lambda fid: int(fid[1:]))


def check(text, tasks, findings):
    starts = [0] + [match.end() for match in re.finditer("\n", text)]
    pairs = {match.start("finding"): match["task"] for match in PAIR.finditer(text)}
    for match in CITATION.finditer(text):
        start = match.start()
        line = bisect_right(starts, start)
        where = f"STRUCTURE.md:{line}:{start - starts[line - 1] + 1}"
        task, fid = match.groups()
        if task:
            if task not in tasks:
                yield f"{where} missing task {task}"
                continue
            status = tasks[task]["status"]
            if status != "done":
                before = text[starts[line - 1]:start]
                end = starts[line] if line < len(starts) else len(text)
                after = text[match.end():end]
                if not (BEFORE.search(before) or PLAN_LIST.search(before) or AFTER.search(after)):
                    yield f"{where} result cites {task} with status {status!r}"
        elif fid not in findings:
            yield f"{where} missing finding {fid}"
        else:
            row = findings[fid]
            owner = pairs.get(start)
            if owner in tasks and owner != row["task_id"]:
                yield f"{where} {fid} belongs to {row['task_id']}, cited with {owner}"
            later = corrections(row, findings)
            if later:
                yield f"{where} {fid} corrected or replaced by {', '.join(later)}"


def main(root=ROOT):
    try:
        text = (root / "STRUCTURE.md").read_text(encoding="utf-8")
        tasks = ledger(root / "tasks.csv", {"status"})
        findings = ledger(root / "findings.csv", {"task_id"})
        hits = list(check(text, tasks, findings))
    except (OSError, ValueError, csv.Error) as error:
        print(f"Cannot check structure: {error}", file=sys.stderr)
        return 2
    for hit in hits:
        print(hit)
    print(f"{len(hits)} hits")
    return int(bool(hits))


if __name__ == "__main__":
    sys.exit(main())
