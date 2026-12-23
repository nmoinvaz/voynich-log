#!/usr/bin/env python3
"""T1451: run or transcribe each IVTFF reader, classify the four marks and count token changes.

Usage, from the worktree root: python3.14 -I -B scripts/t1451_census.py
"""
import ast
import csv
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/t1451"
SNAP, LATER = "27b5db70", "0c2b0cd8"
MARKS = ["<->", "<~>", ",", "<$>"]
NAMES = ["<->", "<~>", "comma", "<$>"]
CELLS = [(n, L) for n in ("ZL3b", "IT2a") for L in "AB"]


def load_specs():
    ns = {"__name__": "specs"}
    path = ROOT / "scripts/t1451_specs.py"
    exec(compile(path.read_text(), str(path), "exec"), ns)
    return ns


class Stub(types.ModuleType):
    """stands in for packages outside the standard library"""
    def __getattr__(self, name):
        if name.startswith("__"):
            raise AttributeError(name)
        return Stub(name)

    def __call__(self, *a, **k):
        return Stub("call")


class Finder:
    """load snapshot modules by running their definitions only"""
    def __init__(self, scripts):
        self.scripts = scripts

    def find_spec(self, name, path=None, target=None):
        if name.split(".")[0] in ("numpy", "scipy", "PIL", "matplotlib", "pycparser"):
            return importlib.util.spec_from_loader(name, self, is_package=True)
        if (self.scripts / f"{name}.py").exists():
            return importlib.util.spec_from_loader(name, self, origin=str(self.scripts / f"{name}.py"))
        return None

    def create_module(self, spec):
        return Stub(spec.name) if spec.origin is None else None

    def exec_module(self, module):
        if isinstance(module, Stub):
            return
        path = self.scripts / f"{module.__name__}.py"
        module.__file__ = str(path)
        tree = ast.parse(path.read_text())
        keep = (ast.Import, ast.ImportFrom, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef,
                ast.Assign, ast.AnnAssign)
        short, long = [str(path)], [str(path)] + ["/nonexistent"] * 5
        for node in tree.body:
            if not isinstance(node, keep):
                continue
            code = compile(ast.Module([node], []), str(path), "exec")
            for argv in (short, long):
                sys.argv = argv
                try:
                    exec(code, module.__dict__)
                    break
                except IndexError:
                    continue
                except Exception:
                    break


class Case:
    def __init__(self, base, name, lines):
        self.name, self.lines = name, lines
        self.repo, self.dl = base / "repo", base / "dl"
        self.text = "\n".join(lines) + "\n"
        for folder in (self.repo / "voynich_20261028/data", self.dl / "ivtff"):
            folder.mkdir(parents=True, exist_ok=True)
            for n in ("ZL3b", "IT2a"):
                (folder / f"{n}-n.txt").write_text(self.text)
        self.path = self.dl / "ivtff" / f"{name}-n.txt"


def fixture(frame, mark):
    kind = {"P": "P0", "all": "P0", "L": "L0", "Lz": "Lz"}[frame]
    seg = f"qo.ol.daiin{mark}chol.ar.dy"
    lines = ["<f1r> <! $Q=A $P=A $F=a $B=1 $I=H $L=A $H=1 >"]
    for i in range(1, 15):
        sign = "@" if i == 1 else "&" if frame[0] == "L" else "+"
        body = ".".join([seg] * 4)
        lines.append(f"<f1r.{i},{sign}{kind}> {'<%>' if i == 1 else ''}{body}{'<$>' if i == 14 else ''}")
    return lines


def committed(frame, mark, put):
    """the committed fixture with one mark under test and the other three as dots"""
    text = (ROOT / "results/t1017/fixture.txt").read_text().splitlines()
    head, test, control = [s for s in text if not s.startswith("#")]
    label, body = test.split("> ", 1)
    start = body.startswith("<%>")
    body = body[3 * start:]
    for other in MARKS:
        body = body.replace(other, put if other == mark else ".")
    out = [head, f"{label}> {'<%>' if start else ''}{body}", control]
    if frame[0] == "L":
        out[1:] = [s.replace("@P0", "@" + ("Lz" if frame == "Lz" else "L0")).replace("+P0", "&" + ("Lz" if frame == "Lz" else "L0"))
                   for s in out[1:]]
    return out


