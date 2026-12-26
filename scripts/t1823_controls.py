"""Check branch decisions in an isolated clone with synthetic histories."""

import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from branch_report import ROOT, report


def git(root, *args, data=""):
    return subprocess.run(["git", *args], cwd=root, text=True, input=data,
                          check=True, capture_output=True).stdout.strip()


def controls(scratch):
    source = scratch / "source"
    clone = scratch / "clone"
    git(scratch, "init", "--bare", "-b", "main", str(source))
    git(source, "remote", "add", "origin", str(ROOT))
    if git(source, "config", "user.email") != git(ROOT, "config", "user.email"):
        raise RuntimeError("fixture identity differs from checkout")

    ledger = ("id,status\nT001,done\nT002,dropped\nT003,done\nT004,running\n"
              "T006,superseded\nT007,done\nT008,done\nT009,done\nT010,done\n")

    def commit(title, files, *parents):
        entries = []
        for path, content in sorted({"tasks.csv": ledger, **files}.items()):
            blob = git(source, "hash-object", "-w", "--stdin", data=content)
            entries.append(f"100644 blob {blob}\t{path}\n")
        tree = git(source, "mktree", data="".join(entries))
        links = [item for parent in parents for item in ("-p", parent)]
        return git(source, "commit-tree", tree, *links, "-m", title,
                   "-m", "Exercise a branch decision in the temporary ledger.")

    base = commit("Create fixture ledger", {})
    merged = commit("Record finished result", {"a": "one"}, base)
    edited = commit("Record original version", {"b": "old"}, base)
    missing = commit("Record unpublished result", {"c": "new"}, base)
    removed = commit("Record temporary result", {"d": "temp"}, base)
    copied = commit("Record copied result", {"e": "copy"}, base)
    first = commit("Record unpublished pair", {"f": "1", "g": "2"}, base)
    second = commit("Change unpublished result", {"f": "3", "g": "2"}, first)
    hidden = commit("Record early draft", {"e": "draft"}, base)
    final = commit("Revise draft", {"e": "copy"}, hidden)
    combined = commit("Merge results", {"a": "one", "b": "old", "d": "temp"},
                      base, merged, edited, removed)
    main = commit("Edit, remove and copy results", {"a": "one", "b": "new", "e": "copy"},
                  combined)
    git(source, "update-ref", "refs/heads/main", main)

    # Check the full decision, including evidence for keeping a branch.
    cases = [
        ("merged", "t001", merged, 1, 1, 0, 0, 1),
        ("later edit", "t002", edited, 1, 0, 0, 0, 0),
        ("unmerged file", "t003", missing, 0, 0, 0, 1, 0),
        ("running", "t004", merged, 1, 1, 0, 0, 0),
        ("unknown", "t005", merged, 1, 1, 0, 0, 0),
        ("later removal", "t006", removed, 1, 0, 1, 0, 1),
        ("copied", "t007a", copied, 1, 1, 0, 0, 1),
        ("two missing commits", "t008", second, 0, 0, 0, 2, 0),
        ("missing draft", "t009", final, 1, 1, 0, 1, 0),
        ("first-parent tip", "t010", main, 1, 1, 0, 0, 1),
        ("ambiguous", "t001-t002", merged, 1, 1, 0, 0, 0),
    ]
    for label, suffix, tip, *_ in cases:
        git(source, "update-ref", "refs/heads/runs/i1-" + suffix, tip)
    git(scratch, "clone", "--shared", str(source), str(clone))

    def state():
        return (git(source, "show-ref"), git(clone, "show-ref"),
                git(clone, "status", "--porcelain", "--untracked-files=all"))

    before = state()
    rows = list(report(clone))
    if before != state() or len(rows) != len(cases):
        raise AssertionError("changed checkout or incomplete report")
    by_name = {row["branch"]: row for row in rows}
    keys = ("all_reached_main", "all_match_now", "later_removed", "missing_commits", "deletable")
    for label, suffix, tip, *expected in cases:
        row = by_name["runs/i1-" + suffix]
        if row["tip"] != tip or [row[k] for k in keys] != expected:
            raise AssertionError(f"{label} failed: {row}")
        decision = "deletable" if row["deletable"] else "keep"
        print(f"{label}: {decision} ({row['reason']})")
    print("Refs and working files unchanged")


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        controls(Path(folder))
