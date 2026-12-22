"""Compare doubtful marks with length matching and an IT2a word list."""
import argparse
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from random import Random
import sys

ARGS = sys.argv[5:]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t749_gaps as base
from t749_gaps import old, stats, check, table, row

OUT = base.ROOT.parent / "t753"
VARIANTS = ("Length", "IT", "Combined")
SAMPLES = ("All", "A", "B", "Gallows", "Pieces")


def bins(left, right):
    a, b = (len(old.joins.lines.glyphs(s)) for s in (left, right))
    check(min(a, b) >= 1, "empty adjacent piece")
    return min((a+b)//2, 4), min(a, b, 3)


def grouping(variant, pair, lengths):
    return (pair, *lengths) if variant in ("Length", "Combined") else pair


def choose(variant, own, it):
    return it if variant in ("IT", "Combined") else own


def decision(passed, estimates):
    if not passed["Length"] or not passed["IT"]:
        return "untestable"
    if all(estimates[v, r][1] > 1 for v in ("Length", "IT") for r in old.READERS):
        return "lexical survives"
    if all(estimates["Length", r][1] <= 1 <= estimates["Length", r][2] for r in old.READERS):
        return "length explains it"
    return "mixed"


def fixture(fault):
    base.fixture(fault)
    for a in range(1, 9):
        for b in range(1, 9):
            i = 1 + sum(a+b >= j for j in (4, 6, 8))
            j = 1 + sum(min(a, b) >= k for k in (2, 3))
            check(bins(("aa" if fault == "length" else "ch")*a, "o"*b) == (i, j), "length bins")
    check(bins("c", "h") == (1, 1), "cross-boundary glyph")
    check([grouping(k, 5, (2, 1)) for k in VARIANTS] == [(5, 2, 1), 5, (5, 2, 1)], "strata")
    a = base.dictionary({("p", 1): ("yo",)*5})
    b = base.dictionary({("p", 2): ("yo",)*3, ("q", 3): ("yo",)*5})
    if fault == "source":
        b = a
    check([base.exposure(choose(k, a, b), "p", "y", "o")[0] for k in VARIANTS] == [0, 1, 1]
          and base.exposure(b, "q", "y", "o")[0] is None, "outside dictionary")
    passed = dict.fromkeys(VARIANTS, True)
    passed["Combined"] = False
    est = {(v, r): (2., 1.2, 3.) for v in VARIANTS for r in old.READERS}
    check(decision(passed, est) == "lexical survives", "combined is descriptive")
    for r, label in zip(old.READERS, ("mixed", "length explains it")):
        est["Length", r] = (1.3, 1.01 if fault == "tie" else 1., 2.)
        check(decision(passed, est) == label, "inclusive endpoint")
    passed["IT"] = False
    check(decision(passed, {}) == "untestable", "gate decision")


def inputs(repo, dl):
    headers, data, inventory = old.read(repo, dl)
    root = repo / "voynich_20261028/data"
    _, it_words = old.joins.lines.read(root / "IT2a-n.txt", None)
    it = base.dictionary(it_words)
    source = [(root / "ZL3b-n.txt", None),
              (dl / "ivtff/GC2a-n.txt", old.joins.lines.gc.mapping.tables()["GC"])]
    for name, (path, mapping), counts in zip(old.READERS, source, inventory, strict=True):
        _, words = old.joins.lines.read(path, mapping)
        own = base.dictionary(words)
        separators = {(r["page"], r["num"]): r["seps"] for r in old.iv.read(path)[1]
                      if r["ltype"].startswith("P")}
        gaps = []
        for page, records in data[name].items():
            section = headers[page].get("L")
            for key, line in records.items():
                group = base.cuts(words[key], separators[key])
                check((len(group), sum(t[-1] for t in group)) == (line.n, line.marked), "line inventory")
                for pair, left, right, mark in group:
                    gaps.append((page, section, pair, bins(left, right), mark,
                                 base.exposure(own, page, left, right),
                                 base.exposure(it, page, left, right)))
        check(len(gaps) == counts[-1], "eligible gap total")
        yield name, gaps


def material(gaps, variant, observed=False, sample="All"):
    frame, audit = {}, Counter()
    for page, section, pair, lengths, mark, own, it in gaps:
        high, score, both = choose(variant, own, it)
        if sample in ("A", "B") and section != sample:
            continue
        if sample == "Gallows" and base.pairs.labels(pair) != ("o", "gallows"):
            continue
        if sample == "Pieces" and not both:
            continue
        audit[high] += 1
        audit["score"] += score
        if high is None:
            continue
        key = (page, grouping(variant, pair, lengths))
        if observed:
            cell = frame.setdefault(key, [0]*4)
            cell[2*(1-high)+int(not mark)] += 1
        else:
            cell = frame.setdefault(key, [0]*3)
            cell[0] += 1
            cell[1] += high
            cell[2] += mark
    return frame, audit


def support(margins):
    mixed = [k for k, (n, h, m) in margins.items() if 0 < h < n]
    info = [k for k in mixed if 0 < margins[k][2] < margins[k][0]]
    return len(margins), len(mixed), len(info), len({k[0] for k in info})


def collapse(frame):
    result = defaultdict(lambda: [0, 0, 0])
    for (page, key), values in frame.items():
        for j, count in enumerate(values):
            result[page, key[0]][j] += count
    return result


def gate(repo, dl, records):
    print("# T753 · Conditional gates before observed odds")
    refs = {name: (frame, audit) for name, frame, audit in base.material(repo, dl)}
    frames = {}
    table("Support", "Variant Reader Never Intermediate Common Strata Both-counts Informative Info-pages")
    for variant in VARIANTS:
        for name, gaps in records:
            frame, audit = material(gaps, variant)
            if variant == "Length":
                check((collapse(frame), audit) == refs[name], "original margins")
            elif variant == "Combined":
                check(collapse(frame) == frames["IT", name], "IT margins")
            frames[variant, name] = frame
            row(variant, name, audit[0], audit[None], audit[1], *support(frame))
    table("Synthetic odds of 1.5", "Variant Reader Copy Common-marks Null-expected MH Low High Empty Hit")
    hits = Counter()
    for variant in VARIANTS:
        rng = Random(1749)
        for name in old.READERS:
            for trial in range(1, 21):
                synthetic = stats.plant(frames[variant, name], rng)
                expected = stats.null_counts(synthetic)
                ratio = stats.estimate(synthetic)
                hit = ratio[1] > 1
                hits[variant, name] += int(hit)
                row(variant, name, trial, sum(c[0] for c in synthetic.values()), old.fmt(expected),
                    *old.show(ratio), "yes" if hit else "no")
    table("Decisions", "Variant ZL GC Required-each Status")
    passed = {}
    for variant in VARIANTS:
        counts = [hits[variant, r] for r in old.READERS]
        passed[variant] = min(counts) >= 16
        row(variant, *counts, 16, "passed" if passed[variant] else "untestable")
    return passed


def report(repo, dl, records, passed):
    from unittest.mock import patch

    print("# T753 · Doubtful marks with length and dictionary checks")
    print("\nOnly passing variants have observed estimates.")
    table("Observed", "Variant Sample Reader Common-marks Common-gaps Common-rate Never-marks Never-gaps Never-rate MH Low High Empty")
    estimates, details = {}, []
    for variant, ok in passed.items():
        if not ok:
            continue
        if variant == "IT":
            # Replace only the dictionary in the original pooled pipeline.
            _, words = old.joins.lines.read(repo / "voynich_20261028/data/IT2a-n.txt", None)
            with patch.object(base, "dictionary", return_value=base.dictionary(words)):
                refs = {name: (frame, audit) for name, frame, audit in base.material(repo, dl, True)}
        for sample in SAMPLES:
            for name, gaps in records:
                frame, audit = material(gaps, variant, True, sample)
                if variant == "IT" and sample == "All":
                    check((frame, audit) == refs[name], "unmodified strata with IT dictionary")
                margins = {key: list(stats.margins(cell)) for key, cell in frame.items()}
                check((margins, audit) == material(gaps, variant, False, sample), "observed margins")
                ratio = stats.estimate(frame)
                if sample == "All":
                    estimates[variant, name] = ratio
                row(variant, sample, name, *old.shares(frame.values())[:6], *old.show(ratio))
                n = audit[0]+audit[1]+audit[None]
                details.append((variant, sample, name, n, audit[None], old.fmt(audit["score"]/n),
                                *support(margins), old.fmt(stats.null_counts(frame))))
    print(f"\nOverall decision — {decision(passed, estimates)}.")
    table("Support", "Variant Sample Reader Gaps Omitted Mean-score Strata Both-counts Informative Info-pages Null-expected")
    for values in details:
        row(*values)
    print("\nOmitted counts joined forms found one to four times off the page. Mean score includes them.")
    print("Both-counts requires both groups. Informative also requires both mark states.")
    print("Null-expected counts marks among common joins at unit odds. Empty counts undefined draws.")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=("gate", "score"))
    p.add_argument("--mutate", choices=("length", "source", "tie", "local", "page", "mass", "gate"))
    args = p.parse_args(ARGS)
    fixture(args.mutate)
    repo, dl = Path(sys.argv[1]), Path(sys.argv[4])
    records = list(inputs(repo, dl))
    with redirect_stdout(StringIO()) as buf:
        passed = gate(repo, dl, records)
    if args.mode == "gate":
        print(buf.getvalue(), end="")
    else:
        check((OUT / "gate.md").read_text() == buf.getvalue()+("!" if args.mutate == "gate" else ""),
              "gate changed")
        report(repo, dl, records, passed)


if __name__ == "__main__":
    main()
