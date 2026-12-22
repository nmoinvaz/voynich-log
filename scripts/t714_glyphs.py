"""Explore the GC minus ZL residual by glyph agreement within T713 count groups."""
import argparse
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t713_splits as prior
from t713_splits import boot, prev, row, table
import t714_finals as endings

ROOT = Path(__file__).resolve().parents[1] / "results/t714"


def decision(equal, differ):
    if differ[1] > 0 and equal[1] <= 0 <= equal[2]:
        return "glyph-driven"
    if equal[1] > 0 and differ[1] <= 0 <= differ[2]:
        return "spacing-driven"
    return "mixed"


def classify(zl, gc):
    if not zl or not gc or not all(zl) or not all(gc):
        return "unreadable"
    if prior.flatten(prior.map_words(zl))[0] == prior.flatten(prior.map_words(gc))[0]:
        return "identical"
    return "different"


def project(data, keys, selected):
    """Subset by locus without reordering words or borrowing lines from other pages."""
    iterator = iter(keys)
    units, used = [], set()
    for group in data:
        kept = []
        for line in group["lines"]:
            k = next(iterator)
            if k[0] != group["page"]:
                raise ValueError("page mismatch")
            if k in selected:
                kept.append(line)
                used.add(k)
        if kept:
            units.append(dict(group, lines=kept))
    if next(iterator, None) is not None or used != selected.intersection(keys):
        raise ValueError("group membership mismatch")
    return units


def fixture(mutation):
    prior.fixture("")
    endings.fixture(mutation)
    if mutation == "tables":
        prior.verify(b"prior", b"partial")
    a, b, c = ("chom",), ("cho", "m"), ("cho", "y")
    if (classify(a, b if mutation != "glyph" else c) != "identical"
            or classify(a, c) != "different" or classify(b, ("cho", None)) != "unreadable"):
        raise ValueError("glyph grouping failed")
    ids = [("p", 1), ("p", 2)]
    data = [dict(page="p", lines=[a, b])]
    check = project(data, ids[::-1] if mutation == "order" else ids, {("p", 2)})
    if check != [dict(page="p", lines=[b])]:
        raise ValueError("line membership failed")
    touch = (-1, -2, -.1 if mutation == "zero" else 0)
    pos = (1, .1, 2)
    if (decision(touch, pos) != "glyph-driven" or decision(pos, touch) != "spacing-driven"
            or decision(pos, pos) != "mixed" or decision(touch, touch) != "mixed"):
        raise ValueError("classification boundary failed")


def baseline(dl):
    output = StringIO()
    with redirect_stdout(output), patch.object(prior, "ROOT", ROOT):
        data = prior.baseline(dl)
        prior.report(*data)
    prior.verify(output.getvalue().encode(), (prior.ROOT / "tables.md").read_bytes())
    sections, groups, splits, raw, old_keys, designs, _ = data
    keys = {}
    with TemporaryDirectory(dir=ROOT) as folder:
        paths = prev.paths(dl, Path(folder))
        for i in (0, 2):
            counts = [v for line in paths[i].read_text().splitlines()
                      if (v := prev.prev.count(line)) and v[1]]
            for sec, group in groups.items():
                for kind, selected in group.items():
                    ids = [(k, n) for k, n in counts if k in selected]
                    if kind == "differ" and ids != old_keys[sec, i]:
                        raise ValueError("T713 locus order differs")
                    d = sections[sec, kind, prev.NAMES[i]]
                    if [(k[0], n) for k, n in ids] != [(u["page"], len(w)) for u in d for w in u["lines"]]:
                        raise ValueError("T709 reader inventory differs")
                    keys[sec, kind, i] = [k for k, n in ids]
    for sec, group in groups.items():
        targets = {k: v for k in sorted(group["differ"]) if (v := prior.events(raw[0][k], raw[2][k]))}
        gc = sec, "differ", "GC2a"
        sections[gc], mismatch = prior.alter(sections[gc], old_keys[sec, 2], targets, raw[2], splits[sec], False)
        if mismatch:
            raise ValueError("T713 boundary stream changed")
    return sections, groups, splits, raw, keys, designs


