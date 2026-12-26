"""Exercise the ledger checker on temporary copies of the ledger headers."""

import csv
import io
import subprocess
import tempfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import check_ledger


def write_copy(root, name, rows, omit=None):
    with (check_ledger.ROOT / name).open(encoding="utf-8", newline="") as source:
        columns = [key for key in next(csv.reader(source)) if key != omit]
    with (root / name).open("w", encoding="utf-8", newline="") as target:
        writer = csv.DictWriter(target, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def expect(root, label, code, report):
    output = io.StringIO()
    with redirect_stdout(output), redirect_stderr(output):
        actual = check_ledger.main(root)
    if actual != code or output.getvalue() != report:
        raise SystemExit(f"{label} failed with exit {actual}\n{output.getvalue()}")
    print(f"{label} passed (exit {actual})")
    print(report, end="")


def controls(root):
    subprocess.run(["git", "clone", "--shared", "--quiet", "--no-checkout",
                    str(check_ledger.ROOT), str(root)], check=True)
    subprocess.run(["git", "read-tree", "HEAD"], cwd=root, check=True)

    tasks = [
        dict(id="T001", status="done", finding_ids="F999 F1000"),
        dict(id="T002", status="running", finding_ids="F404"),
    ]
    findings = [
        dict(id="F999", task_id="T001", result_file="tasks.csv, findings.csv"),
        dict(id="F1000", task_id="T001", result_file=""),
    ]
    (root / "untracked.txt").touch()
    write_copy(root, "tasks.csv", tasks + [
        dict(id="T001", status="unknown"),
        dict(id="T003", status="done", finding_ids="F999 F404"),
    ])
    write_copy(root, "findings.csv", findings + [
        dict(id="F1000", task_id="T404"),
        dict(id="F998", task_id="T003", result_file="tasks.csv, untracked.txt"),
    ])
    planted = """tasks.csv record 4 (T001) duplicate task ID
tasks.csv record 4 (T001) unknown status 'unknown'
tasks.csv record 5 (T003) missing finding F404
findings.csv record 4 (F1000) duplicate finding ID
findings.csv record 4 (F1000) missing task T404
findings.csv record 5 (F998) out of order after F1000
findings.csv record 5 (F998) untracked result untracked.txt
4 tasks, 4 findings, 7 hits
"""
    expect(root, "Planted errors", 1, planted)
    subprocess.run(["git", "add", "--force", "--", "untracked.txt"], cwd=root, check=True)
    expect(root, "Staged result absent from HEAD", 1, planted)
    write_copy(root, "tasks.csv", tasks)
    write_copy(root, "findings.csv", findings)
    expect(root, "Clean ledger", 0, "2 tasks, 2 findings, 0 hits\n")
    write_copy(root, "findings.csv", findings + [
        dict(id="F1002", task_id="T001", result_file="scripts, results/"),
    ])
    expect(root, "Directories and ID gap", 1, """findings.csv record 4 (F1002) result is a directory scripts
findings.csv record 4 (F1002) result is a directory results/
2 tasks, 3 findings, 2 hits
""")
    write_copy(root, "tasks.csv", [], omit="status")
    expect(root, "Missing column", 2, "Cannot check ledger: tasks.csv missing columns: status\n")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        controls(Path(directory))
