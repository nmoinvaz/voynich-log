"""Exploratory: the Voynich counts with one unstated step changed at a time.
Usage: t1275_toggles.py"""
import re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1275_recount as r


def counts(paras, classes, fixed_ends=True):
    coded = r.code(paras, classes)
    syms = classes + ["other"]
    if not fixed_ends:  # keep only the first line of a paragraph in place
        r.blind = lambda ps: [p[:1] + tuple(sorted(p[1:])) for p in ps]
        r.paragraph = paragraph_tail
    refs, means = {}, {}
    for a in syms:
        for b in syms:
            if a != b:
                ref, mean = r.reference(r.blind(coded), (a, b))
                if mean >= 5 - 1e-9:
                    refs[a, b] = ref
    s = r.summary(r.score(coded, list(refs)))
    return f"eligible {s['eligible']}, excess {s['excess']}"


def paragraph_tail(q):
    """Every order of the lines after the first."""
    left = (q[1:].count(0), q[1:].count(1), q[1:].count(2))
    out = {}
    for end in range(3):
        if left[end]:
            rest = left[:end] + (left[end] - 1,) + left[end + 1:]
            for k, n in r.suffix(q[0], rest, end).items():
                out[k] = out.get(k, 0) + n * left[end]
    return out or {0: 1}


def main():
    text = {n: r.rows(n) for n in r.READINGS}
    raw = {n: r.paragraphs(v, "A") + r.paragraphs(v, "B") for n, v in text.items()}
    for n in r.READINGS:
        common = r.commonest(raw[n])
        if not n.startswith("GC"):
            print(n, "reviewed", counts(raw[n], r.CLASSES))
        else:
            print(n, "own eligibility list", counts(raw[n], r.CLASSES))
        print(n, "commonest line openings", " ".join(common), counts(raw[n], common))
    keep = r.blind, r.paragraph
    for n in r.READINGS:
        print(n, "only the first line fixed", counts(raw[n], r.CLASSES, fixed_ends=False))
        r.blind, r.paragraph = keep


main()
