"""Exercise the worktree plan and removal in a disposable local clone."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

import prune_worktrees


def git(root, *args):
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def check(scratch):
    remote = scratch / "upstream"
    root = scratch / "main-t001"
    git(scratch, "init", "--bare", "-b", "main", str(remote))
    git(scratch, "clone", str(remote), str(root))
    os.chdir(root)
    (root / "tasks.csv").write_text(
        "id,status\nT001,done\nT002,running\nT003,dropped\nT004,superseded\n",
        encoding="utf-8",
    )
    (root / ".gitignore").write_text("*.cache\n", encoding="utf-8")
    git(root, "add", "tasks.csv", ".gitignore")
    git(root, "commit", "-m", "Create a test ledger")
    git(root, "push", "origin", "main")

    def link(folder, branch):
        path = scratch / folder
        git(root, "worktree", "add", "-b", branch, str(path))
        return path

    def invoke(*args, expected=0):
        output = StringIO()
        with patch.object(sys, "argv", ["prune_worktrees.py", *args]), \
                redirect_stdout(output), redirect_stderr(output):
            code = prune_worktrees.main()
        report = output.getvalue().replace(str(scratch), "<scratch>")
        require(code == expected, f"unexpected exit {code}")
        require("PRIVATE" not in report, "leaked file contents")
        print(" ".join(args) or "dry run", "exit", code)
        print(report, end="")
        return report

    clean = link("clean", "runs/i1-t001")
    plan = invoke()
    require("WOULD REMOVE '<scratch>/clean'" in plan and clean.exists(), "positive control")
    print("PASS positive control", flush=True)

    tracked = link("tracked", "runs/edit-t001")
    (tracked / "tasks.csv").write_bytes(b"PRIVATE")
    untracked = link("untracked", "runs/new-t001")
    (untracked / "file name").write_bytes(b"PRIVATE")
    local = link("local", "runs/local-t001")
    git(local, "commit", "--allow-empty", "-m", "Keep this local commit")
    running = link("running", "runs/i2-t002")
    unknown = link("unknown", "runs/i3-t999")
    kept = [root, tracked, untracked, local, running, unknown]
    plan = invoke()
    require(plan.count("WOULD REMOVE") == 1 and clean.exists(), "dry run")
    require(all(path.is_dir() for path in kept), "dry run removed a fixture")
    for expected in ("main checkout", "tracked changes", "untracked 'file name' (7 bytes)",
                     "unpushed commit", "T002 is 'running'", "unknown task T999"):
        require(expected in plan, expected)
    first = invoke("--go")
    require(first == plan.replace("WOULD REMOVE", "REMOVED"), "plan mismatch")
    require(not clean.exists(), "finished tree survived")
    second = invoke("--go")
    require("REMOVE" not in second and second.count("KEEP ") == len(kept), "second pass")
    require(all(path.is_dir() for path in kept), "removed a protected fixture")
    require((tracked / "tasks.csv").read_bytes() == b"PRIVATE", "lost tracked edit")
    require((untracked / "file name").read_bytes() == b"PRIVATE", "lost untracked file")
    print("PASS required fixtures and second pass")

    # Leave a stale tracking reference after the branch disappears upstream.
    git(local, "push", "origin", "HEAD:refs/heads/temporary")
    git(remote, "update-ref", "-d", "refs/heads/temporary")
    git(root, "rev-parse", "--verify", "refs/remotes/origin/temporary")
    ignored = link("ignored", "runs/ignored-t001")
    (ignored / "nested").mkdir()
    (ignored / "nested" / "a\nb.cache").write_bytes(b"PRIVATE")
    staged = link("staged", "runs/staged-t001")
    (staged / "extra").write_bytes(b"PRIVATE")
    git(staged, "add", "extra")
    hidden = link("hidden", "runs/hidden-t001")
    git(hidden, "update-index", "--assume-unchanged", "tasks.csv")
    (hidden / "tasks.csv").write_bytes(b"PRIVATE")
    conflict = link("conflict-t001", "runs/i4-t002")
    locked = link("locked", "runs/locked-t001")
    git(root, "worktree", "lock", str(locked))
    detached = scratch / "detached-t001"
    git(root, "worktree", "add", "--detach", str(detached))
    dropped = link("folder-T003", "runs/by-folder")
    superseded = link("superseded", "runs/i5-t004")
    git(root, "commit", "--allow-empty", "-m", "Advance the remote branch")
    git(root, "push", "origin", "main")

    extra = invoke("--go")
    require("untracked 'nested/a\\nb.cache' (7 bytes)" in extra, "ignored path")
    kept.extend([ignored, staged, hidden, conflict, locked, detached])
    require(all(path.is_dir() for path in kept), "lost protected worktree")
    require(not dropped.exists() and not superseded.exists(), "missed remote ancestor")
    require(extra.count("REMOVED ") == 2, "unexpected additional removal")
    # Only a second remote has the local branch.
    backup = scratch / "backup"
    git(scratch, "init", "--bare", str(backup))
    git(root, "remote", "add", "backup", str(backup))
    git(local, "push", "backup", "HEAD:refs/heads/saved")
    with patch.dict(os.environ, GIT_INDEX_FILE=str(root / ".git" / "index")):
        invoke("--go", expected=1)
    require(local.exists(), "index override allowed removal")
    os.chdir(local)
    invoke("--go")
    require(local.exists(), "removed invoking checkout")
    os.chdir(root)
    invoke("--go")
    require(not local.exists(), "missed second remote")
    kept.remove(local)
    (root / "tasks.csv").write_bytes(b"id,status\nT001,done\nT001,running\n")
    invoke("--go", expected=1)
    require(all(path.is_dir() for path in kept), "invalid ledger allowed removal")
    print("PASS additional controls")


if __name__ == "__main__":
    original = Path.cwd()
    with TemporaryDirectory() as directory:
        try:
            check(Path(directory).resolve())
        finally:
            os.chdir(original)
