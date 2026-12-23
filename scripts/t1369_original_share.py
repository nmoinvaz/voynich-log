#!/usr/bin/env python3
"""Unrounded shares from T133's own code under the logged-era brace reader.

Usage: t1369_original_share.py REPO DL, where REPO holds voynich_20261028/data/ZL3b-n.txt.
Imports the reviewed script, so it is no part of the independent recount.
"""
import sys
import types
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
KEEP = 't = re.sub(r"\\{([^}]*)\\}", r"\\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")'
DROP = 't = re.sub(r"<[^>]*>|\\{[^}]*\\}", "", t).replace(",", ".")'

source = (HERE / "t130_133.py").read_text(encoding="utf-8")
assert source.count(KEEP) == 1
repo, dl = sys.argv[1], sys.argv[2]
# the reviewed script's imports read REPO BIBLES WORK DL from argv
sys.argv = [sys.argv[0], repo, str(Path(dl) / "bible"), repo, dl]
old = types.ModuleType("t130_133")
old.__file__ = str(HERE / "t130_133.py")
exec(compile(source.replace(KEEP, DROP), old.__file__, "exec"), old.__dict__)

old.vx.setup(repo, dl)
Z = old.zl_lines(Path(repo))
for lang in "AB":
    pages = {}
    for lg, pg, w, st, _ in Z:
        if lg == lang:
            pages.setdefault(pg, []).append((w, st))
    groups = {"lines": [[Counter(g for x in w for g in x) for w, st in ls if not st]
                        for ls in pages.values()],
              "words": [[Counter(x) for x in w[1:-1]] for ls in pages.values()
                        for w, _ in ls if len(w) >= 4]}
    for test, g in groups.items():
        real, mean, ratio, share = old.split_test(g)
        print(f"{lang} {test}: real {real:.5f} mean {mean:.5f} ratio {ratio:.2f} "
              f"share {share:.3f} splits below {round(share * 200)}/200")
