"""Separate the effect of doubtful spaces on the two inputs to T409."""
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import builtins
import io
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t409_label_closers as study
import t646_score as score
from t757_edits import runner, verify

ROOT = Path(__file__).resolve().parents[1]/"results"
OUTPUT = ROOT/"t764"
ARGS = sys.argv[:]
VARIANTS = ("original", "text", "labels", "full")
GROUPS = {"text": "PRC", "labels": "L"}


def edit(line, mode):
    m = study.LOC.match(line)
    if mode == "full" or (mode in GROUPS and m and m[3] in GROUPS[mode]):
        return runner.join_line(line)
    return line


def fixture(fault):
    for kind in "PRCLX":
        example = f"<f1v.2,@{kind}0>ab,c,de<!p,q>.fg<->hi<$>\n"
        joined = example.replace("ab,c,de", "abcde")
        for mode in VARIANTS:
            result = edit(example, "full" if fault == "mask" else mode)
            active = mode == "full" or mode == "labels" and kind == "L" or mode == "text" and kind in "PRC"
            verify(result == (joined if active else example), "locus selector "+kind)
    verify(edit("<f2r> <!a,b>", "full") == "<f2r> <!a,b>", "header")


def inputs(folder, name, fault):
    src = folder/"original.txt"
    if name == "ZL":
        src.write_bytes((Path(ARGS[1])/runner.base.ZL).read_bytes())
    else:
        runner.base.gc_file(ARGS[4], src)
    lines = src.read_text().splitlines(keepends=True)
    files, pools, edits = {}, {}, {}
    for mode in VARIANTS:
        path = folder/(mode+".txt")
        if mode != "original":
            path.write_text("".join(edit(line, mode) for line in lines))
        words = study.words(path)
        pools[mode] = {group: [(pg, tag, g) for pg, tag, g in words if tag in types]
                       for group, types in GROUPS.items()}
        edits[mode] = len(src.read_bytes()) - len(path.read_bytes())
        files[mode] = path
    for mode in GROUPS:
        for group in GROUPS:
            expected = pools["full" if group == mode else "original"][group]
            verify(pools[mode][group] == (expected[1:] if fault == "pool" else expected), "word pool")
    return files, pools, edits


def job(path, folder):
    saved = builtins.open, io.open, sys.argv
    try:
        sys.argv = ARGS[:5]
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            runner.base.child("t409", "GC", path, folder)
    finally:
        builtins.open, io.open, sys.argv = saved
    return score.Run(folder)


def run(fault):
    fixture(fault)
    runner.protect([Path(ARGS[i]).resolve() for i in (1, 2, 4)])
    with TemporaryDirectory() as root:
        work = {}
        for name, full in (("ZL", "t757/full/all/t409"), ("GC", "t734/all/t409")):
            directory = Path(root)/name
            directory.mkdir()
            files, pools, edits = inputs(directory, name, fault)
            reports = {}
            for mode, reference in (("original", "t646/"+name.lower()), ("full", full)):
                output = job(files[mode], directory/mode)
                expected = (ROOT/reference/"t409.md").read_bytes()
                verify((output.d/"t409.md").read_bytes() == (expected[1:] if fault == "archive" else expected),
                       f"{name} {mode} T409 reproduction")
                reports[mode] = output
            work[name] = directory, files, pools, edits, reports
        print("# Row 10c by group of joined spaces\n")
        print("Both original and both full T409 reports match the archived files byte for byte.\n")
        print("| Reading | Join | Cuts | Labels | Closed | Share | Text words | Closed | Matched share | 99% interval | T409 | 10c |")
        print("|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|")
        conclusions = []
        for name, (directory, files, pools, edits, reports) in work.items():
            for mode in GROUPS:
                reports[mode] = job(files[mode], directory/mode)
            calls = {}
            for mode in VARIANTS:
                result = reports[mode]
                cells = result.table("t409.md", ["ZL"])
                calls[mode] = score.call(score.r10c(result))
                counts = {k: (len(p), sum(g[-1] in study.CLOSE for _, _, g in p))
                          for k, p in pools[mode].items()}
                n, c = counts["labels"]
                verify(cells[1:3] == [str(n), f"{c/n:.3f}"], "label inventory")
                row = [name, mode, edits[mode], n, c, cells[2], *counts["text"], *cells[3:], calls[mode]]
                print("| "+" | ".join(map(str, row))+" |")
                (OUTPUT/f"{name}-{mode}.md").write_bytes((result.d/"t409.md").read_bytes())
            verify(calls["original"] == "replicates" and calls["full"] == "contradicts", "archived calls")
            turns = [key for key in GROUPS if calls[key] == "contradicts"]
            decision = {("text",): "running-text driven", ("labels",): "label driven"}.get(tuple(turns), "mixed")
            conclusions.append(f"**{name}** is {decision}.")
        print("\n"+" ".join(conclusions))


if __name__ == "__main__":
    run(next((v.split("=")[1] for v in ARGS[5:] if v.startswith("--mutate=")), ""))
