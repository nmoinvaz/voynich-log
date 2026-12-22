"""Compare fixed line samples with uncertain gaps split or joined."""
import argparse
from collections import defaultdict
from contextlib import redirect_stdout
from io import StringIO
from math import isclose
from pathlib import Path
from random import Random
from statistics import fmean, pstdev
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t667_length as prior
import t711_gaps as pieces
import t723_clean as ref
from t723_clean import check, lines, POS, ROOT, row, table

iv = lines.gc.iv


def driven(gap, split, joined, half):
    return gap[1] > 0 and (split[2] < half < joined[1] or joined[2] < half < split[1])


def interval(records):
    if not records:
        return []
    pages = defaultdict(list)
    for page, values in records:
        pages[page].append(values)
    n = len(pages)
    groups = list(pages.values())
    totals = np.array([np.sum(group, axis=0) for group in groups])
    counts = np.array([len(group) for group in groups])
    rng = Random(727)
    draws = np.array([rng.choices(range(n), k=n) for _ in range(2000)])
    means = totals[draws].sum(axis=1)/counts[draws].sum(axis=1)[:, None]
    check(np.allclose(means[0], np.mean([v for j in draws[0] for v in groups[j]], axis=0)),
          "page multiplicity")
    return list(zip(totals.sum(axis=0)/counts.sum(), *np.percentile(means, [2.5, 97.5], axis=0)))


def pair(words, separators, pos, sd):
    groups = pieces.joined(words, separators)
    if None in groups[pos][0]:
        return None
    good = [(len(g), bool(m)) for g, m in groups if None not in g]
    if len(good) < 2:
        return None
    lengths, flags = zip(*good)
    mark = flags[pos]
    other = (sum(flags)-mark)/(len(flags)-1)
    boundary = 1 if pos == 0 else len(words)-1
    check(mark == (separators[boundary] == ","), "inward gap")
    gaps = [int(separators[i] == ",") for i in range(1, len(words))
            if i != boundary and words[i] and words[i-1]]
    adjacent = (mark, fmean(gaps), mark-fmean(gaps)) if gaps and all(words[boundary-1:boundary+1]) else None
    sizes = [len(lines.glyphs(w)) for w in words if w]
    split, joined = (prior.old.d(w, sd, pos) for w in (sizes, lengths))
    return (float(mark), other, mark-other, split, joined, joined-split), adjacent


def keep(key, labels, uncertain):
    return labels.get(key) != "Clean" and key not in uncertain


def fixture(fault):
    ref.fixture(None)
    tokens, seps, _, _ = iv.tokens("ch,ar.y<->oy")
    words = tuple("".join(w) for w in tokens)
    check(words == ("ch", "ar", "y", "oy") and seps == ["", ",", ".", "-"], "comma reader")
    if fault == "comma":
        seps[1] = "."
    trial, adjacent = pair(words, seps, 0, 1.)
    check(np.allclose(trial, (1., 0., 1., -2/3, 1.5, 1.5+2/3)) and adjacent == (1, 0., 1.),
          "first join")
    trial, _ = pair(("q", "ch", "o", "y", "t"), ("", ".", ".", ",", ","), -1, 1.)
    check(trial == (1., 0., 1., 0., 2., 2.), "final chain")
    for w, sep in [(("a", None, "y"), ("", ",", ".")), (("a", "y"), ("", ","))]:
        check(pair(w, sep, 0, 1.) is None, "target or comparator unavailable")
    labels = dict(a="Unreadable", b="Clean", c="Different")
    removed = set() if fault == "overlap" else {"a"}
    check([k for k in "abcd" if keep(k, labels, removed)] == ["c", "d"], "overlapping exclusions")
    a, b, c = (.3, .2, .4), (.1, 0., .2), (-.2, -.3, -.1)
    check(driven(a, a, c, 0) and driven(a, c, a, 0) and not driven(b, a, c, 0)
          and not driven(a, a, c, .19 if fault == "threshold" else .2), "strict threshold")
    toy = interval([("p", (0.,)), ("p", (0.,)), ("q", (3.,))])
    check(toy == [(1., 0., 3.)], "page resampling")


def reproduce(repo, dl, fault):
    with redirect_stdout(StringIO()) as gate:
        ready, passed = ref.screen(repo, dl)
    with redirect_stdout(StringIO()) as result:
        ref.report(ready, passed)
    for path, text in [("gate", gate), ("tables", result)]:
        check((ROOT / f"t723/{path}.md").read_text() == text.getvalue()+("!" if fault == "prior" else ""),
              "T723 "+path)


