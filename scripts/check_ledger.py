"""Check task and finding links without changing the ledger."""

import csv
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATUSES = {"blocked", "done", "dropped", "open", "queued", "running", "superseded"}


def read_rows(path, required):
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        missing = required.difference(reader.fieldnames or [])
        if missing:
            raise ValueError(f"{path.name} missing columns: {', '.join(sorted(missing))}")
        rows = []
        for number, row in enumerate(reader, 2):
            if None in row or None in row.values():
                raise ValueError(f"{path.name} record {number} has the wrong field count")
            rows.append(row)
        return rows


def tracked_files(root):
    # Staged paths can differ from the checked-out commit.
    diff = subprocess.run(["git", "diff-index", "--cached", "--quiet", "HEAD", "--"], cwd=root)
    if diff.returncode == 0:
        command = ["git", "ls-files", "-z"]
    elif diff.returncode == 1:
        command = ["git", "ls-tree", "-rz", "--name-only", "HEAD"]
    else:
        raise ValueError("cannot compare the index with HEAD")
    paths = subprocess.check_output(command, cwd=root)
    return set(paths.decode("utf-8", "surrogateescape").split("\0")[:-1])


def check(tasks, findings, tracked):
    task_ids = {row["id"] for row in tasks}
    finding_ids = {row["id"] for row in findings}
    seen = set()
    for number, task in enumerate(tasks, 2):
        tid = task["id"]
        where = f"tasks.csv record {number} ({tid})"
        if tid in seen:
            yield f"{where} duplicate task ID"
        seen.add(tid)
        status = task["status"]
        if status not in STATUSES:
            yield f"{where} unknown status {status!r}"
        if status == "done":
            for fid in task["finding_ids"].split():
                if fid not in finding_ids:
                    yield f"{where} missing finding {fid}"

    seen.clear()
    previous = None
    for number, finding in enumerate(findings, 2):
        fid = finding["id"]
        where = f"findings.csv record {number} ({fid})"
        if fid in seen:
            yield f"{where} duplicate finding ID"
        seen.add(fid)
        if not re.fullmatch(r"F[0-9]+", fid):
            yield f"{where} invalid finding ID"
            previous = None
        else:
            if previous and int(fid[1:]) < int(previous[1:]):
                yield f"{where} out of order after {previous}"
            previous = fid
        if finding["task_id"] not in task_ids:
            yield f"{where} missing task {finding['task_id']}"
        for part in finding["result_file"].split(","):
            path = part.strip()
            if not path or path in tracked:
                continue
            prefix = path.rstrip("/") + "/"
            if any(name.startswith(prefix) for name in tracked):
                yield f"{where} result is a directory {path}"
            else:
                yield f"{where} untracked result {path}"


def main(root=ROOT):
    try:
        tasks = read_rows(root / "tasks.csv", {"id", "status", "finding_ids"})
        findings = read_rows(root / "findings.csv", {"id", "task_id", "result_file"})
        hits = list(check(tasks, findings, tracked_files(root)))
    except (OSError, ValueError, csv.Error, subprocess.CalledProcessError) as error:
        print(f"Cannot check ledger: {error}", file=sys.stderr)
        return 2
    for hit in hits:
        print(hit)
    print(f"{len(tasks)} tasks, {len(findings)} findings, {len(hits)} hits")
    return int(bool(hits))


if __name__ == "__main__":
    sys.exit(main())