def classify(got, dot, abut):
    if dot == abut:
        return "unseen"
    return "space" if got == dot else "join" if got == abut else "drop"


def split_body(body, joined):
    for mark in joined:
        parts = re.split(r"(<[^>]*>)", body)
        if mark == ",":
            parts[::2] = [p.replace(",", ".") for p in parts[::2]]
            body = "".join(parts)
        else:
            body = re.sub(r"<\$>(?=\s*\S)", ".<$>", body) if mark == "<$>" else body.replace(mark, ".")
    return body


def cell_lines(name, lang, joined):
    out, keep = [], False
    for s in (ROOT / f"dl/ivtff/{name}-n.txt").read_text(encoding="latin-1").split("\n"):
        h = re.match(r"<(f\w+)>\s", s)
        if h:
            keep = f"$L={lang} " in s or f"$L={lang}>" in s
        if not keep or s.startswith("#"):
            continue
        m = re.match(r"(<f\w+\.[^>]*>)(\s*)(.*)", s)
        out.append(m[1] + m[2] + split_body(m[3], joined) if m else s)
    return out


def child(name, scripts, work):
    sys.meta_path.insert(0, Finder(Path(scripts)))
    spec = load_specs()["R"][name]
    try:
        module = __import__(name.split("#")[0])
    except ModuleNotFoundError:
        module = None
    result = {}
    for label, count in spec["configs"].items():
        def run(case_name, lines):
            base = Path(tempfile.mkdtemp(dir=work))
            try:
                return count(module, Case(base, case_name, lines))
            finally:
                shutil.rmtree(base)
        classes, detail = {}, {}
        if count.__code__.co_code and name not in MANUAL:
            dot = run("ZL3b", fixture(spec["frame"], "."))
            abut = run("ZL3b", fixture(spec["frame"], ""))
            for mark, short in zip(MARKS, NAMES):
                got = run("ZL3b", fixture(spec["frame"], mark))
                detail[short] = [got, dot, abut]
                classes[short] = classify(got, dot, abut)
            if (name, label) in KEPT:
                classes["comma"] = "join"
            joined = [m for m, s in zip(MARKS, NAMES) if classes[s] == "join"]
            cells = {}
            for n, lang in CELLS:
                a = run(n, cell_lines(n, lang, []))
                b = run(n, cell_lines(n, lang, joined)) if joined else a
                cells[f"{n}_{lang}"] = [a, b]
        else:
            classes, cells = dict(MANUAL[name]), {f"{n}_{lang}": [None, None] for n, lang in CELLS}
        toy = {}
        if name not in MANUAL:
            for mark, short in zip(MARKS, NAMES):
                try:
                    toy[short] = classify(*[run("ZL3b", committed(spec["frame"], mark, x)) for x in (mark, ".", "")])
                except Exception as error:
                    toy[short] = type(error).__name__
        marks = {}
        for mark, short in zip(MARKS, NAMES):
            if classes[short] == "join" and name not in MANUAL:
                for n, lang in CELLS:
                    marks[f"{short}|{n}_{lang}"] = run(n, cell_lines(n, lang, [mark])) - cells[f"{n}_{lang}"][0]
        result[label] = dict(classes=classes, cells=cells, detail=detail, marks=marks, toy=toy)
    print(json.dumps(result))


# the comma stays in the field, which a later a-z test then rejects: fused, so a join
KEPT = {("t855_recount", "option comma_keep"), ("t924_recount", "option V3 comma")}
# classes read from the source where no token count can show them
MANUAL = {
    # first word only; t726_labels.py:37-42
    "t726_labels": {"<->": "space", "<~>": "join", "comma": "space", "<$>": "join"},
    # one glyph class of the first word; t914_recount.py:34,39,44
    "t914_recount": {"<->": "space", "<~>": "space", "comma": "space", "<$>": "join"},
    # first word only; t760_heads.py:33-35
    "t760_heads": {"<->": "space", "<~>": "join", "comma": "space", "<$>": "join"},
}


