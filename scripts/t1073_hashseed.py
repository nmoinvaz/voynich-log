"""T1073: drift of one committed T513 text under the current hash order.
Usage: PYTHONHASHSEED=N python -B t1073_hashseed.py LINES LAYOUT"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
args, sys.argv = sys.argv[1:], [sys.argv[0], ".", ".", ".", "."]
import scorecard as SC  # noqa: E402

lines = iter([tuple(w) for w in json.loads(s)] for s in open(args[0]))
T = [[[next(lines) for _ in para] for para in page] for page in json.load(open(args[1]))]
rho, p = SC.drift(SC.equal_pages(T))
print(f"rho {rho:+.6f} p {p:.4f}")
