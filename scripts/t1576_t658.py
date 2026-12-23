"""Print T658's ZL3b later-pair counts from its own loader on the tree's input.

Usage: t1576_t658.py REPO BIBLES SCRIPTS DL
"""
import collections
import sys
from pathlib import Path

sys.path.insert(0, sys.argv[3])
import t679_pairs as p  # noqa: E402

repo, dl = Path(sys.argv[1]), Path(sys.argv[4])
p.gc.shares.old.vx.setup(repo, dl)
counts = collections.Counter()
for classes in p.screen.load(repo / "voynich_20261028/data/ZL3b-n.txt", False):
    counts.update(classes[j - 1:j + 1] for j in range(1, len(classes)))
for key in p.PAIRS:
    print(key, counts[key], p.screen.NAME[key[0]], p.screen.NAME[key[1]])
