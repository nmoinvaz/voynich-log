"""Report origin run branches without changing refs, files or the index."""

import argparse
import csv
import io
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from prune_worktrees import CheckError, FINISHED, TASK, git


ROOT = Path(__file__).resolve().parents[1]
RUN_TASK = re.compile(r"(?<![a-z0-9])(t[0-9]+)", re.I | re.ASCII)
FIELDS = ("branch", "tip", "last_commit_utc", "task", "status", "scope", "base",
          "ancestor", "changed_files", "all_reached_main", "all_match_now",
          "later_removed", "missing_commits", "deletable", "reason")


def read_refs(root, snapshot):
    listing = (snapshot.read_text(encoding="utf-8") if snapshot else
               git(root, "ls-remote", "--heads", "origin", "main", "runs/*"))
    refs = {}
    for line in listing.splitlines():
        oid, name = line.split("\t")
        if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", oid):
            raise CheckError("invalid object ID")
        if not re.fullmatch(r"refs/heads/(main|runs/.+)", name) or name in refs:
            raise CheckError("invalid or duplicate branch")
        refs[name] = oid
    if "refs/heads/main" not in refs:
        raise CheckError("missing main")
    main = refs.pop("refs/heads/main")
    return main, {name.removeprefix("refs/heads/"): oid for name, oid in refs.items()}


def read_tasks(root, main):
    data = git(root, "show", main + ":tasks.csv")
    rows = csv.DictReader(io.StringIO(data.lstrip("\ufeff"), newline=""), strict=True)
    if not {"id", "status"}.issubset(rows.fieldnames or []):
        raise CheckError("missing task columns")
    tasks = {}
    for row in rows:
        task = row["id"]
        if (not TASK.fullmatch(task or "") or task in tasks or not row["status"]
                or None in row or None in row.values()):
            raise CheckError(f"invalid task record at line {rows.line_num}")
        tasks[task] = row["status"]
    return tasks


def graph(root, tips):
    if git(root, "rev-parse", "--is-shallow-repository").strip() != "false":
        raise CheckError("shallow history")
    data = "".join(tip + "\n" for tip in sorted(tips)).encode("ascii")
    parents, dates = {}, {}
    for line in git(root, "rev-list", "--timestamp", "--parents", "--stdin",
                    data=data, scan=True).splitlines():
        stamp, oid, *links = line.split()
        parents[oid] = links
        dates[oid] = datetime.fromtimestamp(int(stamp), timezone.utc).date().isoformat()
    return parents, dates


def ancestors(parents, tip, stop):
    pending = [tip]
    seen = set()
    while pending:
        oid = pending.pop()
        if oid not in seen:
            seen.add(oid)
            if oid not in stop:
                pending.extend(parents[oid])
    return seen


def changes(root, pairs):
    # Give each commit one comparison parent, including merge commits.
    data = "".join(" ".join([oid] + ([base] if base else [])) + "\n"
                   for oid, base in pairs.items()).encode("ascii")
    raw = git(root, "diff-tree", "--stdin", "--root", "--raw", "-r", "-z",
              "--no-renames", "--no-abbrev", "--ignore-submodules=none", data=data, scan=True)
    result = {oid: {} for oid in pairs}
    if raw and not raw.endswith("\0"):
        raise CheckError("incomplete tree comparison")
    fields = iter(raw.split("\0")[:-1])
    delta = None
    for item in fields:
        if not item.startswith(":"):
            delta = result[item]
            continue
        _, mode, _, blob, _ = item.split()
        path = next(fields, None)
        if not path or delta is None:
            raise CheckError("invalid tree comparison")
        delta[path] = None if mode == "000000" else (mode, blob)
    return result


def report(root, snapshot=None):
    main, refs = read_refs(root, snapshot)
    tasks = read_tasks(root, main)
    parents, dates = graph(root, {main, *refs.values()})
    merged = ancestors(parents, main, set())
    line = [main]
    while parents[line[-1]]:
        line.append(parents[line[-1]][0])
    line.reverse()
    index = {oid: i for i, oid in enumerate(line)}
    bases = {}
    for tip in set(refs.values()):
        if tip in index:
            bases[tip] = parents[tip][0] if parents[tip] else None
        else:
            common = ancestors(parents, tip, index).intersection(index)
            if common:
                bases[tip] = max(common, key=index.get)

    # Batch tree comparisons so no file contents need to be read.
    deltas = changes(root, {oid: p[0] if p else None for oid, p in parents.items()})
    net = changes(root, bases) if bases else {}
    current = {}
    last = {}
    for i, oid in enumerate(line):
        for path, version in deltas[oid].items():
            # The outgoing version was still present one commit earlier.
            last[path, current.get(path)] = i - 1
            current[path] = version

    for name, tip in sorted(refs.items()):
        ids = {match.upper() for match in RUN_TASK.findall(name)}
        task = next(iter(ids)) if len(ids) == 1 else ""
        status = tasks.get(task, "unknown")
        row = dict(branch=name, tip=tip, last_commit_utc=dates[tip], task=task,
                   status=status, ancestor=int(tip in merged), deletable=0)
        if tip not in bases:
            yield dict(row, scope="unrelated", reason="no common history")
            continue
        base = bases[tip]
        start = index[base] if base else -1

        def reached(path, version):
            return current.get(path) == version or last.get((path, version), -2) >= start

        outside = ancestors(parents, tip, merged) - merged
        missing = sum(any(not reached(path, version) for path, version in deltas[oid].items())
                      for oid in outside)
        files = net[tip]
        different = {p: v for p, v in files.items() if current.get(p) != v}
        absent = sum(not reached(p, v) for p, v in different.items())
        removed = sum(current.get(p) is None and reached(p, v) for p, v in different.items())
        reasons = []
        if status not in FINISHED:
            reasons.append("unknown task" if task not in tasks else "unfinished task")
        if absent:
            reasons.append("version missing")
        if len(different) > absent + removed:
            reasons.append("later edit")
        if missing:
            reasons.append("missing commits")
        yield dict(row, scope="tip" if tip in index else "fork", base=base or "",
                   changed_files=len(files), all_reached_main=int(not absent),
                   all_match_now=int(not different), later_removed=removed,
                   missing_commits=missing, deletable=int(not reasons),
                   reason=", ".join(reasons) or "covered")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refs", type=Path, help="saved main and runs/ remote listing")
    args = parser.parse_args()
    try:
        rows = list(report(ROOT, args.refs))
    except (CheckError, OSError, ValueError, KeyError, csv.Error) as error:
        print(f"Cannot report branches: {error}", file=sys.stderr)
        return 2
    writer = csv.DictWriter(sys.stdout, fieldnames=FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    counts = Counter(row["deletable"] for row in rows)
    print(f"{len(rows)} branches, {counts[1]} deletable, {counts[0]} keep", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
