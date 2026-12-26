"""Check each commit in a revision range or read pre-push updates from stdin."""

import argparse
import os
import re
import subprocess
import sys


LIMIT = 50_000_000
LOG = ("log", "--no-walk=unsorted", "--root", "--no-renames", "--no-notes",
       "--diff-merges=first-parent", "--ignore-submodules=none")
HOME = re.compile(rb"/(?:Users|home)/[^/\r\n]+/|(?i:C:\\+Users\\+[^\\\r\n]+\\+)")
TEMP = (b"/private/" + b"tmp/", b"/var/" + b"folders/", b"/" + b"tmp/clau" b"de")
BLOCKED = (b"target", b"__pycache__", b"dl")
OID = re.compile(rb"(?:[0-9a-f]{40}|[0-9a-f]{64})")
HUNK = re.compile(rb"@@ -[0-9,]+ \+([0-9]+)")


def git(*args, data=b""):
    result = subprocess.run(["git", "--no-replace-objects", *args],
                            input=data, capture_output=True)
    if result.returncode:
        raise ValueError(f"cannot read {args[0]} data")
    return result.stdout


def outgoing(updates, remote):
    commits = set()
    for update in updates:
        fields = update.split()
        if len(fields) != 4 or not all(OID.fullmatch(oid) for oid in fields[1::2]):
            raise ValueError("invalid pre-push input")
        new, old = fields[1::2]
        if not new.strip(b"0"):
            continue
        if old.strip(b"0"):
            revisions = [old + b".." + new]
        else:
            # A new branch has no old tip. Exclude only this destination's history.
            revisions = [new, "--not", f"--remotes={remote}"]
        commits.update(git("rev-list", *revisions, "--").splitlines())
    return sorted(commits)


def changes(commits):
    if not commits:
        return
    raw = git(*LOG, "--stdin", "--format=%H", "--raw", "-z", "--no-abbrev",
              "--diff-filter=AMT", data=b"\n".join(commits) + b"\n")
    records = iter(raw.rstrip(b"\0").split(b"\0"))
    commit = None
    for record in records:
        if OID.fullmatch(record):
            commit = record[:12].decode()
        elif record:
            if not commit or not record.lstrip().startswith(b":"):
                raise ValueError("invalid change record")
            _, mode, _, new, status = record.split()
            name = next(records, None)
            if not name:
                raise ValueError("missing path")
            yield commit, name, status, mode, new


def sizes(objects):
    if not objects:
        return {}
    raw = git("cat-file", "--batch-check=%(objectname) %(objectsize)",
              data=b"\n".join(sorted(objects)) + b"\n")
    return {oid: int(size) for oid, size in (line.split() for line in raw.splitlines())}


def line_findings(location, number, line):
    if HOME.search(line):
        yield f"{location}:{number}: home path"
    if any(prefix in line for prefix in TEMP):
        yield f"{location}:{number}: temporary path"


def scan_patches(commits, files):
    # The raw listing gives unquoted file names in patch order.
    expected = iter(files)
    commit = current = None
    number = None
    for start in range(0, len(commits), 128):
        command = ["git", "--no-replace-objects", "-c", f"core.bigFileThreshold={LIMIT}",
                   *LOG, "--format=%H", "--diff-filter=AM", "--no-ext-diff",
                   "--no-textconv", "--no-color", "--submodule=short", "-U0",
                   "--output-indicator-new=+", "--output-indicator-old=-",
                   *commits[start:start + 128], "--"]
        with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as proc:
            for line in proc.stdout:
                if line.startswith(b"diff --git "):
                    current = next(expected, None)
                    if current is None or current[0] != commit:
                        raise ValueError("patch order mismatch")
                    number = None
                elif line.startswith(b"@@ "):
                    match = HUNK.match(line)
                    if not match or current is None:
                        raise ValueError("invalid patch hunk")
                    number = int(match[1])
                elif number is not None and line.startswith(b"+"):
                    yield from line_findings(current[1], number, line)
                    number += 1
                elif number is not None and line.startswith(b" "):
                    number += 1
                elif OID.fullmatch(line.rstrip(b"\n")):
                    commit = line[:12].decode()
                    current = number = None
            if proc.wait():
                raise ValueError("cannot read patches")
    if next(expected, None) is not None:
        raise ValueError("incomplete patch list")


def findings(commits):
    files = list(changes(commits))
    lengths = sizes({new for _, _, _, mode, new in files if mode != b"160000"})
    patches = []
    for commit, path, status, mode, new in files:
        name = os.fsdecode(path)
        if not name.isprintable():
            name = ascii(name)
        location = f"{commit} {name}"
        if status == b"A":
            folders = path.split(b"/")[:-1]
            for folder in BLOCKED:
                if folder in folders:
                    yield f"{location}:1: blocked directory {folder.decode()}/"
        if status != b"T":
            patches.append((commit, location))
        if mode == b"160000":
            continue
        if lengths[new] > LIMIT:
            yield f"{location}:1: file exceeds {LIMIT} bytes"
        elif status == b"T":
            # A change of file type produces separate deletion and addition patches.
            content = git("cat-file", "blob", new)
            if b"\0" not in content[:8000]:
                for number, line in enumerate(content.split(b"\n"), 1):
                    yield from line_findings(location, number, line)
    yield from scan_patches(commits, patches)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("revision", nargs="?", help="revision range instead of hook input")
    parser.add_argument("--remote", default="origin", help="destination for new branches")
    parser.add_argument("--report", action="store_true", help="report violations and exit 0")
    args = parser.parse_args()
    try:
        if args.revision:
            commits = git("rev-list", "--end-of-options", args.revision, "--").splitlines()
        else:
            commits = outgoing(sys.stdin.buffer, args.remote)
        count = 0
        for message in findings(commits):
            print(message)
            count += 1
        print(f"Checked {len(commits)} commits, {count} findings")
        return int(count > 0 and not args.report)
    except (OSError, ValueError, KeyError) as error:
        reason = str(error) if isinstance(error, ValueError) else "incomplete inspection"
        print(f"Push check stopped. {reason}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
