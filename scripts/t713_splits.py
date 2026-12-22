"""Compare the same pages before and after reversing exact GC splits."""
import argparse
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from itertools import accumulate
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t709_spaces as prev
from t709_spaces import boot, row, table

ROOT = Path(__file__).resolve().parents[1] / "results/t713"


def flatten(words):
    return tuple(g for word in words for g in word), set(accumulate(map(len, words), initial=0))


def events(a, b):
    changes = prev.chunks(a, b)
    if not changes:
        return []
    seq, left = flatten(map_words(a))
    other, right = flatten(map_words(b))
    if seq != other:
        raise ValueError("nonidentical sequences")
    common = sorted(left & right)
    found = []
    for start, end in zip(common, common[1:]):
        l = [i for i in left if start < i < end]
        r = [i for i in right if start < i < end]
        if not l and len(r) == 1:
            cut = r[0]
            found.append((cut, seq[start:cut], seq[cut:end]))
    if [(x[-1], y[-1]) for _, x, y in found] != [(x, y) for kind, x, y in changes if kind == "split"]:
        raise ValueError("T709 split locations differ")
    return found


def map_words(text):
    return [tuple(prev.glyphs(w)) for w in text]


def edit(line, cuts, insert):
    seq, before = flatten(line)
    if (before & cuts if insert else cuts-before):
        raise ValueError("scoring-stream split unavailable")
    new = sorted(before ^ cuts)
    changed = [seq[l:r] for l, r in zip(new, new[1:])]
    after, boundaries = flatten(changed)
    if seq != after or before ^ boundaries != cuts:
        raise ValueError("non-target boundaries changed")
    return changed


def alter(data, keys, targets, native, split, insert):
    iterator = iter(keys)
    result, used, mismatch = [], set(), 0
    for group in data:
        updated = []
        for line in group["lines"]:
            key, count = next(iterator)
            if key[0] != group["page"] or count != len(line):
                raise ValueError("reader line order changed")
            if key not in targets:
                updated.append(line)
                continue
            used.add(key)
            expected = map_words(native[key])
            if flatten(expected)[0] != flatten(line)[0]:
                raise ValueError(f"glyph sequence differs at {key}")
            mismatch += int(line != expected)
            cuts = {i for i, _, _ in targets[key]}
            new = edit(line, cuts, insert)
            if (edit(new, cuts, not insert) != line or any(w not in split[0] for w in new)
                    or len(new)-len(line) != (1 if insert else -1)*len(cuts)):
                raise ValueError(f"round trip or category coverage failed at {key}")
            updated.append(new)
        result.append(dict(group, lines=updated))
    if next(iterator, None) is not None or used != set(targets):
        raise ValueError("unmatched split line")
    return result, mismatch


def interaction(gc_diff, zl_diff, gc_agree, zl_agree):
    return (gc_diff-zl_diff)-(gc_agree-zl_agree)


def decision(effect, residual):
    if effect[1] <= 0 <= effect[2]:
        return "no interaction"
    if residual[1] <= 0 <= residual[2]:
        return "spacing alone"
    return "spacing and more" if residual[1] > 0 else "mixed"


def fixture(mutation):
    prev.fixture("")
    if mutation == "tables":
        verify(b"data", b"changed")
    joint = ({"b": 0, "a": 1, "c": 2}, np.array([[1, 1, 1], [1, 2, 0]]))
    if project({"a": 0, "b": 1}, joint)[1].tolist() != ([1, 2] if mutation == "pages" else [2, 1]):
        raise ValueError("projected pages failed")
    a = ("choy", "m", "in", "abc")
    b = ("cho", "y", "min", "a", "b", "c")
    changed = events(a, b)
    if (changed != [(2, ("ch", "o"), ("y",))] or events(a, ("other",))):
        raise ValueError("aligned split fixture failed")
    z, g = map_words(a), map_words(b)
    if (edit(g, {1 if mutation == "cut" else 2}, False) != map_words(("choy", *b[2:]))
            or edit(z, {2}, True) != map_words(("cho", "y", *a[1:]))):
        raise ValueError("edit fixture failed")
    arrays = [np.array(v) for v in ([4, 9], [2, 1], [3, 6], [2, 2])]
    if mutation == "pair":
        arrays[1] = arrays[1][::-1]
    if not np.array_equal(interaction(*arrays), [1, 4]):
        raise ValueError("interaction fixture failed")
    pos, neg, touch = (2, 1, 3), (-2, -3, -1), (1, .1 if mutation == "zero" else 0, 2)
    if [decision(x, y) for x, y in [(touch, pos), (neg, touch), (pos, pos), (pos, neg)]] != [
            "no interaction", "spacing alone", "spacing and more", "mixed"]:
        raise ValueError("interval decision failed")


def project(index, joint):
    pages, weights = joint
    return weights[:, [pages[p] for p in index]]


