"""Exercise the shared hook with three checkouts and a local push destination."""

from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


SCRIPTS = Path(__file__).resolve().parent
INSTALL = SCRIPTS / "install_push_check.sh"


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def run(root, *args, expected=0):
    result = subprocess.run(args, cwd=root, capture_output=True)
    require(result.returncode == expected, f"{args[0]} {args[1]} exit {result.returncode}")
    return result.stdout + result.stderr


def git(root, *args, expected=0):
    return run(root, "git", *args, expected=expected)


def commit(root, filename, data):
    path = root / filename
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    git(root, "add", "--", filename)
    git(root, "commit", "-m", "Exercise the shared push check")
    return git(root, "rev-parse", "HEAD").strip()


def check_push(root, remote, name):
    ref = "refs/heads/" + name
    clean = commit(root, "clean", name.encode() + b"\n")
    output = git(root, "push", "origin", "HEAD:" + ref)
    require(b"Checked " in output and b"0 findings" in output, "clean push skipped check")
    bad = commit(root, "notes", b"ok\n/" + b"Users/" + b"example/PRIVATE\n")
    output = git(root, "push", "origin", "HEAD:" + ref, expected=1)
    require(bad[:12] + b" notes:2: home path" in output, "wrong finding")
    require(b"PRIVATE" not in output, "leaked matching text")
    require(git(remote, "rev-parse", ref).strip() == clean, "destination changed")
    print(name, "clean exit 0, home path at notes line 2 exit 1, destination unchanged")


def controls(scratch):
    main = scratch / "main tree"
    missing = scratch / "missing"
    older = scratch / "older"
    remote = scratch / "upstream"
    git(scratch, "init", "--bare", remote)
    git(scratch, "init", "-b", "main", main)
    git(main, "remote", "add", "origin", str(remote))
    common = main / ".git"
    hooks = common / "hooks"
    hooks.mkdir(exist_ok=True)
    hook = hooks / "pre-push"
    adjacent = hooks / "pre-commit"
    adjacent.write_bytes(b"#!/bin/sh\nexit 0\n")
    adjacent.chmod(0o755)
    commit(main, "seed", b"clean\n")
    git(main, "worktree", "add", "-b", "missing", missing)
    git(main, "worktree", "add", "-b", "older", older)
    checker = "scripts/check_push.py"
    source = (SCRIPTS / "check_push.py").read_bytes()
    commit(main, checker, source)
    commit(older, checker, b"raise SystemExit(0)\n")
    require(not (missing / checker).exists(), "missing fixture has a checker")

    # Use the original installer to exercise an upgrade from an existing checkout.
    legacy = scratch / "legacy"
    legacy.mkdir()
    for name in ("install_push_check.sh", "check_push.py"):
        data = git(SCRIPTS, "show", "429a4c39:scripts/" + name)
        (legacy / name).write_bytes(data)
    run(main, "sh", legacy / INSTALL.name, ".")
    previous = hook.read_bytes()
    run(main, INSTALL, ".", expected=1)
    require(hook.read_bytes() == previous, "default install changed the existing hook")
    output = git(missing, "push", "origin", "HEAD:refs/heads/seed")
    require(b"Checked " not in output, "single install guarded a sibling")

    run(missing, INSTALL, "--all-worktrees", ".")
    require((common / checker).read_bytes() == source, "wrong common checker")
    check_push(main, remote, "main")
    print("PASS positive control", flush=True)
    print("legacy install 0, default repeat 1, sibling skipped, shared upgrade 0")
    check_push(missing, remote, "missing")
    run(older, INSTALL, "--all-worktrees", ".")
    check_push(older, remote, "older")
    print("shared reinstall exit 0")

    installed = hook.read_bytes()
    run(main, INSTALL, ".", expected=1)
    require(hook.read_bytes() == installed, "default replaced shared hook")
    hook.rename(scratch / "saved-hook")
    (common / checker).rename(scratch / "saved-checker")
    run(main, INSTALL, "--all-worktrees", ".")
    require(hook.read_bytes() == installed, "fresh install differs")
    require((common / checker).read_bytes() == source, "fresh checker differs")
    print("default over shared exit 1, fresh shared install exit 0")

    for kind, data in (("foreign", b"#!/bin/sh\nexit 0\n"),
                       ("edited", installed + b"# local change\n")):
        hook.write_bytes(data)
        run(main, INSTALL, "--all-worktrees", ".", expected=1)
        require(hook.read_bytes() == data, "changed " + kind + " hook")
        require((common / checker).read_bytes() == source, "changed checker on refusal")
        print(kind, "hook exit 1, unchanged")
    hook.rename(scratch / "edited-hook")
    hook.symlink_to(adjacent)
    run(main, INSTALL, "--all-worktrees", ".", expected=1)
    require(hook.is_symlink() and adjacent.read_bytes() == b"#!/bin/sh\nexit 0\n",
            "changed adjacent hook")
    print("symlink exit 1, adjacent hook unchanged")
    # A checkout can override the repository's hook directory.
    hook.rename(scratch / "saved-link")
    git(main, "config", "extensions.worktreeConfig", "true")
    git(missing, "config", "--worktree", "core.hooksPath", str(scratch / "other hooks"))
    run(main, INSTALL, "--all-worktrees", ".", expected=1)
    require(not hook.exists(), "partial coverage reported as shared")
    print("split hook directories exit 1")
    git(missing, "config", "--worktree", "--unset", "core.hooksPath")
    git(main, "config", "core.hooksPath", str(scratch / "shared hooks"))
    run(main, INSTALL, "--all-worktrees", ".")
    blocked = git(older, "push", "origin", "HEAD:refs/heads/older", expected=1)
    require(b"notes:2: home path" in blocked, "custom hooks directory skipped check")
    print("custom shared directory install exit 0, older branch refused exit 1")
    print("PASS all controls")


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        controls(Path(directory).resolve())
