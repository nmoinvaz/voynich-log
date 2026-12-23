"""T1641 recount under the reviewed code's convention for the steps the reports leave open.

usage: t1641_final.py run <dl> <outdir>      every value, into <outdir>/values.json
       t1641_final.py steps <dl> <out.json>  observed D with one step at a time put back
"""
import json
import os
import re
import sys

import t1641_recount as R

blind_load, blind_twins = R.load, R.twins


def load(path, table=None, drop_codes=True):
    """GC2a: an @nnn; code has no table entry, so its word is dropped. Apostrophes go."""
    lines = blind_load(path, None if table is None else dict(table))
    if table is not None and drop_codes:
        lines = [[None if w is None or "@" in w else w for w in ws] for ws in lines]
    return [[None if w is None else w.replace("'", "") for w in ws] for ws in lines]


def twins(tokens, initial_ch=True, any_t=True):
    """ch/sh: initial ch only. t/k: any one letter t read as k, inside cth too."""
    found = blind_twins(tokens)
    counts = R.Counter(t[0] for t in tokens)
    common = {w for w in counts if counts[w] >= 30}
    if initial_ch:
        found["ch/sh"] = sorted((a, "sh" + a[2:]) for a in common
                                if a.startswith("ch") and "sh" + a[2:] in common)
    if any_t:
        found["t/k"] = sorted({(a, a[:i] + "k" + a[i + 1:]) for a in common
                               for i, c in enumerate(a) if c == "t" and a[:i] + "k" + a[i + 1:] in common})
    else:
        found["t/k"] = sorted({(a, "".join(u[:i] + ["k"] + u[i + 1:])) for a in common
                               for u in [R.units(a)] for i, c in enumerate(u)
                               if c == "t" and "".join(u[:i] + ["k"] + u[i + 1:]) in common})
    return found


def observed(dl, table, initial_ch=True, any_t=True, drop_codes=True):
    out = {}
    for name, fname, tab in (("IT2a", "IT2a-n.txt", None), ("GC2a", "GC2a-n.txt", table)):
        toks = R.midline(load(os.path.join(dl, "ivtff", fname), tab, drop_codes))
        pairs = twins(toks, initial_ch, any_t)
        r = out[name] = {"midline": len(toks), "prev_unreadable": sum(t[3] is None for t in toks)}
        for f in R.FAMILIES:
            if name == "IT2a" and f == "o/qo":
                continue
            cells = R.cells_of(toks, pairs[f])
            d = R.stat(R.values(cells))
            u = R.stat(R.values(R.merged(cells)))
            r[f] = {"pairs": len(pairs[f]), "tokens": sum(len(a) + len(b) for _, a, b in cells),
                    "strat": f"{d:+.4f}", "unstrat": f"{u:+.4f}", "share": f"{d / u:.3f}"}
    return out


def main(argv):
    if argv[0] == "run":
        R.load = load
        R.twins = twins
        R.main(argv[1], argv[2])
        return
    table = json.load(open("results/t442/t442b_tables.json"))["GC"]
    out = {"code": observed(argv[1], table),
           "ch at any position": observed(argv[1], table, initial_ch=False),
           "cth and ckh not twins": observed(argv[1], table, any_t=False),
           "GC2a codes kept": observed(argv[1], table, drop_codes=False)}
    with open(argv[2], "w") as f:
        json.dump(out, f, indent=1, sort_keys=True)
        f.write("\n")


if __name__ == "__main__":
    main(sys.argv[1:])
