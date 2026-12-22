"""Compare line-opening word lengths after selective deletion and line filtering."""
import argparse
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from math import isclose
from pathlib import Path
from statistics import fmean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t667_length as prior
import t687_slope as interior
from t667_length import old, row, table

lines = old.lines
REF = Path(__file__).resolve().parents[1] / "results/t667/tables.md"
VARIANTS = ("i", "ii", "iii", "iv", "v")


def annotate(blocks):
    """Reconstruct paragraph role and opener alongside the earlier inventory."""
    for page, block, vocab in blocks:
        roles = [lines.boundary(block, i, vocab) for i in range(len(block))]
        for i, (s, words, *marks) in enumerate(block[:-1]):
            start, split = roles[i]
            if split:
                words = words[1:]
            after = block[i+1][1]
            if (not words or not words[-1] or any(roles[i+1]) or not after or not after[0]
                    or (marks[-1] if marks else s.endswith(lines.MARKS))):
                continue
            sizes = tuple(len(lines.glyphs(w)) for w in words if w)
            if len(sizes) >= 4:
                record = page, sizes, bool(words[0]), words[-1].endswith("m")
                yield record, start, tuple(lines.glyphs(w)[0] for w in words if w)


def adjust(records, variant, mutation=""):
    kept, lost = [], []
    for (page, lengths, readable, _), start, initial in records:
        if not readable:
            continue
        if ((variant in ("ii", "v") and start and mutation != "start")
                or (variant == "iv" and initial[0] in ("y", "q" if mutation == "glyph" else "t"))):
            lost.append(lengths[0])
            continue
        if variant in ("iii", "v"):
            lengths = tuple(n - int(g in ("y", "t") and (i == 0 or mutation != "internal"))
                            for i, (n, g) in enumerate(zip(lengths, initial, strict=True))
                            if n > 1 or mutation != "slot")
        kept.append((page, lengths))
    return kept, lost


def decision(zl):
    both = {v: all(pair) for v, pair in zl.items()}
    forms = both["iii"] or both["iv"]
    if forms and not both["ii"]:
        return "line-start forms"
    if both["ii"] and not forms:
        return "display lines"
    if not any(any(pair) for pair in zl.values()):
        return "in itself"
    return "mixed"


def summarize(sample, sd):
    pages = [p for p, _ in sample]
    values = [old.d(w, sd, 0) for _, w in sample]
    ci = old.page_ci(pages, values)
    opening = fmean(w[0] for _, w in sample)
    others = fmean(fmean(w[1:]) for _, w in sample)
    if not isclose(ci[0]*sd, opening-others, abs_tol=1e-12):
        raise ValueError("raw length contrast failed")
    return ci, len(set(pages)), opening, others


def check_shift(base, trimmed, sd):
    if len(base) != len(trimmed):
        raise ValueError("uniform deletion lost lines")
    for (p, w), (q, v) in zip(base, trimmed, strict=True):
        if (p != q or len(v) != len(w) or any(x-y != 1 for x, y in zip(w, v))
                or not isclose(old.d(w, sd, 0), old.d(v, sd, 0), abs_tol=1e-12)):
            raise ValueError("uniform deletion failed")


def fixture(mutation):
    prior.fixtures(None)
    if mutation == "tables":
        equal(b"abc", b"ab")
    block = [("", [g, "a", "a", "a"]) for g in ("t", "y", "q", "cth", "t", "ch")]
    test = [("p", block, Counter(g for _, words in block for g in words))]
    records = list(annotate(test))
    if [v[0] for _, _, v in records] != ["t", "y", "q", "cth", "t"]:
        raise ValueError("compound opener fixture failed")
    if (len(adjust(records, "ii", mutation)[1]) != 1 or len(adjust(records, "iv", mutation)[1]) != 3
            or [g[0] for r, f, g in records if adjust([(r, f, g)], "iv", mutation)[0]] != ["q", "cth"]):
        raise ValueError("line exclusion failed")
    toy = [(("p", (4, 1, 2, 3), True, False), False, ("t", "y", "q", "t"))]
    base, trimmed = adjust(toy, "i")[0], adjust(toy, "iii", mutation)[0]
    if trimmed != [("p", (3, 0, 2, 2))]:
        raise ValueError("selective deletion failed")
    trimmed = [("p", (3, 0, 1, 2))]
    if mutation == "shift":
        trimmed[0] = ("p", (2, 0, 1, 2))
    check_shift(base, trimmed, 2)
    if summarize(trimmed, 2)[0] != (1., 1., 1.):
        raise ValueError("known D failed")
    no = {v: (False, False) for v in VARIANTS}
    both = (True, True)
    if (decision(no) != "in itself" or decision(dict(no, ii=both, v=both)) != "display lines"
            or decision(dict(no, iv=both)) != "line-start forms"
            or decision(dict(no, iv=(True, mutation == "both"))) != "mixed"):
        raise ValueError("ZL rule failed")


