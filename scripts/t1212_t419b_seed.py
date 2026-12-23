"""Run the t419b panel job on the joined GC file under this process's hash seed. Diagnosis only.

Usage, from the tree copy's root: t1212_t419b_seed.py REPO BIBLES scripts DL OUTDIR"""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

tree = Path.cwd()
sys.path.insert(0, str(tree / "scripts"))
import t646_run as base
from t734_rows import joined_file

out = Path(sys.argv[5]).resolve()
out.mkdir(parents=True, exist_ok=True)
with TemporaryDirectory(dir=out) as folder:
    source, target = Path(folder) / "source.txt", Path(folder) / "GC-joined.txt"
    base.gc_file(sys.argv[4], source)
    joined_file(source, target)
    sys.argv = sys.argv[:5]
    base.child("t419b", "GC", target, out)
