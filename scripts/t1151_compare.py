"""T1151: compare replayed T502 files with the committed ones; copy the small ones and list hashes.
Usage: t1151_compare.py REPO REPLAYDIR"""
import hashlib, shutil, sys
from pathlib import Path

repo, got = Path(sys.argv[1]), Path(sys.argv[2])
old, out = repo / "results/t502", repo / "results/t1151/replay"
(out / "t502").mkdir(parents=True, exist_ok=True)
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
lines, rows, bad = [], [], 0
for name in sorted({p.name for p in old.iterdir()} - {"plan.md"} | {p.name for p in got.iterdir()}):
    a, b = old / name, got / name
    state = "missing replay" if not b.exists() else "new file" if not a.exists() else "identical" if a.read_bytes() == b.read_bytes() else "DIFFERS"
    bad += state != "identical"
    rows.append(f"{state}  t502/{name}")
    if b.exists():
        lines.append(f"{sha(b)}  t502/{name}")
        if b.stat().st_size <= 100_000:
            shutil.copyfile(b, out / "t502" / name)
(out / "texts.sha256").write_text("\n".join(lines) + "\n")
(out / "compare.txt").write_text("\n".join(rows) + f"\n{len(rows)} files, {bad} not identical\n")
print((out / "compare.txt").read_text(), end="")
sys.exit(bad > 0)