def equal(expected, actual):
    if actual != expected:
        raise ValueError("T667 tables changed")


def reproduce(repo, dl):
    out = StringIO()
    with redirect_stdout(out):
        print("# T667 · Length contrasts with exact shuffle calibration")
        data, scales = prior.screen(repo, dl, None)
        prior.report(data, scales)
    expected = REF.read_bytes()
    equal(expected, out.getvalue().encode())
    decoded = expected.decode().splitlines()
    tagged = {k: list(annotate(blocks)) for k, blocks in lines.voynich(repo, dl)}
    manuscript = {}
    for k, blocks in lines.manuscripts(dl, lines.frozen(dl, "")):
        manuscript[k] = [(record, first, ()) for record, first in interior.annotate(blocks, True)]
    samples = {}
    for key, (main, _, sd) in data.items():
        records = tagged[key] if key in tagged else manuscript[key]
        if [r for r, _, _ in records] != main:
            raise ValueError(f"line attachment failed for {key}")
        original = adjust(records, "i")[0]
        (a, lo, hi), _, _, _ = summarize(original, sd)
        if f"| {key} | First | {len(original)} | {a:+.5f} | {lo:+.5f} | {hi:+.5f} |" not in decoded:
            raise ValueError(f"First comparison changed for {key}")
        samples[key] = records, sd
    if len(samples) != 27 or len(tagged) != 6:
        raise ValueError("reading set changed")
    return samples


def fmt(x):
    return f"{x:+.6f}"


def report(samples):
    print("# T704 · Exploratory comparison of first-word lengths")
    print("\nThe T667 controls and full output reproduced byte for byte. All 27 First samples "
          "matched their published counts, means and page intervals.")
    zl = {v: [] for v in VARIANTS}
    lengths = []
    losses = []
    for reading, label in ((True, "Voynich readings"), (False, "Manuscripts")):
        table(label, "Text Variant Pages Lines Lost Mean Low High")
        for key, (records, sd) in samples.items():
            if ("-" in key) != reading:
                continue
            groups = {v: adjust(records, v) for v in (VARIANTS if reading else ("i", "ii"))}
            stats = {v: summarize(sample, sd) for v, (sample, _) in groups.items()}
            for before in ("i", "ii"):
                base = groups[before][0]
                trimmed = [(p, tuple(x-1 for x in w)) for p, w in base]
                check_shift(base, trimmed, sd)
                if any(abs(x-y) > 1e-12 for x, y in zip(stats[before][0], summarize(trimmed, sd)[0])):
                    raise ValueError("interval changed after uniform deletion")
            for variant, (sample, lost) in groups.items():
                (avg, low, high), pages, opening, others = stats[variant]
                row(key, variant, pages, len(sample), len(lost), fmt(avg), fmt(low), fmt(high))
                original = groups[{"iii": "i", "v": "ii"}.get(variant, variant)][0]
                diff = [tuple(x-y for x, y in zip(u, w, strict=True))
                        for (_, u), (_, w) in zip(original, sample, strict=True)]
                losses.append((key, variant, f"{fmean(x for line in diff for x in line):.6f}",
                               f"{fmean(line[0] for line in diff):.6f}",
                               f"{fmean(fmean(line[1:]) for line in diff):.6f}"))
                lengths.append((key, variant,
                                f"{fmean(lost):.5f}" if lost else "—",
                                f"{opening:.5f}", f"{others:.5f}", fmt(avg*sd), fmt((avg-stats["i"][0][0])*sd)))
                if key.startswith("ZL3b-"):
                    zl[variant].append(low <= 0 <= high)
    table("Direct deletion", "Text Variant Per-word Opener Other-mean")
    for record in losses:
        row(*record)
    table("Length accounting", "Text Variant Lost-opener Opener Others Gap Change")
    for record in lengths:
        row(*record)
    print("\nExploratory ZL label — " + decision(zl) + ".")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mutate", choices=("start", "glyph", "internal", "slot", "shift", "both", "tables"))
    args = parser.parse_args(sys.argv[5:])
    fixture(args.mutate)
    report(reproduce(Path(sys.argv[1]), Path(sys.argv[4])))
