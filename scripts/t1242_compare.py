"""T1242: compare results/t1242/replay with results/t822 byte for byte and write compare.csv and texts.sha256."""
import csv
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "results"
OLD, NEW = ROOT / "t822", ROOT / "t1242/replay"
SKIP = {"texts.sha256"}


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


files = sorted(p.relative_to(NEW) for p in NEW.rglob("*") if p.is_file() and p.name not in SKIP)
rows = [(str(f), "identical" if (OLD / f).is_file() and sha(OLD / f) == sha(NEW / f) else "differs") for f in files]
rows += [(str(p.relative_to(OLD)), "not replayed") for p in sorted(OLD.rglob("*"))
         if p.is_file() and p.name != "README.md" and p.relative_to(OLD) not in files]
with (ROOT / "t1242/compare.csv").open("w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["file", "status"])
    w.writerows(rows)
big = [f for f in files if (NEW / f).stat().st_size > 100_000]
(NEW / "texts.sha256").write_text("".join(f"{sha(NEW / f)}  {f}\n" for f in big))
for r in rows:
    if r[1] != "identical":
        print(*r)
print(sum(r[1] == "identical" for r in rows), "identical of", len(files), "replayed")
