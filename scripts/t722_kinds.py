"""Compare remaining boundary classes on the fixed identical-glyph lines."""
import argparse
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t714_glyphs as old
from t714_glyphs import boot, prev, prior, row, table
import t722_edits as edits
from t722_edits import KINDS

ROOT = Path(__file__).resolve().parents[1] / "results/t722"


def decide(intervals):
    for kind in KINDS:
        _, low, high = intervals[kind]
        if low <= 0 <= high and all(intervals[k][1] > 0 for k in KINDS if k != kind):
            return kind
    return "shared or unresolved"


def exact(difference):
    if np.any(difference != 0):
        raise ValueError("nonzero control draw")


def fixture(mutation):
    old.fixture("")
    check_gap("B", 0, {("f34r", 5): ({24 if mutation == "gap" else 23}, set())})
    edits.fixture(mutation)
    exact(np.array([0., 0., 1e-20 if mutation == "draw" else 0.]))
    touch, above, below = (1, 0, 2), (1, .1, 2), (-1, -2, -.1)
    if mutation == "edge":
        touch = above
    for kind in KINDS:
        example = dict.fromkeys(KINDS, above)
        example[kind] = touch
        if decide(example) != kind:
            raise ValueError("zero endpoint excluded")
    for zero, other in ((above, above), (touch, touch), (touch, below)):
        if decide(dict(merge=zero, shift=other, complex=above)) != "shared or unresolved":
            raise ValueError("false class assignment")


def audit(sec, i, ids, selected, original, raw):
    lines = [line for u in original for line in u["lines"]]
    if len(lines) != len(ids) or len(ids) != len(selected) or set(ids) != selected:
        raise ValueError("sample membership differs")
    differences = {}
    for k, line in zip(ids, lines):
        native = prior.map_words(raw[i][k])
        if native != line:
            x, a = prior.flatten(native)
            y, b = prior.flatten(line)
            if x != y:
                raise ValueError("glyphs changed during scoring")
            differences[k] = a-b, b-a
    check_gap(sec, i, differences)


def check_gap(sec, i, differences):
    expected = {("f34r", 5): ({23}, set())} if (sec, i) == ("B", 0) else {}
    if differences != expected:
        raise ValueError("unexpected drawing gap")


def load(dl, tmp):
    # Use the original loaders without calling any prior measurement routines.
    prev.prev.mx.setup(sys.argv[1], str(dl))
    if not prev.G.PAGE:
        raise ValueError("missing page null")
    inputs = prev.paths(dl, tmp)
    full = [prev.units(p) for p in inputs]
    tags, raw, language = prev.loads(inputs, dl)
    with redirect_stdout(StringIO()):
        sections, groups = prev.select(inputs, tags, language, tmp)
    data, native = {}, {}
    for sec in "BA":
        split = prev.Q.symbols([u for d in full for u in d[sec]])
        group = groups[sec]
        design = boot.design(p for p, _ in group["differ"] | group["agree"])
        selected = {k for k in group["differ"] if old.classify(raw[0][k], raw[2][k]) == "identical"}
        if len(selected) != {"A": 367, "B": 719}[sec]:
            raise ValueError("sample size differs")
        targets = {k: e for k in sorted(selected) if (e := prior.events(raw[0][k], raw[2][k]))}
        if sum(map(len, targets.values())) != {"A": 192, "B": 693}[sec]:
            raise ValueError("split count differs")
        native[sec] = Counter()
        for key in sorted(selected):
            z, g = (prior.map_words(raw[i][key]) for i in (0, 2))
            rejoined = prior.edit(g, {cut for cut, _, _ in targets.get(key, [])}, False)
            native[sec].update(kind for kind, _, _ in edits.spans(z, rejoined))
        readings, order = [], []
        for i in (0, 2):
            counts = [v for line in inputs[i].read_text().splitlines()
                      if (v := prev.prev.count(line)) and v[1] and v[0] in group["differ"]]
            keys = [k for k, _ in counts]
            units = sections[sec, "differ", prev.NAMES[i]]
            ids = [k for k in keys if k in selected]
            original = old.project(units, keys, selected)
            audit(sec, i, ids, selected, original, raw)
            if i == 2:
                units, mismatches = prior.alter(units, counts, targets, raw[i], split, False)
                if mismatches:
                    raise ValueError("boundary stream disagrees")
            readings.append(old.project(units, keys, selected))
            order.append(ids)
        if order[0] != order[1]:
            raise ValueError("reader order differs")
        data[sec] = (*readings, design, split)
    return data, native


def sample(units, design, split):
    with prev.common(split):
        return boot.sample(prev.G, units, *design, prev.prev.SEEDS)


