#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
exec python3 -B - "$@" <<'PY'
"""Summarize the ledger checks and return the highest exit code."""

import argparse
from contextlib import redirect_stdout
from io import StringIO
import os
import re
import runpy
import subprocess
import sys


def run(name, *args):
    # Run the same entry points as the individual commands, one at a time.
    script = f"scripts/{name}.py"
    sys.argv = [script, *args]
    output = StringIO()
    try:
        with redirect_stdout(output):
            runpy.run_path(script, run_name="__main__")
        code = 0
    except SystemExit as error:
        code = error.code or 0
    except Exception as error:
        # A broken check must not suppress the remaining summaries.
        print(f"{name} failed: {error}", file=sys.stderr)
        code = 2

    last = output.getvalue().rstrip().rpartition("\n")[2]
    match = re.search(r"(?:^|, )(\d+) (?:hits|findings)$", last)
    if not match and code < 2:
        print(f"{name} did not report a count", file=sys.stderr)
        code = 2
    hits = match[1] if match else "?"
    print(f"{name} hits={hits} exit={code}", flush=True)
    return code


parser = argparse.ArgumentParser(prog="ledger_checks.sh", description=__doc__, allow_abbrev=False)
parser.add_argument("--offline", action="store_true", help="skip the live issue check")
options = parser.parse_args()
if options.offline:
    # Partial clones can otherwise fetch missing objects during a history read.
    os.environ["GIT_NO_LAZY_FETCH"] = "1"
sys.path.insert(0, "scripts")
codes = [run("check_ledger"), run("check_structure")]
if options.offline:
    print("check_issues hits=- exit=- skipped (offline)", flush=True)
else:
    codes.append(run("check_issues"))

# Use the entire available history for a short branch.
base = "origin/main~50"
exists = subprocess.run(["git", "rev-parse", "--verify", "--quiet", base],
                        stdout=subprocess.DEVNULL)
revision = f"{base}..origin/main" if exists.returncode == 0 else "origin/main"
codes.append(run("check_push", "--report", revision))
sys.exit(max(codes))
PY