def git_scripts(commit, dest):
    dest.mkdir(parents=True)
    tar = subprocess.run(["git", "-C", str(ROOT), "archive", commit, ":(glob)scripts/**/*.py"], check=True, capture_output=True).stdout
    subprocess.run(["tar", "-x", "-C", str(dest)], input=tar, check=True)
    return dest / "scripts"


def write(path, header, rows):
    with path.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def main():
    specs = load_specs()["R"]
    OUT.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="scratch_t1451_", dir=ROOT))
    trees = {False: git_scripts(SNAP, work / "snap"), True: git_scripts(LATER, work / "later")}
    rows, cellrows, errors, post, markrows, toyrows = [], [], [], [], [], []
    for name, spec in sorted(specs.items(), key=lambda x: (x[1]["shared"], x[1]["later"], x[0])):
        r = subprocess.run([sys.executable, "-I", "-B", __file__, "--child", name, str(trees[spec["later"]]), str(work)],
                           capture_output=True, text=True, timeout=600)
        if r.returncode:
            errors.append((name, r.stderr.strip().split("\n")[-1].replace(str(work), "<scratch>").replace(str(ROOT), ".")))
            continue
        res = json.loads(r.stdout.strip().split("\n")[-1])
        for config, v in res.items():
            diff = [k for k, (a, b) in v["cells"].items() if a != b]
            (post if spec["post"] else rows).append([name, spec["cite"], "later" if spec["later"] else "snapshot",
                         "shared" if spec["shared"] else "range", spec["frame"],
                         "read" if name in MANUAL else spec["method"], config,
                         *[v["classes"][s] for s in NAMES], int(bool(diff)), " ".join(diff)])
            for short, got in v["toy"].items():
                toyrows.append([name, config, short, got, v["classes"][short], int(got == v["classes"][short])])
            for key, net in v["marks"].items():
                short, cell = key.split("|")
                markrows.append([name, config, short, cell, net])
            for cell, (a, b) in v["cells"].items():
                if a is not None and not spec["post"]:
                    cellrows.append([name, config, cell, a, b, b - a])
        print(name, flush=True)
    header = "script cite snapshot origin frame method config arrow tilde comma para_end nonzero nonzero_cells".split()
    write(OUT / "census.csv", header, rows)
    write(OUT / "census_post.csv", header, post)
    write(OUT / "cells.csv", "script config cell tokens tokens_split net".split(), cellrows)
    write(OUT / "cells_marks.csv", "script config mark cell net".split(), markrows)
    write(OUT / "fixture.csv", "script config mark committed_fixture census agree".split(), toyrows)
    summary(rows)
    for e in errors:
        print("ERROR", *e)
    shutil.move(str(work), str(Path.home() / ".Trash" / work.name))
    return bool(errors)


def summary(rows):
    def counts(chosen, defaults=False):
        by = {}
        for r in rows:
            if chosen(r) and (not defaults or r[6] == "default"):
                by.setdefault(r[0], []).append(r)

        def any_of(index):
            return sum(any(r[i] == "join" for r in v for i in index) for v in by.values())
        return [len(by), any_of((7, 8, 9, 10)), any_of((7, 8, 9)), any_of((7, 8)), any_of((9,)),
                sum(any(r[11] for r in v) for v in by.values())]
    snap = lambda r: r[2] == "snapshot"
    table = [["snapshot", *counts(snap)], ["later", *counts(lambda r: r[2] == "later")],
             ["full", *counts(lambda r: True)], ["full options set aside", *counts(lambda r: True, True)],
             ["range scripts only", *counts(lambda r: r[3] == "range")],
             ["snapshot range only", *counts(lambda r: r[3] == "range" and snap(r))],
             ["snapshot shared only", *counts(lambda r: r[3] == "shared")]]
    write(OUT / "summary.csv", "row readers any_join drawing_or_comma drawing comma nonzero".split(), table)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--child"]:
        child(*sys.argv[2:5])
    else:
        sys.exit(main())
