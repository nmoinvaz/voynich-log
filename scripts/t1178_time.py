"""Time one planted trial of T745's gate without showing any result.

Takes t745_gaps.py's four paths, which the imported modules read from argv.
"""
from pathlib import Path
from random import Random
import sys
from time import process_time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t745_gaps as t

repo, dl = Path(sys.argv[1]), Path(sys.argv[4])
start = process_time()
designs = t.load(repo, dl, "All", False)
loaded = process_time()
rng = Random(1745)
t.stats.test([t.plant(d, rng) for d in designs])
print(f"load {loaded-start:.2f} s, one trial {process_time()-loaded:.2f} s")
