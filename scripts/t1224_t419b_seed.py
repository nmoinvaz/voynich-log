"""Run the t419b panel job on T757's full-join input under this process's hash seed. Diagnosis only.

Usage, from the tree copy's root: t1224_t419b_seed.py REPO BIBLES scripts DL OUTDIR"""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

tree = Path.cwd()
sys.path.insert(0, str(tree / "scripts"))
import t646_run as base
from t757_edits import generate

out = Path(sys.argv[5]).resolve()
out.mkdir(parents=True, exist_ok=True)
with TemporaryDirectory(dir=out) as folder:
    target = Path(folder) / "full.txt"
    generate(Path(sys.argv[1]) / base.ZL, target, "full")
    sys.argv = sys.argv[:5]
    base.child("t419b", "GC", target, out)
