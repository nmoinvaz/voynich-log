"""Compare stdout and optional files across three hash seeds."""

import argparse
from io import BytesIO
from itertools import zip_longest
import os
from pathlib import Path
import re
import subprocess
import sys

SEEDS = ("0", "1", "2")


def ignores_seed(command):
    for arg in command[1:]:
        if arg in ("-c", "-m", "--") or not arg.startswith("-"):
            break
        if re.fullmatch(r"-[bBdEhiIOPqRsSuvVx]+", arg) and ("I" in arg or "E" in arg):
            return True
    return False


def differs(label, samples):
    if samples[0] == samples[1] == samples[2]:
        print(f"{label}: byte-identical")
        return False

    rows = zip_longest(*map(BytesIO, samples))
    for number, lines in enumerate(rows, 1):
        if len(set(lines)) > 1:
            print(f"{label}: first difference at line {number}")
            for seed, line in zip(SEEDS, lines):
                value = "<EOF>" if line is None else repr(line)
                print(f"  seed {seed}: {value}")
            return True


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--out", type=Path, action="append", default=[],
                        help="file to read after each run (repeatable)")
    parser.add_argument("command", nargs=argparse.REMAINDER, help="-- COMMAND [ARG ...]")
    args = parser.parse_args()
    if len(args.command) < 2 or args.command[0] != "--":
        parser.error("expected -- COMMAND [ARG ...]")
    command = args.command[1:]
    if ignores_seed(command):
        print("warning: -I or -E ignores PYTHONHASHSEED", file=sys.stderr)

    runs = []
    for seed in SEEDS:
        try:
            result = subprocess.run(command, env={**os.environ, "PYTHONHASHSEED": seed},
                                    stdout=subprocess.PIPE, check=True)
            runs.append([result.stdout, *(path.read_bytes() for path in args.out)])
        except (OSError, subprocess.CalledProcessError) as error:
            print(f"seed {seed}: {error}", file=sys.stderr)
            return 2

    changed = False
    for label, samples in zip(["stdout", *args.out], zip(*runs)):
        changed |= differs(label, samples)
    return int(changed)


if __name__ == "__main__":
    sys.exit(main())
