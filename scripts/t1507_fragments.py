#!/usr/bin/env python3
"""T1507, exploratory: openers on lines whose first word the sample removes as a split fragment."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1507_recount as own
import t1507_reviewed as rev


def summary(label, lines):
    s = list(rev.tables(lines, "y+t", 1).values())
    a, b, c, d = (sum(t[i] for t in s) for i in range(4))
    dist = rev.null(s)
    orv = own.odds(s)
    vals = rev.bootstrap(s)[0]
    low, high = (own.quantile(vals, q)[0] for q in (.025, .975))
    print(f"{label}\topeners={a}/{a + b}\tinternal={c}/{c + d}\tpages={sum(map(own.informative, s))}"
          f"\tOR={own.fmt(orv)}\tp={own.fmt(rev.tail(dist, orv))}"
          f"\tinterval={own.fmt(low)}..{own.fmt(high)}")


def main():
    data, table_path = sys.argv[1], sys.argv[2]
    table = json.load(open(table_path))["GC"]
    for reading, name in own.FILES.items():
        every = rev.loci(os.path.join(data, name), table if reading == "GC2a" else None)
        cut, physical = [], []
        lines = rev.sample(every, cut, physical)
        promoted = [line for line, c in zip(lines, cut) if c]
        s = list(rev.tables(promoted, "y+t", 1).values())
        print(f"{reading}\tlines={len(lines)}\tfirst_word_removed={len(promoted)}"
              f"\tpromoted_openers={sum(t[0] for t in s)}/{sum(t[0] + t[1] for t in s)}")
        summary(f"{reading} as logged", lines)
        summary(f"{reading} physical first word", physical)
        main_cell = list(rev.tables(physical, "y+t", 1).values())
        rows = rev.gate(main_cell, rev.null(main_cell))
        print(f"{reading} physical first word\tgate_hits={sum(r[4] and r[6] < .05 for r in rows)}/20"
              f"\tfalse={sum(r[2] < .05 for r in rows)}")
        gone = [line for line, c in zip(physical, cut) if c]
        s = list(rev.tables(gone, "y+t", 1).values())
        print(f"{reading}\tremoved_openers={sum(t[0] for t in s)}/{sum(t[0] + t[1] for t in s)}")


if __name__ == "__main__":
    main()
