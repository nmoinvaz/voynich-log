"""Count outer-band flags and compute their conditional upper tails."""
from collections import Counter
from fractions import Fraction
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1007_gate as g
from t898_score import summarize


def coverage(name, sample, pools):
    for label, keys in pools:
        subset = [(key, band, flag) for key, band, flag in sample if key in keys]
        totals = Counter(band for _, band, _ in subset)
        flags = Counter(band for _, band, flag in subset if flag)
        yield (name, label, len({key[0] for key in keys}), len(keys),
               len(subset), sum(flags.values()),
               totals["top"], flags["top"], totals["middle"], flags["middle"],
               totals["bottom"], flags["bottom"])


def measure(name, records, pooled):
    sample = list(g.sites(records))
    cells = g.cells(sample, split=True)
    g.require([(k, *v[:3]) for k, v in sorted(cells.items())] == pooled, "changed margins")
    rows = g.variable(cells)
    informative = {r[0] for r in rows}
    counts = list(coverage(name, sample, [("full", set(cells)), ("informative", informative)]))
    info = counts[1]
    x = info[7] + info[11]
    w = g.distribution(rows)
    p = Fraction(sum(w[x:]), sum(w))
    cut = g.cutoff(w)
    # Recount with the equivalent distribution formed by choosing outer slots.
    result, check = summarize(cells)
    g.require((info[6]+info[10], info[8], x, info[9]) == result[6:10], "band counts")
    g.require(check == p and (p <= Fraction(1, 20)) == (x >= cut), "tail check")
    detail = [(name, *key, *c, int(key in informative)) for key, c in sorted(cells.items())]
    expected = result[10]
    return (name, len(rows), info[5], x, expected, cut, f"{float(p):.10g}", int(x >= cut)), counts, detail


def main(args):
    if args.mutate:
        g.fixtures(args.mutate)
    data = g.gate(args.dl)
    scores, counts, detail = [], [], []
    for name, (records, pooled) in data.items():
        result, both, by_cell = measure(name, records, pooled)
        scores.append(result)
        counts.extend(both)
        detail.extend(by_cell)
    verdict = ("refuted", "undecided", "supported")[sum(r[-1] for r in scores)]
    g.save("score", "file cells flags X expected cutoff upper_p call", scores, args.verify)
    g.save("coverage", "file sample pages cells lines flags top top_flags middle middle_flags "
           "bottom bottom_flags", counts, args.verify)
    g.save("cells", "file page band_index end outer middle flags outer_flags informative",
           detail, args.verify)
    g.save("decision", "verdict", [(verdict,)], args.verify)
    print(verdict)


if __name__ == "__main__":
    main(g.options())