def inventory(repo, dl):
    labels = next(ref.sources(repo, dl))[3]
    readers, uncertain, common = {}, set(), None
    for name in lines.READINGS:
        gc = name == "GC2a"
        path = dl / "ivtff/GC2a-n.txt" if gc else repo / f"voynich_20261028/data/{name}-n.txt"
        mapping = lines.gc.mapping.tables()["GC"] if gc else None
        readers[name] = ref.stream(path, mapping)
        keys = set(readers[name])
        common = keys if common is None else common & keys
        _, loci = iv.read(path)
        uncertain.update((r["page"], r["num"]) for r in loci if r["ltype"].startswith("P")
                         and ("," in r["seps"] or "," in iv.clean_text(r["raw"])))
    check(not any(labels.get(k) == "Clean" for k in uncertain), "clean line marked uncertain")
    cells = {}
    for text, blocks in lines.voynich(repo, dl):
        name, sec = text.split("-")
        if name == "IT2a":
            continue
        raw = readers[name]
        words = {k: w for k, (w, _, s) in raw.items() if s == sec}
        samples = ref.samples(blocks, words)
        scale = pstdev(x for _, w in samples["Main"] for x in w)
        keys = iter(words)
        trimmed = {}
        for page, block, vocab in blocks:
            for j, (_, w) in enumerate(block):
                key = next(keys)
                start = int(bool(lines.boundary(block, j, vocab)[1]))
                check(key[0] == page and w == words[key], "original line")
                trimmed[key] = w[start:], raw[key][1][start:]
        for target, records in samples.items():
            vals = []
            for key, sizes in records:
                actual = tuple(len(lines.glyphs(w)) for w in trimmed[key][0] if w)
                check(actual == sizes, "token lengths")
                vals.append(prior.old.d(sizes, scale, POS[target]))
            a, lo, hi = prior.old.page_ci([k[0] for k, _ in records], vals)
            check(f"| {text} | {target} | {len(records)} | {a:+.5f} | {lo:+.5f} | {hi:+.5f} |"
                  in ref.first.REF.read_text().splitlines(), "T667 baseline")
            cells[text, target] = scale, a, [(k, *trimmed[k], v) for (k, _), v in zip(records, vals, strict=True)]
    check(len(cells) == 12, "reading inventory")
    return cells, labels, common, uncertain


def fmt(ci):
    return [f"{x:+.6f}" for x in ci]


def report(cells, labels, common, uncertain):
    print("# T727 · Uncertain spaces and word length")
    print("\nT667 splits at commas. T723 gate and estimates reproduced byte for byte.")
    shares, contrasts, complement, verdicts = [], [], [], []
    for (text, target), (scale, full, records) in cells.items():
        paired, gaps, excluded, rest, retained = [], [], [], [], []
        missing = 0
        for key, words, seps, baseline in records:
            page = key[0]
            outcome = pair(words, seps, POS[target], scale)
            if outcome is not None:
                values, adjacent = outcome
                check(isclose(values[3], baseline, abs_tol=1e-12), "paired split baseline")
                paired.append((page, values))
                if adjacent:
                    gaps.append((page, adjacent))
            if labels.get(key) != "Clean":
                rest.append((page, (baseline,)))
                missing += key not in common
                group = retained if keep(key, labels, uncertain) else excluded
                group.append(rest[-1])
        rates = interval(paired)
        for name, data, stats in [("Groups", paired, rates), ("Gaps", gaps, interval(gaps))]:
            shares.append((text, target, name, len(data), f"{stats[0][0]:.6f}", f"{stats[1][0]:.6f}",
                           *fmt(stats[2])))
        split, joined, change = rates[3:]
        contrasts.append((text, target, len(records), len(paired), len(records)-len(paired),
                          f"{full:+.6f}", f"{full/2:+.6f}", *fmt(split), *fmt(joined), *fmt(change)))
        verdicts.append((text, target, "yes" if rates[2][1] > 0 else "no",
                         "yes" if driven((1, 1, 1), split, joined, full/2) else "no",
                         "yes" if driven(rates[2], split, joined, full/2) else "no"))
        before, after, removed = [interval(items)[0] for items in (rest, retained, excluded)]
        check(isclose(len(rest)*before[0], len(retained)*after[0]+len(excluded)*removed[0], abs_tol=1e-10),
              "complement mean")
        if text.startswith("ZL3b"):
            check(f"| {text[-1]} | {target} | Complement | {len(rest)} | {len(set(p for p, _ in rest))} | "
                  f"{full:+.6f} | {before[0]:+.6f} |" in (ROOT / "t723/tables.md").read_text(),
                  "T723 original complement")
        complement.append((text, target, len(rest), missing, *fmt(before), len(excluded), *fmt(removed),
                           len(retained), *fmt(after)))
    for title, headings, rows in [
        ("Uncertain shares", "Unit Lines Target-rate Other-rate Difference Low High", shares),
        ("Split and joined lengths",
         "Full Paired Lost Full-D Half Split Low High Joined Low High Change Low High", contrasts),
        ("Removing any-reading uncertainty",
         "Rest Missing D Low High Removed D Low High Retained D Low High", complement),
        ("Grouped rule", "Above-zero Opposite-sides Driven", verdicts)
    ]:
        table(title, "Reading Target "+headings)
        for item in rows:
            row(*item)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("fixture", "control", "score"))
    parser.add_argument("--mutate", choices=("comma", "overlap", "threshold", "prior"))
    args = parser.parse_args(sys.argv[5:])
    fixture(args.mutate)
    if args.mode != "fixture":
        repo, dl = Path(sys.argv[1]), Path(sys.argv[4])
        reproduce(repo, dl, args.mutate)
        data = inventory(repo, dl)
        if args.mode == "score":
            report(*data)
