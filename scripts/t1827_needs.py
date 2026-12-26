"""T1827: what t1820_window.py's run step reads besides the problem files and the binaries. Outside the plan's rule.

Usage: t1827_needs.py   (python3.14 -B -s) -> results/t1827/needs.csv
Imports the runner and builds every letter model's scorer, noting each file opened. No solver runs."""
import csv, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DL = Path.home() / "Source/voynich-log/dl"
opened = set()
sys.addaudithook(lambda event, args: event == "open" and isinstance(args[0], str) and opened.add(args[0]))
sys.path.insert(0, str(HERE))
argv, sys.argv = sys.argv, sys.argv[:1]
import t1820_window as W  # noqa: E402
sys.argv = argv

for model in W.X.MODELS:
    W.S.scorer_for(model, str(DL / "bible"), DL)
    print(model, flush=True)

rows = []
for p in sorted({Path(p).resolve() for p in opened}):
    for name, base in (("dl", DL.resolve()), ("repo", ROOT)):
        if p.is_file() and p.is_relative_to(base) and p.suffix != ".pyc":
            rows.append(dict(where=name, path=p.relative_to(base).as_posix(), bytes=p.stat().st_size))
rows.sort(key=lambda r: (r["where"], r["path"]))
with open(ROOT / "results/t1827/needs.csv", "w", encoding="utf-8", newline="") as f:
    out = csv.DictWriter(f, ["where", "path", "bytes"], lineterminator="\n")
    out.writeheader()
    out.writerows(rows)
for where in ("dl", "repo"):
    got = [r for r in rows if r["where"] == where]
    print(where, len(got), "files", sum(r["bytes"] for r in got), "bytes")
