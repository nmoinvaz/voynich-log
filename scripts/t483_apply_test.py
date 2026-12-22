"""T483: test t483_apply.py on copies of the ledger in a temporary folder.
Usage: t483_apply_test.py CORRECTIONS.csv LEDGER_DIR   (the ledger is only read)"""
import csv, shutil, subprocess, sys, tempfile
from pathlib import Path

APPLY = Path(__file__).resolve().parent / "t483_apply.py"; FIX, SRC = Path(sys.argv[1]).resolve(), Path(sys.argv[2]); NAMES = ("tasks.csv", "findings.csv")
fixes = list(csv.DictReader(open(FIX, newline="", encoding="utf-8"))); before = {n: (SRC / n).read_bytes() for n in NAMES}
rows = lambda d, n: list(csv.DictReader(open(d / n, newline="", encoding="utf-8")))


def run(name, ok, edit_fix=None, edit_ledger=None, write=True):
    """ok: 'applied', or 'untouched' with a failing exit code, or 'dry' with a clean one."""
    with tempfile.TemporaryDirectory() as t:
        d = Path(t); [shutil.copy(SRC / n, d / n) for n in NAMES]
        if edit_ledger: edit_ledger(d)
        fx = [dict(f) for f in fixes]
        if edit_fix: fx = edit_fix(fx) or fx
        with open(d / "fix.csv", "w", newline="", encoding="utf-8") as f: w = csv.DictWriter(f, fixes[0].keys()); w.writeheader(); w.writerows(fx)
        start = {n: (d / n).read_bytes() for n in NAMES}; old = {n: rows(d, n) for n in NAMES}
        r = subprocess.run([sys.executable, "-I", "-B", str(APPLY), str(d / "fix.csv"), str(d)] + (["--write"] if write else []), capture_output=True, text=True)
        same = all((d / n).read_bytes() == start[n] for n in NAMES)
        if ok == "applied":
            want = {(f["file"], f["id"], f["column"]): f["new"] for f in fx}; got = {}
            for n in NAMES:
                new = rows(d, n); assert len(new) == len(old[n])
                for a, b in zip(old[n], new): got.update({(n, a["id"], k): b[k] for k in a if a[k] != b[k]}); assert list(a) == list(b)
            good = r.returncode == 0 and got == want
            again = subprocess.run([sys.executable, "-I", "-B", str(APPLY), str(d / "fix.csv"), str(d), "--write"], capture_output=True, text=True)
            good &= again.returncode != 0 and "already corrected" in again.stderr
        else: good = same and (r.returncode == 0) == (ok == "dry")
        print(f"| {name} | {ok} | {'pass' if good else 'FAIL'} |"); return good


def swap(i, k, v):
    def go(fx): fx[i][k] = v
    return go


def spoil(d):
    p = d / "findings.csv"; p.write_bytes(p.read_bytes().replace(b"\r\n", b"\n"))


print("| Case | Expected | Result |\n|---|---|---|")
res = [run("dry run by default", "dry", write=False), run("write: only the listed cells change, a second run is refused", "applied"),
       run("last old value differs", "untouched", swap(-1, "old", "something else")), run("one old value differs by a space", "untouched", swap(0, "old", " ")),
       run("unknown id", "untouched", swap(3, "id", "F9999")), run("unknown column", "untouched", swap(3, "column", "notes")),
       run("change to an id", "untouched", swap(3, "column", "id")), run("cell listed twice", "untouched", lambda fx: fx + [fx[0]]),
       run("other file named", "untouched", swap(0, "file", "STRUCTURE.md")), run("ledger with other line ends", "untouched", edit_ledger=spoil)]
assert all((SRC / n).read_bytes() == before[n] for n in NAMES); print("\nThe source ledger is unchanged."); sys.exit(not all(res))
