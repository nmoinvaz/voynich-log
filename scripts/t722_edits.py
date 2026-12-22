"""Restore selected boundary differences between successive shared cuts."""
from collections import Counter

from t713_splits import flatten

KINDS = ("merge", "shift", "complex")


def classify(nz, ng):
    if (nz, ng) == (1, 1):
        return None
    if (nz, ng) == (1, 2):
        raise ValueError("unrejoined split")
    if (nz, ng) == (2, 1):
        return "merge"
    return "shift" if nz == ng else "complex"


def spans(zl, gc):
    glyphs, z = flatten(zl)
    stream, g = flatten(gc)
    if stream != glyphs:
        raise ValueError("different glyphs")
    shared = sorted(z & g)
    for a, b in zip(shared, shared[1:]):
        left = {p for p in z if a < p < b}
        right = {p for p in g if a < p < b}
        kind = classify(1+len(left), 1+len(right))
        if kind:
            yield kind, left, right


def restore(zl, gc, kinds):
    glyphs, cuts = flatten(gc)
    counts = Counter()
    for kind, left, right in spans(zl, gc):
        if kind in kinds:
            cuts.difference_update(right)
            cuts.update(left)
            counts[kind] += 1
    boundaries = sorted(cuts)
    result = [glyphs[a:b] for a, b in zip(boundaries, boundaries[1:])]
    if flatten(result) != (glyphs, cuts) or set(kinds) == set(KINDS) and result != zl:
        raise ValueError("incorrect boundaries")
    return result, counts


def edit(zl, gc, kinds, vocabulary):
    by_line = []
    edited = []
    source = iter((u["page"], line) for u in zl for line in u["lines"])
    for group in gc:
        updated = []
        for gc_line in group["lines"]:
            page, zl_line = next(source)
            line, events = restore(zl_line, gc_line, kinds)
            if page != group["page"] or any(w not in vocabulary for w in line):
                raise ValueError("page or word coverage mismatch")
            by_line.append((page, events))
            updated.append(line)
        edited.append(dict(group, lines=updated))
    if next(source, None) is not None:
        raise ValueError("missing GC lines")
    return edited, by_line


def fixture(mutation):
    # Merge, shift, complex regrouping, merge, unchanged. The first glyph is atomic.
    def words(*groups):
        return [tuple(s) for s in groups]

    zl = words(["ch"], "y", "ab", "c", "def", "g", "h", "i")
    gc = words(["ch", "y"], "a", "bc", "d", "e", "f", "gh", "i")
    targets = {
        "merge": words(["ch"], "y", "a", "bc", "d", "e", "f", "g", "h", "i"),
        "shift": words(["ch", "y"], "ab", "c", "d", "e", "f", "gh", "i"),
        "complex": words(["ch", "y"], "a", "bc", "def", "gh", "i"),
    }
    for kind, expected in targets.items():
        restored, events = restore(zl, gc, () if mutation == "omit" else (kind,))
        if restored != expected or events != Counter({kind: 2 if kind == "merge" else 1}):
            raise ValueError("wrong single-class restoration")
    if mutation == "glyph":
        gc[-1] = ("o",)
    if restore(zl, gc, KINDS) != (zl, Counter(merge=2, shift=1, complex=1)):
        raise ValueError("all classes failed")
    if classify(3, 3) != "shift" or classify(3, 2) != "complex" or classify(3, 1) != "complex":
        raise ValueError("multiword class failed")
    try:
        restore(words("ab"), words("a", "b") if mutation != "missed" else words("ab"), KINDS)
    except ValueError as error:
        if str(error) != "unrejoined split":
            raise
    else:
        raise ValueError("missed split accepted")
