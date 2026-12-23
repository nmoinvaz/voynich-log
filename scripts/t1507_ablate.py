#!/usr/bin/env python3
"""T1507: drop one unstated convention at a time and show the deciding counts."""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1507_recount as own
import t1507_reviewed as rev

STEPS = ["none", "split", "next", "ends", "four", "first", "final", "braces"]


def main():
    data, table_path = sys.argv[1], sys.argv[2]
    table = json.load(open(table_path))["GC"]
    split_text = rev.split_text
    print("dropped\treading\tlines\topeners\tinternal\tpages\tOR\tp")
    for step in STEPS:
        # "braces" deletes what is inside {...} instead of keeping it.
        rev.split_text = ((lambda t: split_text(re.sub(r"\{[^}]*\}", "", t)))
                          if step == "braces" else split_text)
        for reading, name in own.FILES.items():
            every = rev.loci(os.path.join(data, name), table if reading == "GC2a" else None)
            lines = rev.sample(every, off=(step,))
            s = list(rev.tables(lines, "y+t", 1).values())
            a, b, c, d = (sum(t[i] for t in s) for i in range(4))
            orv = own.odds(s)
            p = rev.tail(rev.null(s), orv)
            print(f"{step}\t{reading}\t{len(lines)}\t{a}/{a + b}\t{c}/{c + d}"
                  f"\t{sum(map(own.informative, s))}\t{orv:.6f}\t{p:.6f}")


if __name__ == "__main__":
    main()
