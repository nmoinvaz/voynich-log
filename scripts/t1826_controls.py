"""Exercise issue checks with saved data in a temporary directory."""

import csv
import io
import json
import subprocess
import tempfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

import check_issues


def issue(number, task, state, *labels):
    return dict(number=number, title=f"{task}: example", state=state, labels=list(labels))


def expect(root, label, statuses, issues, code, report):
    with (root / "tasks.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["id", "status"])
        for number, status in enumerate(statuses, 1):
            writer.writerow([f"T{number:03}", status])
    path = root / "issues.json"
    path.write_text(json.dumps(issues), encoding="utf-8")
    before = {p: p.read_bytes() for p in root.iterdir()}
    output = io.StringIO()
    with redirect_stdout(output), redirect_stderr(output), patch("subprocess.run") as request:
        if issues is None:
            request.side_effect = subprocess.CalledProcessError(1, "request")
            actual = check_issues.main([], root)
            request.assert_called_once()
        else:
            actual = check_issues.main(["--issues", str(path)], root)
            request.assert_not_called()
    if code != actual or output.getvalue() != report:
        raise AssertionError(f"{label} exited {actual}\n{output.getvalue()}")
    if before != {p: p.read_bytes() for p in root.iterdir()}:
        raise AssertionError("fixture changed")
    print(f"{label} passed (exit {actual})")
    print(report, end="")


def controls(root):
    expect(root, "Planted mismatches", ["done", "done", "dropped", "running", "open"], [
        issue(12, "T002", "closed"), issue(9, "T002", "CLOSED"),
        issue(8, "T003", "open"), issue(7, "T004", "closed", "running"),
        issue(6, "T005", "OPEN", {"name": "Running"}), issue(5, "T900", "open"),
    ], 1, """T001 (done): no issue
T002 (done) #9, #12: multiple issues
T003 (dropped) #8: open for finished task
T004 (running) #7: closed for active task
T005 (open) #6: stale running label
T900 #5: unknown task
5 tasks, 6 issues, 0 without a leading task ID
no issue: 1
multiple issues: 1
open for finished task: 1
closed for active task: 1
stale running label: 1
unknown task: 1
6 hits
""")
    expect(root, "Overlapping checks", ["done", "superseded", "open"], [
        issue(1, "T001", "closed"), issue(2, "T001", "open", "running"),
        issue(3, "T002", "open"), issue(4, "T003", "closed"),
    ], 1, """T001 (done) #1, #2: multiple issues
T001 (done) #2: open for finished task
T001 (done) #2: stale running label
T002 (superseded) #3: open for finished task
T003 (open) #4: closed for active task
3 tasks, 4 issues, 0 without a leading task ID
no issue: 0
multiple issues: 1
open for finished task: 2
closed for active task: 1
stale running label: 1
unknown task: 0
5 hits
""")
    statuses = ["done", "open", "running", "dropped", "superseded", "blocked", "queued"]
    expect(root, "Clean data", statuses, [
        issue(1, "T001", "closed"), issue(2, "T002", "open", "not running"),
        issue(3, "T003", "open", "running"), issue(4, "T004", "closed"),
        issue(5, "T005", "closed"), issue(6, "T006", "open"), issue(7, "T007", "closed"),
        issue(8, "See T001", "open"), issue(9, "T001a", "open"),
        dict(issue(10, "T001", "open"), pull_request={}),
    ], 0, """7 tasks, 9 issues, 2 without a leading task ID
no issue: 0
multiple issues: 0
open for finished task: 0
closed for active task: 0
stale running label: 0
unknown task: 0
0 hits
""")
    expect(root, "Repeated number", statuses, [issue(1, "T001", "closed")] * 2, 2,
           "Cannot check issues: invalid or duplicate issue number\n")
    expect(root, "Missing fields", statuses, [{"number": 1}], 2,
           "Cannot check issues: invalid fields on issue #1\n")
    expect(root, "Request failure", statuses, None, 2,
           "Cannot check issues: issue request failed\n")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        controls(Path(directory))