def ending_audit(sets, raw):
    table("ZL word-final alignment", "Section Counts Lines Ends Same Changed Nonfinal Deleted Ambiguous")
    changes = Counter()
    for (sec, kind), group in sets.items():
        stats = Counter()
        ends = 0
        for k in sorted(group["different"]):
            x, a = prior.flatten(prior.map_words(raw[0][k]))
            y, b = prior.flatten(prior.map_words(raw[2][k]))
            found, edits = endings.finals(x, y, a-{0}, b-{0})
            stats.update(found)
            ends += len(a)-1
            for (zl, gc), n in edits.items():
                changes[sec, kind, zl, gc] += n
        if sum(stats.values()) != ends:
            raise ValueError("missing ending")
        row(sec, kind, len(group["different"]), ends, *(stats[name] for name in
            ("same", "changed", "other", "deleted", "ambiguous")))
    table("Changed final glyphs", "Section Counts ZL GC Pairs")
    for identity, n in sorted(changes.items(), key=lambda item: (*item[0][:2], -item[1], *item[0][2:])):
        row(*identity, n)


def estimate(sec, kind, selected, sections, keys, design, split):
    index, weights = design
    values, sizes = [], []
    with prev.common(split):
        for i in (0, 2):
            data = project(sections[sec, kind, prev.NAMES[i]], keys[sec, kind, i], selected)
            active = {u["page"] for u in data}
            if np.any(weights[:, [index[p] for p in sorted(active)]].sum(axis=1) == 0):
                raise ValueError("empty bootstrap sample")
            sizes.extend((sum(len(u["lines"]) for u in data), len(active)))
            values.append(boot.sample(prev.G, data, index, weights, prev.prev.SEEDS))
    return sizes, values[0], values[1]


def fmt(values):
    return [f"{x:+.6f}" for x in boot.interval(values)]


def measure(sections, groups, splits, raw, keys, designs):
    print("# T714 · Ending-link residual by glyph agreement")
    print("\nT709 and T713 tables reproduced byte for byte. All draws use the original T713 page weights.")
    sets = {}
    table("Group inventory", "Section Counts Lines Identical Other Readable-different Unreadable")
    for sec in "BA":
        for kind in ("differ", "agree"):
            selected = groups[sec][kind]
            groups_by_glyph = {k: classify(raw[0][k], raw[2][k]) for k in selected}
            parts = {label: {k for k, item in groups_by_glyph.items() if item == label}
                     for label in ("identical", "different", "unreadable")}
            parts["other"] = parts["different"] | parts["unreadable"]
            if kind == "differ" and len(parts["identical"]) != {"A": 367, "B": 719}[sec]:
                raise ValueError("T709 exact sample changed")
            row(sec, kind, len(selected), *(len(parts[n]) for n in ("identical", "other", "different", "unreadable")))
            sets[sec, kind] = parts
    table("Within-group ratios", "Section Counts Group ZL-lines ZL-pages GC-lines GC-pages ZL Low High GC Low High")
    contrasts = {}
    for (sec, kind), part in sets.items():
        for label in ("identical", "other", "different"):
            sizes, zl, gc = estimate(sec, kind, part[label], sections, keys, designs[sec], splits[sec])
            contrasts[sec, kind, label] = gc-zl
            row(sec, kind, label, *sizes, *fmt(zl), *fmt(gc))
            sys.stdout.flush()
    table("Paired GC minus ZL", "Section Counts Group Difference Low High")
    for sec, kind in sets:
        a, b, c = [contrasts[sec, kind, label] for label in ("identical", "other", "different")]
        for label, values in (("identical", a), ("other", b), ("other−identical", b-a),
                              ("different", c), ("different−identical", c-a)):
            row(sec, kind, label, *fmt(values))
    result = decision(*(boot.interval(contrasts["B", "differ", label]) for label in ("identical", "other")))
    print(f"\nExploratory decision in B — {result}.")
    ending_audit(sets, raw)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mutate", choices=("tie", "end", "tables", "glyph", "order", "zero"))
    args = parser.parse_args(prev.ARGS)
    fixture(args.mutate)
    measure(*baseline(Path(sys.argv[4])))
