"""Exact tail of the T1693 deciding permutation, added after the score and not deciding.

The stratum laws are convolved, so the value has no seed. Usage: t1693_exact.py DL
"""
import json
import sys

import t1693 as t


def exact_p(design):
    units, labels = design["units"]["1"], design["seen"]
    agree, _, _, fixed, rows = t.moments(design, units, labels, t.margins(design, labels))
    low, dist = 0, [1.0]
    for n, k, w in rows:
        values, cumulative = t.law(n, k, w.count(1), w.count(-1))
        ways = [b - a for a, b in zip([0, *cumulative], cumulative)]
        first = values[0]
        out = [0.0] * (len(dist) + values[-1] - first)
        for value, count in zip(values, ways):
            share = count / cumulative[-1]
            for i, p in enumerate(dist, value - first):
                out[i] += p * share
        low, dist = low + first, out
    return sum(p for total, p in enumerate(dist, fixed + low) if total >= agree)


def main():
    out = t.ROOT / "results" / "t1693"
    for name in ("IT2a", "GC2a"):
        p = exact_p(t.committed_design(sys.argv[1], name, out))
        scored = t.load_json(out, f"score_{name}.json")["deciding"]["p"]
        (out / f"exact_{name}.json").write_text(json.dumps({"exact_p": p, "scored_p": scored}, indent=1) + "\n")
        print(f"{name} exact p {p:.6f}, scored p {scored:.6f}")


if __name__ == "__main__":
    main()
