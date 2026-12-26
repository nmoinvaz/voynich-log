"""Run the push controls in a disposable repository."""

from contextlib import redirect_stderr, redirect_stdout
from io import BytesIO, StringIO, TextIOWrapper
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

import check_push


INSTALL = Path(__file__).resolve().with_name("install_push_check.sh")


def require(test, label):
    if not test:
        raise AssertionError(label)


def run(*args, expected=0):
    result = subprocess.run(args, capture_output=True)
    require(result.returncode == expected, f"{args[0]} {args[1]} exit {result.returncode}")
    return result.stdout + result.stderr


def git(*args, **kwargs):
    return run("git", *args, **kwargs)


def head():
    return git("rev-parse", "HEAD").strip().decode()


def commit(name, content):
    path = Path(name)
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(content, int):
        with path.open("wb") as stream:
            stream.truncate(content)
    else:
        path.write_bytes(content)
    git("add", "-f", "--", name)
    git("commit", "-m", "Exercise a push check", "--", name)
    return head()


def check(label, *args, updates="", expected=0, matches=()):
    report = StringIO()
    with patch.object(sys, "argv", ["check_push.py", *args]), \
            patch.object(sys, "stdin", TextIOWrapper(BytesIO(updates.encode()))), \
            redirect_stdout(report), redirect_stderr(report):
        code = check_push.main()
    output = report.getvalue()
    require(code == expected, f"{label} exit {code}")
    require("PRIVATE" not in output, "matching text disclosed")
    for match in matches:
        require(match in output, f"{label} missing {match}")
    print(label, "exit", code, flush=True)
    print(output, end="")
    return output


def controls(scratch):
    os.chdir(scratch)
    git("init", "--bare", "upstream")
    git("init", "-b", "main", "test tree")
    os.chdir("test tree")
    git("remote", "add", "origin", str(scratch / "upstream"))
    hooks = Path(".git/custom hooks").resolve()
    git("config", "core.hooksPath", str(hooks))
    hooks.mkdir(exist_ok=True)
    neighbor = hooks / "post-commit"
    neighbor.write_bytes(b"#!/bin/sh\nexit 0\n")
    neighbor.chmod(0o755)
    base = commit("clean", b"clean\n")
    check("clean root", base, matches=["Checked 1 commits, 0 findings"])
    safe = commit("portable", b"~/work\n<scratch>/file\n")
    check("portable paths", base + "..HEAD")
    run(str(INSTALL), ".")
    installed = (hooks / "pre-push").read_bytes()
    run(str(INSTALL), ".", expected=1)
    require((hooks / "pre-push").read_bytes() == installed, "replaced pre-push")
    require(neighbor.read_bytes() == b"#!/bin/sh\nexit 0\n", "changed adjacent hook")
    git("push", "origin", "main")
    print("install 0, reinstall 1, adjacent hook intact, clean push 0")

    homes = [b"/" + b"Users/", b"/" + b"home/", b"C:" + b"\\Users\\"]
    temps = [b"/private/" + b"tmp/", b"/var/" + b"folders/", b"/" + b"tmp/clau" b"de"]
    leaks = [prefix + b"example" + prefix[-1:] + b"PRIVATE" for prefix in homes + temps]
    cases = [(f"path {i}", b"ok\n" + leak + b"\n", 2,
              "home path" if i < 3 else "temporary path") for i, leak in enumerate(leaks)]
    for folder in ("target", "__pycache__", "dl"):
        cases.append((f"nested/{folder}/item", b"\0", 1, "blocked directory " + folder + "/"))
    cases.append(("large", 50_000_001, 1, "file exceeds 50000000 bytes"))

    positives = []
    for i, (name, content, line, reason) in enumerate(cases):
        oid = commit(name, content)
        location = f"{oid[:12]} {name}:{line}: {reason}"
        positives.append(location)
        check(f"{name} line {line} {reason}", "HEAD^..HEAD", expected=1, matches=[location])
        if i == 0:
            print("PASS positive control", flush=True)
            commit(name, b"ok\n")
            check("middle commit", safe + "..HEAD", expected=1, matches=[location])
            blocked = git("push", "origin", "main", expected=1)
            require(location.encode() in blocked, "hook missed intermediate leak")
            blocked = git("push", "origin", "HEAD:refs/heads/new", expected=1)
            require(location.encode() in blocked, "hook missed branch creation")
            print("existing and new branch pushes exit 1")
            git("worktree", "add", "-b", "sibling", "../sibling", safe)
            git("-C", "../sibling", "push", "origin", "sibling")
            sibling = git("-C", "../sibling", "push", "origin", "main")
            require(b"Checked" not in sibling, "hook ran in sibling")
            print("sibling push exit 0")

    tip = head()
    zero = "0" * len(tip)
    update = f"HEAD {tip} refs/heads/main {safe}\n"
    deletion = f"(delete) {zero} refs/heads/main {safe}\n"
    check("overlapping updates", updates=update * 2 + deletion, expected=1,
          matches=positives + ["10 findings"])
    check("deletion", updates=deletion, matches=["Checked 0 commits"])
    check("report mode", "--report", safe + "..HEAD", matches=positives)
    check("malformed input", "--report", updates="bad\n", expected=2)
    check("bad range", "--report", "missing..HEAD", expected=2)
    commit("large", 50_000_000)
    check("exact size limit", "HEAD^..HEAD")
    commit("edit", b"1\n2\n3\n4\n5\n6\n7\n8\n9\n")
    commit("edit", b"1\n" + leaks[0] + b"\n3\n4\n5\n6\n7\n8\n++ " + leaks[-1] + b"\n")
    check("separate hunks", "HEAD^..HEAD", expected=1,
          matches=["edit:2: home path", "edit:9: temporary path"])
    commit("edit", b"1\n" + leaks[0] + b"\n3\n4\n5\n6\n7\n8\n9\n")
    check("unchanged and removed paths", "HEAD^..HEAD")
    Path("edit").rename("saved")
    Path("edit").symlink_to(os.fsdecode(leaks[0]))
    git("add", "edit")
    git("commit", "-m", "Change the file type")
    check("changed type", "HEAD^..HEAD", expected=1, matches=["edit:1: home path"])
    git("mv", "portable", "nested/target/moved")
    git("commit", "-m", "Move into a blocked directory")
    check("moved file", "HEAD^..HEAD", expected=1, matches=["nested/target/moved:1:"])
    print("PASS all controls")


if __name__ == "__main__":
    original = Path.cwd()
    with TemporaryDirectory() as directory:
        try:
            stamp = "2026-12-25T12:00:00+00:00"
            with patch.dict(os.environ, GIT_AUTHOR_DATE=stamp, GIT_COMMITTER_DATE=stamp):
                controls(Path(directory).resolve())
        finally:
            os.chdir(original)