def zero(data):
    print("# T722 · Full boundary restoration")
    table("Zero control", "Section Lines Pages Draws Nonzero Unit-difference Max-absolute-draw")
    checks = {}
    for sec, (zl, gc, design, split) in data.items():
        full, counts = edits.edit(zl, gc, KINDS, split[0])
        reference = sample(zl, design, split)
        difference = sample(full, design, split)-reference
        if len(difference) != 2001:
            raise ValueError("missing paired draws")
        exact(difference)
        row(sec, len(counts), len({p for p, _ in counts}), len(difference)-1,
            np.count_nonzero(difference[1:]), f"{difference[0]:g}", f"{np.max(np.abs(difference[1:])):g}")
        checks[sec] = reference, counts, difference
    return checks


def inventory(controls, native):
    table("Boundary events", "Section Kind Native Effective Lines Pages")
    overlap = {}
    for sec, (_, by_line, _) in controls.items():
        # At f34r.5 the native gap turns one effective shift into a merge.
        for kind in KINDS:
            n = sum(events[kind] for _, events in by_line)
            delta = {"merge": 1, "shift": -1, "complex": 0}[kind] if sec == "B" else 0
            if native[sec][kind] != n + delta:
                raise ValueError("native event counts disagree")
            pages = [page for page, events in by_line if events[kind]]
            row(sec, kind, native[sec][kind], n, len(pages), len(set(pages)))
        overlap[sec] = Counter("+".join(k for k in KINDS if events[k]) or "none" for _, events in by_line)
    table("Effective classes per line", "Class B A")
    for combination in sorted(set(overlap["A"]) | set(overlap["B"])):
        row(combination, overlap["B"][combination], overlap["A"][combination])


def describe(data, native):
    table("Complex spans by word count", "Section ZL GC Events Lines Pages")
    for sec, (zl, gc, _, _) in data.items():
        observed = Counter()
        loci, pages = {}, {}
        pairs = [(u["page"], line) for u in gc for line in u["lines"]]
        for i, z in enumerate(line for u in zl for line in u["lines"]):
            page, g = pairs[i]
            for kind, left, right in edits.spans(z, g):
                if kind != "complex":
                    continue
                counts = len(left)+1, len(right)+1
                observed[counts] += 1
                loci.setdefault(counts, set()).add(i)
                pages.setdefault(counts, set()).add(page)
        if sum(observed.values()) != native[sec]["complex"]:
            raise ValueError("complex spans missing")
        for counts, n in sorted(observed.items(), key=lambda item: (-item[1], item[0])):
            row(sec, *counts, n, len(loci[counts]), len(pages[counts]))


def baseline(sec, ref, original):
    rows = (ROOT.parent / "t714/tables.md").read_text().splitlines()
    key = (sec, "differ", "identical")
    found = [tuple(s.strip() for s in line.split("|")[1:-1]) for line in rows
             if line.startswith("| " + " | ".join(key) + " |")]
    if (len(found) != 2 or found[0][-6:] != tuple(old.fmt(ref)+old.fmt(original))
            or found[1][-3:] != tuple(old.fmt(original-ref))):
        raise ValueError("original T714 estimates differ")


def report(data, controls, native):
    originals = {}
    for sec, (_, gc, design, split) in data.items():
        originals[sec] = sample(gc, design, split)
        baseline(sec, controls[sec][0], originals[sec])
    print("# T722 · Restoring one kind of boundary at a time")
    print("\nThe exact zero control and the T714 identical-glyph estimates reproduced.")
    inventory(controls, native)
    table("Paired differences", "Section Restored GC−ZL Low High Change Low High")
    results = {}
    for sec, (zl, gc, design, split) in data.items():
        reference, by_line, full_difference = controls[sec]
        original = originals[sec]
        row(sec, "none", *old.fmt(original-reference), *old.fmt(original-original))
        intervals = {}
        for kind in KINDS:
            edited, actual = edits.edit(zl, gc, (kind,), split[0])
            if ([(p, c[kind]) for p, c in actual] != [(p, c[kind]) for p, c in by_line]
                    or any(set(c)-{kind} for _, c in actual)):
                raise ValueError("intervention event inventory differs")
            values = sample(edited, design, split)
            intervals[kind] = boot.interval(values-reference)
            row(sec, kind, *old.fmt(values-reference), *old.fmt(values-original))
        results[sec] = intervals
        row(sec, "all", *old.fmt(full_difference), *old.fmt(full_difference+reference-original))
    print(f"\nExploratory decision in B — {decide(results['B'])}.")


def main(dl, args):
    fixture(args.mutate)
    with TemporaryDirectory(dir=ROOT) as folder:
        data, native = load(dl, Path(folder))
    if args.describe:
        print("# T722 · Descriptive inventory")
        describe(data, native)
        return
    if args.control:
        zero(data)
        return
    buffer = StringIO()
    with redirect_stdout(buffer):
        controls = zero(data)
    if buffer.getvalue().encode() != (ROOT / "control.md").read_bytes():
        raise ValueError("zero control changed")
    report(data, controls, native)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--control", action="store_true")
    mode.add_argument("--describe", action="store_true")
    parser.add_argument("--mutate", choices=("edge", "draw", "glyph", "omit", "missed", "gap"))
    main(Path(sys.argv[4]), parser.parse_args(prev.ARGS))