def collect(sections, groups, splits, raw, designs):
    """Reproduce all T709 draws and evaluate both classes on the common page design."""
    sample = boot.sample
    saved = {}
    lookup = {id(data): k for k, data in sections.items()}

    def capture(G, units, index, weights, seeds):
        sec, kind, name = lookup[id(units)]
        if name == "IT2a":
            return sample(G, units, index, weights, seeds)
        joint = project(index, designs[sec])
        if np.any(joint.sum(axis=1) == 0):
            raise ValueError("empty group in page draw")
        if np.array_equal(joint, weights):
            base = values = sample(G, units, index, weights, seeds)
        else:
            combined = sample(G, units, index, np.vstack((weights, joint[1:])), seeds)
            base = combined[:len(weights)]
            values = np.r_[base[0], combined[len(weights):]]
        saved[sec, kind, name] = values
        return base

    with patch.object(boot, "sample", capture):
        prev.measure(sections, groups, splits, raw, None)
    return saved


def verify(got, expected):
    if got != expected:
        raise ValueError("T709 tables failed to reproduce")


def baseline(dl):
    prev.prev.mx.setup(sys.argv[1], str(dl))
    prev.align.fixture("")
    if not prev.G.PAGE:
        raise ValueError("missing page null")
    output = StringIO()
    with redirect_stdout(output):
        print("# T709 · Exploratory word-count comparison")
        prev.reference()
        with TemporaryDirectory(dir=ROOT) as folder:
            tmp = Path(folder)
            inputs = prev.paths(dl, tmp)
            splits = prev.controls(inputs, tmp, None)
            tags, raw, language = prev.loads(inputs, dl)
            sections, groups = prev.select(inputs, tags, language, tmp)
            keys = {}
            for j in (0, 2):
                counts = [v for line in inputs[j].read_text().splitlines()
                          if (v := prev.prev.count(line)) and v[1]]
                for sec in "AB":
                    keys[sec, j] = [(k, n) for k, n in counts if k in groups[sec]["differ"]]
        designs = {s: boot.design(p for p, _ in group["agree"] | group["differ"])
                   for s, group in groups.items()}
        saved = collect(sections, groups, splits, raw, designs)
    verify(output.getvalue().encode(), (prev.ROOT / "tables.md").read_bytes())
    print("# T713 · Exploratory interaction and GC splits\n")
    print("All T709 tables reproduced byte for byte.", flush=True)
    return sections, groups, splits, raw, keys, designs, saved


def category(word, split):
    ending = split[0][word][1]
    if not ending:
        return "EMPTY"
    return "".join(ending) if ending in split[2] else "OTHER"


def report(sections, groups, splits, raw, keys, designs, saved):
    edits, final, labels = {}, Counter(), Counter()
    table("Boundary audit", "Section Pages Agree Differ Empty-draw Lines Splits ZL-different GC-different")
    for sec, group in groups.items():
        split = splits[sec]
        targets = {k: v for k in sorted(group["differ"]) if (v := events(raw[0][k], raw[2][k]))}
        count = sum(map(len, targets.values()))
        if count != {"A": 192, "B": 693}[sec]:
            raise ValueError("T709 split count mismatch")
        for line in targets.values():
            for _, x, y in line:
                for part, w in (("first", x), ("second", y)):
                    final[sec, part, w[-1]] += 1
                    labels[sec, part, category(w, split)] += 1
        different = []
        for i in (0, 2):
            name = prev.NAMES[i]
            changed, mismatch = alter(sections[sec, "differ", name], keys[sec, i], targets,
                                      raw[i], split, i == 0)
            edits[sec, name] = changed
            different.append(mismatch)
        counts = [len({p for p, _ in group[k]}) for k in ("agree", "differ")]
        row(sec, len(designs[sec][0]), *counts, 0, len(targets), count, *different)
        sys.stdout.flush()
    table("Common page draws", "Section Comparison Estimate Low High")
    for sec, (index, weights) in designs.items():
        with prev.common(splits[sec]):
            new_z, new_g = [boot.sample(prev.G, edits[sec, name], index, weights, prev.prev.SEEDS)
                            for name in ("ZL", "GC2a")]
        za, ga, zd, gd = [saved[sec, kind, name] for kind in ("agree", "differ") for name in ("ZL", "GC2a")]
        effect = interaction(gd, zd, ga, za)
        for label, draws in (("Agree ZL", za), ("Agree GC", ga), ("Agree GC−ZL", ga-za),
                             ("Differ ZL", zd), ("Differ GC", gd), ("Differ GC−ZL", gd-zd),
                             ("Interaction", effect), ("Joined GC", new_g), ("Joined GC−ZL", new_g-zd),
                             ("Change in GC", new_g-gd), ("Split ZL", new_z), ("GC−split ZL", gd-new_z),
                             ("Change in ZL", new_z-zd)):
            row(sec, label, *(f"{v:+.6f}" for v in boot.interval(draws)))
        if sec == "A":
            verdict = decision(boot.interval(effect), boot.interval(new_g-zd))
        sys.stdout.flush()
    print(f"\nExploratory decision in A — {verdict}.")
    for title, data in (("Final glyphs", final), ("T709 ending categories", labels)):
        table(title, "Section Part Ending Count")
        for label, count in sorted(data.items(), key=lambda z: (*z[0][:2], -z[1], z[0][2])):
            row(*label, count)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mutate", choices=("cut", "pair", "zero", "pages", "tables"))
    args = parser.parse_args(prev.ARGS)
    fixture(args.mutate)
    report(*baseline(Path(sys.argv[4])))
