"""Compare the replayed T646 files with results/t646, and write texts.sha256.
Usage: t1093_compare.py REPO"""
import difflib, hashlib, sys
from pathlib import Path

repo = Path(sys.argv[1]).resolve()
old, new = repo / "results/t646", repo / "results/t1093/replay"
pairs = [(new / a / f.name, old / a / f.name) for a in ("zl", "gc") for f in sorted((new / a).iterdir())
         if f.suffix != ".log"]
pairs += [(new / n, old / o) for n, o in (("scores.md", "scores.md"), ("scores.json", "scores.json"),
          ("stored_scores.md", "scores.md"), ("stored_scores.json", "scores.json"), ("exploratory.md", "exploratory.md"),
          ("controls.md", "controls.md"), ("table.md", "table.md"))]
hashes, diffs = [], []
for a, b in pairs:
    name = a.relative_to(repo)
    if not b.exists():
        print(f"no stored copy  {name}"); continue
    x, y = a.read_bytes(), b.read_bytes()
    print(f"{'identical' if x == y else 'differs  '}  {name}  vs {b.relative_to(repo)}")
    if x != y:
        diffs += list(difflib.unified_diff(y.decode().splitlines(), x.decode().splitlines(),
                                           str(b.relative_to(repo)), str(name), lineterm="", n=0))
for f in sorted(new.rglob("*")):
    if f.is_file() and f.name != "texts.sha256":
        hashes.append(f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.relative_to(repo)}")
(new / "texts.sha256").write_text("\n".join(hashes) + "\n")
(new / "diffs.txt").write_text("".join(l[:600] + "\n" for l in diffs))
