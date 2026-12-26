#!/bin/sh
set -eu
if [ "$#" -ne 1 ]; then
    echo "Usage: $0 WORKTREE" >&2
    exit 2
fi

exec python3 -B - "$1" "$(dirname "$0")/check_push.py" <<'PY'
import os
from pathlib import Path
import subprocess
import sys


def resolve(option):
    raw = subprocess.check_output(
        ["git", "rev-parse", "--path-format=absolute", *option], cwd=sys.argv[1]
    )
    return Path(os.fsdecode(raw.removesuffix(b"\n"))).resolve()


root = resolve(["--show-toplevel"])
hook = resolve(["--git-path", "hooks"]) / "pre-push"
# Hooks can be shared. Restrict this copy to the requested worktree.
prefix = f"""#!/usr/bin/env python3
import os
import sys

if os.getcwd() != {ascii(str(root))}:
    sys.exit(0)
sys.argv = [sys.argv[0], "--remote=" + sys.argv[1]]
"""
source = Path(sys.argv[2]).read_bytes()
hook.parent.mkdir(parents=True, exist_ok=True)
try:
    with hook.open("xb") as stream:
        stream.write(prefix.encode("ascii"))
        stream.write(source)
        stream.flush()
        os.fchmod(stream.fileno(), 0o755)
except FileExistsError:
    sys.exit("Refusing to replace an existing pre-push hook")
print("Installed pre-push check")
PY
