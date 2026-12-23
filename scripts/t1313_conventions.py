import subprocess, sys, types
from pathlib import Path

def load(src, name):
    m = types.ModuleType(name)
    exec(src.replace("\nmain()\n", "\n"), m.__dict__)
    return m

new = load(Path("scripts/t1313_recount.py").read_text(), "new")
old = load(subprocess.check_output(["git", "show", "7da64a15:scripts/t1313_recount.py"], text=True), "old")
lines = Path(sys.argv[1]).read_text(encoding="latin-1").splitlines()
key = lambda rs: [(r["page"], r["type"], [(x["locus"], x["raw"]) for x in r["labels"]]) for r in rs]
a, b = key(old.parse(lines)), key(new.parse(lines))
print("ring sets identical:", a == b, len(a), len(b))
rings = new.measured(new.parse(lines))
print("start clocks:", sorted(r["labels"][0]["clock"] for r in rings))
print("first locus unreadable:", sum(r["m"][0] is None for r in rings),
      "rings with <3 readable:", sum(sum(map(bool, r["m"])) < 3 for r in rings),
      "constant length:", sum(len({m["len"] for m in r["m"] if m}) == 1 for r in rings))
n = sum(1 for r in rings for i, m in enumerate(r["m"]) if m and int(i / (len(r["m"]) - 1) * 5) != 5 * i // (len(r["m"]) - 1) and min(4, int(i / (len(r["m"]) - 1) * 5)) != min(4, 5 * i // (len(r["m"]) - 1)))
print("fifth float/integer differences:", n)
