"""Post hoc: rerun t402_end_lock.py unchanged in process and report the language median without the Vietnamese-tok duplicate.
Usage: t981_vitok.py REPO BIBLES WORK DL OUT.md"""
import contextlib, io, runpy, statistics, sys
from pathlib import Path

with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    g = runpy.run_path(str(Path(__file__).parent / "t402_end_lock.py"), run_name="__main__")
plain = g["plain"]
rest = {k: v for k, v in plain.items() if k != "Vietnamese-tok"}
for name, d in (("as run", plain), ("without Vietnamese-tok", rest)):
    print(f"{name}: n {len(d)}, median {statistics.median(d.values()):.3f}, max {max(d.values()):.3f}")
print(f"Vietnamese {plain['Vietnamese']:.3f}, Vietnamese-tok {plain['Vietnamese-tok']:.3f}")
