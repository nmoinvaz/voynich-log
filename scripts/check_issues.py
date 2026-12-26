"""Compare ledger tasks with live issues or a saved issue list."""

import argparse
import csv
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

from check_ledger import read_rows


ROOT = Path(__file__).resolve().parents[1]
ENDPOINT = ("repos/nmoinvaz/voynich-log/issues?state=all&per_page=100"
            "&sort=created&direction=asc")
TASK = re.compile(r"T[0-9]+\b")
KINDS = ("no issue", "multiple issues", "open for finished task",
         "closed for active task", "stale running label", "unknown task")


def live_issues():
    # Project one issue per line across all pages. The endpoint also lists pull requests.
    query = '.[] | select(has("pull_request") | not) | {number,title,state,labels: [.labels[].name]}'
    result = subprocess.run(["gh", "api", "--method", "GET", "--paginate", ENDPOINT,
                             "--jq", query], capture_output=True, check=True, encoding="utf-8")
    return [json.loads(line) for line in result.stdout.split("\n") if line.strip()]


def read_tasks(path):
    tasks = {}
    for row in read_rows(path, {"id", "status"}):
        task = row["id"]
        if not TASK.fullmatch(task) or task in tasks or not row["status"].strip():
            raise ValueError(f"invalid or duplicate task {task!r}")
        tasks[task] = row["status"]
    return tasks


def group_issues(issues):
    if not isinstance(issues, list):
        raise ValueError("expected an issue array")
    groups = defaultdict(list)
    seen = set()
    ignored = 0
    for issue in issues:
        if not isinstance(issue, dict):
            raise ValueError("invalid issue record")
        if "pull_request" in issue:
            continue
        number = issue.get("number")
        if type(number) is not int or number < 1 or number in seen:
            raise ValueError("invalid or duplicate issue number")
        seen.add(number)
        title, state, labels = (issue.get(key) for key in ("title", "state", "labels"))
        if (not isinstance(title, str) or not isinstance(state, str)
                or state.lower() not in {"open", "closed"} or not isinstance(labels, list)):
            raise ValueError(f"invalid fields on issue #{number}")
        names = [label.get("name") if isinstance(label, dict) else label for label in labels]
        if any(not isinstance(name, str) or not name for name in names):
            raise ValueError(f"invalid label on issue #{number}")
        match = TASK.match(title)
        if not match:
            ignored += 1
            continue
        running = any(name.casefold() == "running" for name in names)
        groups[match[0]].append((number, state.lower(), running))
    return groups, len(seen), ignored


def check(tasks, groups):
    for task in sorted(tasks.keys() | groups.keys(), key=lambda key: (int(key[1:]), key)):
        issues = sorted(groups.get(task, []))
        if task not in tasks:
            for number, _, _ in issues:
                yield "unknown task", f"{task} #{number}"
            continue
        status = tasks[task]
        where = f"{task} ({status})"
        if not issues:
            yield "no issue", where
        elif len(issues) > 1:
            numbers = ", ".join(f"#{number}" for number, _, _ in issues)
            yield "multiple issues", f"{where} {numbers}"
        for number, state, running in issues:
            item = f"{where} #{number}"
            if state == "open" and status in {"done", "dropped", "superseded"}:
                yield "open for finished task", item
            if state == "closed" and status in {"open", "running"}:
                yield "closed for active task", item
            if running and status != "running":
                yield "stale running label", item


def main(argv=None, root=ROOT):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--issues", type=Path, help="read a saved issue array instead of live issues")
    args = parser.parse_args(argv)
    try:
        tasks = read_tasks(root / "tasks.csv")
        issues = json.loads(args.issues.read_text(encoding="utf-8")) if args.issues else live_issues()
        groups, total, ignored = group_issues(issues)
        hits = list(check(tasks, groups))
    except subprocess.CalledProcessError:
        print("Cannot check issues: issue request failed", file=sys.stderr)
        return 2
    except (OSError, ValueError, csv.Error) as error:
        print(f"Cannot check issues: {error}", file=sys.stderr)
        return 2

    counts = Counter()
    for kind, detail in hits:
        print(f"{detail}: {kind}")
        counts[kind] += 1
    print(f"{len(tasks)} tasks, {total} issues, {ignored} without a leading task ID")
    for kind in KINDS:
        print(f"{kind}: {counts[kind]}")
    print(f"{len(hits)} hits")
    return int(bool(hits))


if __name__ == "__main__":
    sys.exit(main())
