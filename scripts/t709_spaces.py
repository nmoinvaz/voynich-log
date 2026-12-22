"""Compare ending associations by three-way agreement about word count."""
import argparse
import builtins
from collections import Counter
from contextlib import contextmanager
import io
from itertools import combinations
from pathlib import Path
from random import Random
from statistics import mean
import sys
from tempfile import TemporaryDirectory

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
ARGS = sys.argv[5:]
sys.argv = sys.argv[:5]
import t709_boot as boot
import t646_explore as prev
import t653_agreement as align
from t653_agreement import gc, row, table
from t659_final import read, glyphs

ROOT = Path(__file__).resolve().parents[1] / "results/t709"
NAMES = ("ZL", "IT2a", "GC2a")
G, Q = prev.G, prev.Q


@contextmanager
def common(split):
    symbols = Q.symbols
    Q.symbols = lambda _: split
    try:
        yield
    finally:
        Q.symbols = symbols


def units(path):
    old = builtins.open, io.open
    calls = prev.W.swap(path)
    try:
        data = {s: Q.layout_units(prev.REPO, s) for s in "AB"}
    finally:
        builtins.open, io.open = old
    if not calls:
        raise ValueError("file substitution failed")
    return data


def paths(dl, tmp):
    gc_path = tmp / "gc-eva.txt"
    prev.W.gc_file(dl, gc_path)
    path = prev.REPO / "voynich_20261028/data"
    return path / "ZL3b-n.txt", path / "IT2a-n.txt", gc_path


def controls(inputs, tmp, mutation):
    all_units = [units(p) for p in inputs]
    pair, counts = prev.spacing(inputs[0], inputs[2], tmp)
    if counts != {"equal": 2252, "unequal": 1867}:
        raise ValueError("T646 sample counts failed")
    ref = (ROOT.parent / "t646/exploratory.md").read_text().splitlines()
    splits = {}
    table("Two-reader reproduction", "Section Class ZL GC2a")
    for sec in "AB":
        splits[sec] = Q.symbols([u for data in all_units for u in data[sec]])
        with common(splits[sec]):
            for kind in ("equal", "unequal"):
                vals = [mean(G.ee(pair[n, kind, sec], Random(s))[0] for s in prev.SEEDS)
                        for n in ("ZL", "GC2a")]
                if mutation == "prior":
                    vals[0] += .01
                cells = (sec, kind, *(f"{x:.3f}" for x in vals))
                if not any(line.startswith("| " + " | ".join(cells) + " |") for line in ref):
                    raise ValueError(f"T646 split mismatch {cells}")
                row(*cells)
                sys.stdout.flush()
    return splits


def loads(inputs, dl):
    table_gc = gc.mapping.tables()["GC"]
    gc.fixture(table_gc)
    sources = [*inputs[:2], dl / "ivtff/GC2a-n.txt"]
    raw, tags = [], []
    for j, p in enumerate(sources):
        conversion = table_gc if j == 2 else None
        meta, tags0 = align.read(p, conversion)
        raw.append(read(p, conversion)[1])
        tags.append(tags0)
        if not j:
            language = {k: meta[k[0]].get("L") for k in tags0}
    return tags, raw, language


def classify(tags, language, readable):
    results = {}
    table("Three-way counts", "Section ZL Missing Same Differ Same-to-differ Differ-to-same")
    for sec in "AB":
        zl = {k: w for k, w in tags[0].items() if language[k] == sec}
        _, _, c = align.align(zl, *tags[1:])
        keys = zl.keys() & tags[1].keys() & tags[2].keys()
        same = {k for k in keys if len({len(d[k]) for d in tags}) == 1 and zl[k]}
        other = keys - same
        observed = len(zl), c["missing"], len(other), len(same)
        if (observed != {"A": (1557, 0, 707, 850), "B": (2467, 1, 1356, 1110)}[sec]
                or len(same) != c["equal"]):
            raise ValueError("T653 inventory mismatch")
        equal = {k for k in keys if len({d[k] for d in readable}) == 1}
        row(sec, len(zl), c["missing"], len(same), len(other), len(same-equal), len(other & equal))
        results[sec] = {"agree": same, "differ": other}
    return results


def select(inputs, tags, language, tmp):
    lines = [p.read_text().splitlines() for p in inputs]
    counts = [dict(v for raw in rows if (v := prev.count(raw))) for rows in lines]
    groups = classify(tags, language, counts)
    sections = {}
    for kind in ("agree", "differ"):
        selected = groups["A"][kind] | groups["B"][kind]
        for name, records in zip(NAMES, lines):
            wanted = [raw for raw in records if raw.startswith("<f") and
                      ("." not in raw.split(">")[0] or ((v := prev.count(raw)) and v[0] in selected))]
            path = tmp / f"{kind}-{name}.txt"
            path.write_text("\n".join(wanted) + "\n")
            for sec, data in units(path).items():
                sections[sec, kind, name] = data
    return sections, groups


def reference():
    saved = (ROOT.parent / "t646/zl/t369.out").read_text()
    table("Frozen T369 natural ranges", "Layout Lower Upper")
    for sec in "AB":
        values = [float(c[3]) for line in saved.splitlines() if line.startswith("| ")
                  if (c := [s.strip() for s in line.split("|")[1:-1]])[1] == sec
                  and c[0].split()[0] in G.W.LANGS]
        if len(values) != 9:
            raise ValueError("T369 reference missing")
        row(sec, f"{min(values):.3f}", f"{max(values):.3f}")


