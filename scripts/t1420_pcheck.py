"""Permutation p under T203's conventions with 100,000 draws, to place the 2,000-draw values."""
import json
import runpy
import sys
import tempfile
from pathlib import Path

out = Path(sys.argv[1])
here = Path(__file__).resolve().parent
real_argv = sys.argv
with tempfile.TemporaryDirectory() as scratch:
    sys.argv = [real_argv[0], scratch]
    code = runpy.run_path(str(here / "t1420_code.py"))
shared = code["compare"].__globals__
shared["DRAWS"] = 100_000
r = code["compare"](code["CODE"])
(out / "pcheck.json").write_text(
    json.dumps({"draws": 100_000, "perm_hits": r["perm_hits"], "p": r["p"]}, indent=1) + "\n"
)
