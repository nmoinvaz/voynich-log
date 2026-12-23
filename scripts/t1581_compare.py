"""After the blind pass: compare changed lines and Berlin marks with the reviewed code's.

python3 t1581_compare.py DATA
"""
import collections
import csv
import os
import sys
import types
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.modules["t632_shares"] = types.ModuleType("t632_shares")  # not needed to read lines
import t1581_clean as clean
import t1581_parse as parse
import t652_sources as reviewed


def table(path, columns):
    with open(path, encoding="utf-8", newline="") as f:
        return {(r["id"], r["block"], r["line"]):
                tuple("kept" if r[c] == "keep" else r[c] for c in columns)
                for r in csv.DictReader(f)}


def main(data):
    mine = table("results/t1581/changes.csv", ("slot_pooled", "slot_own", "pooled", "own"))
    theirs = table("results/t929/changes.csv",
                   ("native_slot", "own_slot", "native_reason", "own_reason"))
    both = set(mine) & set(theirs)
    print("changed rows", len(mine), len(theirs), "only recount", len(set(mine) - both),
          "only T929", len(set(theirs) - both), "differing",
          sum(mine[k] != theirs[k] for k in both))
    raw = collections.defaultdict(list)
    reviewed.berlin(Path(data), raw, collections.Counter())
    own = parse.berlin(data, "nonalpha")
    for wid in sorted(raw):
        a = [bool(line[2] or (i and b[i - 1][3])) for b in raw[wid] for i, line in enumerate(b)]
        b = [clean.decide(wid, prev, line, None, clean.DEFAULT) == "marked"
             for *_, prev, line in clean.lines_of(own[wid], clean.DEFAULT)]
        print(wid, "lines", len(a), len(b), "marked", sum(a), sum(b),
              "differing", sum(x != y for x, y in zip(a, b)))


if __name__ == "__main__":
    main(sys.argv[1])
