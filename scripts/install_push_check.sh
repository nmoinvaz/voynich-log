#!/bin/sh
set -eu
exec python3 -B - "$(dirname "$0")/check_push.py" "$@" <<'PY'
import argparse
import os
from pathlib import Path
import shlex
import subprocess
import sys
from tempfile import TemporaryDirectory


def resolve(worktree, *option):
    raw = subprocess.check_output(
        ["git", "rev-parse", "--path-format=absolute", *option], cwd=worktree
    )
    return Path(os.fsdecode(raw.removesuffix(b"\n"))).resolve()


def single_hook(root):
    # Keep the exact T1822 format so an upgrade can recognize an unedited copy.
    prefix = f"""#!/usr/bin/env python3
import os
import sys

if os.getcwd() != {ascii(str(root))}:
    sys.exit(0)
sys.argv = [sys.argv[0], "--remote=" + sys.argv[1]]
"""
    return prefix.encode("ascii") + source


def shared_hook(common):
    # An absolute custom hooks directory can serve several repositories.
    guard = ""
    if not hook.is_relative_to(common):
        guard = f'[ "$common" -ef {shlex.quote(str(common))} ] || exit 0\n'
    return os.fsencode(f"""#!/bin/sh
set -eu
common=$(git rev-parse --path-format=absolute --git-common-dir)
{guard}exec python3 -I -B "$common/scripts/check_push.py" "--remote=$1"
""")


def shared_roots():
    config = subprocess.run(["git", "config", "--path", "--get", "core.hooksPath"],
                            cwd=root, stdout=subprocess.PIPE)
    if config.returncode not in (0, 1) or (config.returncode == 0 and
                                          not os.path.isabs(config.stdout)):
        sys.exit("Shared installation needs a common hooks directory")
    listing = subprocess.check_output(
        ["git", "worktree", "list", "--porcelain", "-z"], cwd=root
    )
    roots = [Path(os.fsdecode(field[9:])) for field in listing.split(b"\0")
             if field.startswith(b"worktree ")]
    for other in roots:
        if other != root and other.is_dir():
            if resolve(other, "--git-path", "hooks") != hook.parent:
                sys.exit("Worktrees use different hooks directories")
    return roots


def existing(path):
    if path.is_symlink() or (path.exists() and not path.is_file()):
        sys.exit(f"Refusing to replace a link or special file named {path.name}")
    return path.read_bytes() if path.exists() else None


def install(path, data, mode, previous):
    # Publish a complete file. A first install must never overwrite a new arrival.
    path.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=path.parent) as directory:
        staged = Path(directory) / path.name
        staged.write_bytes(data)
        staged.chmod(mode)
        if previous is None:
            os.link(staged, path)
        elif existing(path) == previous:
            os.replace(staged, path)
        else:
            sys.exit(f"Refusing to replace changed {path.name}")


parser = argparse.ArgumentParser(prog="install_push_check.sh", allow_abbrev=False)
parser.add_argument("--all-worktrees", action="store_true", help="guard every worktree")
parser.add_argument("worktree", type=Path)
args = parser.parse_args(sys.argv[2:])
root = resolve(args.worktree, "--show-toplevel")
hook = resolve(root, "--git-path", "hooks") / "pre-push"
source = Path(sys.argv[1]).read_bytes()
current = existing(hook)
if not args.all_worktrees:
    if current is not None:
        sys.exit("Refusing to replace an existing pre-push hook")
    install(hook, single_hook(root), 0o755, None)
else:
    common = resolve(root, "--git-common-dir")
    roots = shared_roots()
    launcher = shared_hook(common)
    if current not in (None, launcher) and all(current != single_hook(path) for path in roots):
        sys.exit("Refusing to replace a foreign pre-push hook")
    checker = common / "scripts" / "check_push.py"
    if checker.parent.is_symlink():
        sys.exit("Refusing a linked scripts directory")
    previous = existing(checker)
    if previous not in (None, source) and current != launcher:
        sys.exit("Refusing to replace a foreign checker")
    install(checker, source, 0o644, previous)
    install(hook, launcher, 0o755, current)
print("Installed pre-push check")
PY