def outcome(cells):
    def crosses(label):
        return all(lo <= 0 <= hi for _, lo, hi in cells[label])
    if crosses("agree"):
        return "reader-independent" if crosses("differ") else "spacing-dependent"
    return "mixed"


def chunks(a, b):
    if not a or not b or not all(a) or not all(b):
        return None

    def boundaries(words):
        seq, cuts = [], {0}
        for word in words:
            seq.extend(glyphs(word))
            cuts.add(len(seq))
        return seq, cuts

    seq, left = boundaries(a)
    other, right = boundaries(b)
    if seq != other:
        return None
    shared = sorted(left & right)
    changes = []
    for start, end in zip(shared, shared[1:]):
        x = [i for i in left if start < i < end]
        y = [i for i in right if start < i < end]
        if len(x)+len(y) == 1:
            changes.append(("merge" if x else "split", seq[(x or y)[0]-1], seq[end-1]))
        elif x or y:
            changes.append(("complex", "", ""))
    return changes


def fixture(mutation):
    boot.fixture(mutation)
    a = ("chom", "in")
    b = ("cho", "m", "in") if mutation != "boundary" else a
    if (chunks(a, b) != [("split", "o", "m")] or chunks(b, a) != [("merge", "o", "m")]
            or chunks(a, a) or chunks(a, ("other",)) is not None
            or chunks(a, ("ch", "o", "m", "in")) != [("complex", "", "")]):
        raise ValueError("boundary fixture failed")
    inside = (1, 0, 2)
    outside = (1, .01, 2)
    ok = [inside, inside]
    bad = [inside, inside if mutation == "decision" else outside]
    if (outcome(dict(agree=ok, differ=ok)) != "reader-independent"
            or outcome(dict(agree=ok, differ=bad)) != "spacing-dependent"
            or outcome(dict(agree=bad, differ=ok)) != "mixed"):
        raise ValueError("decision fixture failed")


def boundaries(groups, raw):
    table("Differing lines by reading pair", "Section From To Total Exact Changed Split Merge Complex")
    endings = Counter()
    for sec, group in groups.items():
        for i, j in combinations(range(3), 2):
            a, b = NAMES[i], NAMES[j]
            stats = Counter()
            for key in sorted(group["differ"]):
                edits = chunks(raw[i][key], raw[j][key])
                if edits is None:
                    continue
                stats["exact"] += 1
                stats["changed"] += bool(edits)
                for event, start, end in edits:
                    stats[event] += 1
                    if event != "complex":
                        endings[sec, a, b, event, "internal", start] += 1
                        endings[sec, a, b, event, "last", end] += 1
            row(sec, a, b, len(group["differ"]), *(stats[k] for k in ("exact", "changed", "split", "merge", "complex")))
    table("Final glyphs of split parts", "Section From To Event End Glyph Count")
    for k, count in sorted(endings.items(), key=lambda kv: (*kv[0][:-1], -kv[1], kv[0][-1])):
        row(*k, count)


def measure(sections, groups, splits, raw, mutation):
    table("Paired page estimates", "Section Class Pages Reading Lines Words R Low High")
    contrasts = {}
    for sec in "AB":
        contrasts[sec] = {}
        with common(splits[sec]):
            for kind, keys in groups[sec].items():
                index, weights = boot.design(p for p, _ in keys)
                estimates = []
                for name in NAMES:
                    data = sections[sec, kind, name]
                    values = boot.sample(G, data, index, weights, prev.SEEDS)
                    estimates.append(values)
                    lengths = [len(line) for u in data for line in u["lines"]]
                    row(sec, kind, len(index), name, len(lengths), sum(lengths),
                        *(f"{v:.6f}" for v in boot.interval(values)))
                    sys.stdout.flush()
                contrasts[sec][kind] = [boot.interval(v-estimates[0]) for v in estimates[1:]]
    table("Paired differences", "Section Class Difference R Low High")
    for sec, section in contrasts.items():
        for kind, diffs in section.items():
            for name, values in zip(NAMES[1:], diffs):
                row(sec, kind, name+"−ZL", *(f"{v:+.6f}" for v in values))
    print(f"\nExploratory decision in A — {outcome(contrasts['A'])}.")
    boundaries(groups, raw)


def main(dl, args):
    prev.mx.setup(sys.argv[1], str(dl))
    if not G.PAGE:
        raise ValueError("T369 must shuffle by page")
    fixture(args.mutate)
    align.fixture(args.mutate)
    print("# T709 · Exploratory word-count comparison")
    reference()
    with TemporaryDirectory(dir=ROOT) as folder:
        tmp = Path(folder)
        inputs = paths(dl, tmp)
        splits = controls(inputs, tmp, args.mutate)
        tags, raw, language = loads(inputs, dl)
        sections, groups = select(inputs, tags, language, tmp)
    if args.controls:
        return
    measure(sections, groups, splits, raw, args.mutate)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--controls", action="store_true")
    parser.add_argument("--mutate", choices=("weights", "position", "boundary", "decision", "prior"))
    main(Path(sys.argv[4]), parser.parse_args(ARGS))
