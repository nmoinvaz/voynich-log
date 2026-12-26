"""Plan removal of finished linked worktrees. Run from the ledger checkout."""

import argparse
import csv
import os
from pathlib import Path
import re
import subprocess
import sys


FINISHED = {"done", "dropped", "superseded"}
TASK = re.compile(r"(?<![a-z0-9])t[0-9]+(?![a-z0-9])", re.I | re.ASCII)


class CheckError(Exception):
    pass


def git(root, *args, data=b"", scan=False):
    result = subprocess.run(
        ["git", "--no-optional-locks", "--no-replace-objects", *args],
        cwd=root, input=data, capture_output=True,
        env=dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_NO_LAZY_FETCH="1"),
    )
    # A directory access warning can mean the file list is incomplete.
    if result.returncode or (scan and result.stderr):
        raise CheckError(f"{args[0]} failed or incomplete")
    return os.fsdecode(result.stdout)


def read_tasks(root):
    tasks = {}
    with (root / "tasks.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.DictReader(stream, strict=True)
        if not {"id", "status"}.issubset(rows.fieldnames or []):
            raise CheckError("missing task columns")
        for row in rows:
            task = row["id"]
            if (not TASK.fullmatch(task or "") or task in tasks
                    or not row["status"] or None in row or None in row.values()):
                raise CheckError(f"invalid or duplicate task at line {rows.line_num}")
            tasks[task] = row["status"]
    return tasks


def worktrees(root):
    listing = git(root, "worktree", "list", "--porcelain", "-z", scan=True)
    if not listing.endswith("\0\0"):
        raise CheckError("incomplete worktree list")
    trees = {}
    for record in listing[:-2].split("\0\0"):
        fields = dict(item.split(" ", 1) if " " in item else (item, "")
                      for item in record.split("\0"))
        path = Path(fields["worktree"])
        if not path.is_absolute() or path in trees:
            raise CheckError("invalid worktree path")
        trees[path] = fields
    return trees


def remote_exclusions(root):
    # A deleted remote branch can still have a local tracking reference.
    tips = set()
    incomplete = False
    for remote in git(root, "remote").splitlines():
        try:
            refs = git(root, "ls-remote", "--refs", "--", remote, "refs/heads/*")
        except CheckError:
            incomplete = True
            continue
        tips.update(line.split("\t")[0] for line in refs.splitlines())
    data = "".join(tip + "\n" for tip in sorted(tips)).encode("ascii")
    objects = git(root, "cat-file", "--batch-check=%(objectname) %(objecttype)", data=data)
    known = {line.split()[0] for line in objects.splitlines() if line.endswith(" commit")}
    exclusions = "".join("^" + tip + "\n" for tip in sorted(known)).encode("ascii")
    return exclusions, incomplete or known != tips


def task_reason(path, fields, tasks):
    ids = {item.upper() for name in (path.name, fields.get("branch", ""))
           for item in TASK.findall(name)}
    if not ids:
        return "unknown task"
    if len(ids) > 1:
        return "conflicting tasks " + ", ".join(sorted(ids))
    task = ids.pop()
    if task not in tasks:
        return f"unknown task {task}"
    if tasks[task] not in FINISHED:
        return f"{task} is {tasks[task]!r}"
    return None


def file_reasons(path):
    reasons = []
    if git(path, "status", "--porcelain", "-z", "--untracked-files=no",
           "--ignore-submodules=none", scan=True):
        reasons.append("tracked changes")
    # Status can hide edits to assume-unchanged or skip-worktree entries.
    entries = git(path, "ls-files", "-v", "-z", scan=True)
    if any(entry and entry[0] != "H" for entry in entries.split("\0")):
        reasons.append("index entries require review")
    # Omit exclusion rules so ignored files also block removal.
    others = git(path, "ls-files", "--others", "-z", scan=True)
    for name in others.split("\0"):
        if name:
            size = (path / name).lstat().st_size
            reasons.append(f"untracked {name!r} ({size} bytes)")
    return reasons


def inspect_tree(root, path, fields, tasks, exclusions, incomplete):
    reasons = []
    if path == root or path in root.parents:
        reasons.append("invoking checkout")
    if "locked" in fields:
        reasons.append("locked")
    if not fields.get("branch", "").startswith("refs/heads/") or not fields.get("HEAD"):
        reasons.append("detached or missing branch")
    reason = task_reason(path, fields, tasks)
    if reason:
        reasons.append(reason)
    if "prunable" in fields or path.is_symlink() or not (path / ".git").is_file():
        return reasons + ["missing or invalid linked checkout"]
    reasons.extend(file_reasons(path))
    if not reasons:
        # A remote containing the tip also contains every ancestor.
        if git(root, "rev-list", "--max-count=1", fields["HEAD"], "--stdin", data=exclusions):
            reasons.append("remote coverage unverified" if incomplete else
                           "unpushed commit or no remote branch")
    return reasons


def run(go):
    # Inherited overrides could make every check read the same index or checkout.
    if any(key in os.environ for key in (
        "GIT_DIR", "GIT_COMMON_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"
    )):
        raise CheckError("repository or index override in environment")
    root = Path(git(None, "rev-parse", "--show-toplevel").removesuffix("\n"))
    tasks = read_tasks(root)
    trees = worktrees(root)
    # The first record is always the main checkout, even when invoked elsewhere.
    main = next(iter(trees))
    print(f"KEEP {str(main)!r} (main checkout)")
    if len(trees) == 1:
        return 0
    exclusions, incomplete = remote_exclusions(root)
    failed = False
    for path, fields in trees.items():
        if path == main:
            continue
        label = repr(str(path))
        try:
            reasons = inspect_tree(root, path, fields, tasks, exclusions, incomplete)
            if not reasons and go:
                current = worktrees(root)
                if (path == next(iter(current)) or current.get(path) != fields
                        or read_tasks(root) != tasks):
                    raise CheckError("checkout or ledger changed")
                reasons = file_reasons(path)
                if not reasons:
                    git(root, "worktree", "remove", "--", str(path))
                    print(f"REMOVED {label}")
                    continue
            if reasons:
                print(f"KEEP {label} ({', '.join(reasons)})")
            else:
                print(f"WOULD REMOVE {label}")
        except (CheckError, OSError) as exc:
            failed = True
            reason = str(exc) if isinstance(exc, CheckError) else "file inspection failed"
            print(f"KEEP {label} ({reason})")
    return int(failed)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--go", action="store_true", help="remove eligible worktrees")
    args = parser.parse_args()
    try:
        return run(args.go)
    except (CheckError, OSError, ValueError, KeyError, csv.Error) as exc:
        reason = str(exc) if isinstance(exc, CheckError) else "cannot read checkout or ledger"
        print(f"Stopped. {reason}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
