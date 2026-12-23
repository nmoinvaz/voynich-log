"""Time one load and one ten-seed sample, and list the files and modules T728 reads."""
import hashlib
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
opened = set()
sys.addaudithook(lambda event, args: opened.add(str(args[0])) if event in ("open", "subprocess.Popen") else None)
start = monotonic()
import t728_thirds as new

dl = Path(sys.argv[4])
with TemporaryDirectory() as folder:
    data, _ = new.old.load(dl, Path(folder))
loaded = monotonic()
zl, _, design, split = data["B"]
new.old.sample(zl, design, split)
print(f"load {loaded-start:.1f} s, one sample of B {monotonic()-loaded:.1f} s")
for name in ("t156_161", "t728_gaps", "t722_kinds"):
    print(name, "imported" if name in sys.modules else "not imported")

roots = [here.parent, Path(sys.argv[1]).resolve(), dl.resolve()]
paths = {Path(p).resolve() for p in opened if p[:1] != "<"}
paths |= {Path(m.__file__).resolve() for m in list(sys.modules.values()) if getattr(m, "__file__", None)}
for path in sorted(paths):
    if path.is_file() and any(path.is_relative_to(r) for r in roots):
        print("input", hashlib.sha256(path.read_bytes()).hexdigest(), path)
