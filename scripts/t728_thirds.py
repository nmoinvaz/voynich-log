"""Compare GC three-way divisions with two-way divisions on fixed lines."""
import argparse
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t722_kinds as old
from t722_kinds import edits, prev, prior, row, table
from t714_glyphs import fmt
import t728_gaps as gap

ROOT = Path(__file__).resolve().parents[1] / "results/t728"
SUBGROUPS = ("thirds", "remaining")
kind = edits.classify


def classify(nz, ng):
    original = kind(nz, ng)
    if original != "complex":
        return original
    return "thirds" if (nz, ng) == (1, 3) else "remaining"


def fixture(mutation):
    old.fixture("")
    gap.fixture(mutation)
    z = prior.map_words(("chab", "cdef", "g", "h", "ij", "k"))
    g = prior.map_words(("ch", "a", "b", "c", "d", "e", "f", "gh", "i", "jk"))
    with patch.object(edits, "classify", classify):
        a, left = edits.restore(z, g, ("thirds" if mutation != "edit" else "remaining",))
        b, right = edits.restore(z, g, ("remaining",))
        if (a != z[:1]+g[3:] or b != g[:3]+z[1:2]+g[7:]
                or left != Counter(thirds=1) or right != Counter(remaining=1)):
            raise ValueError("subgroup restoration failed")


def capture(path, function, *args):
    stream = StringIO()
    with redirect_stdout(stream):
        value = function(*args)
    if (old.ROOT / path).read_bytes() != stream.getvalue().encode():
        raise ValueError(f"previous {path} differs")
    return value


def reference(dl):
    # Record the exact selected keys while running the unmodified line checks.
    ids = {}
    audit = old.audit

    def record(sec, i, keys, *args):
        audit(sec, i, keys, *args)
        if i == 0:
            ids[sec] = keys

    with TemporaryDirectory(dir=ROOT) as folder, patch.object(old, "audit", record):
        data, native = old.load(dl, Path(folder))
    controls = capture("control.md", old.zero, data)
    capture("tables.md", old.report, data, controls, native)

    def inventory():
        print("# T722 · Descriptive inventory")
        old.describe(data, native)
    capture("complex.md", inventory)
    return data, controls, ids


def gate(dl):
    data, controls, ids = reference(dl)
    gc_file = dl / "ivtff/GC2a-n.txt"
    records = {}
    for loc in prev.gc.iv.read(gc_file)[1]:
        if loc["ltype"].startswith("P"):
            key = loc["page"], loc["num"]
            if key in records:
                raise ValueError("duplicate locus")
            records[key] = loc["seps"]
    total = sum(s.count(",") for s in records.values())
    if total != 2242:
        raise ValueError("paragraph inventory differs")
    print("# T728 · Controls")
    print(f"\nT722 control, tables and complex inventory reproduced byte for byte. GC paragraph commas {total}.")
    table("Complex restoration", "Section Lines Thirds Remaining Joint-match")
    interventions = {}
    for sec, (zl, gc, _, split) in data.items():
        together, _ = edits.edit(zl, gc, ("complex",), split[0])
        with patch.object(edits, "classify", classify):
            both, counts = edits.edit(zl, gc, SUBGROUPS, split[0])
            expected = {"A": (10, 9), "B": (65, 3)}[sec]
            n = tuple(sum(c[label] for _, c in counts) for label in SUBGROUPS)
            if n != expected or both != together:
                raise ValueError("joint restoration failed")
            for label in SUBGROUPS:
                changed, group = edits.edit(zl, gc, (label,), split[0])
                if [(p, c[label]) for p, c in group] != [(p, c[label]) for p, c in counts]:
                    raise ValueError("single subgroup inventory differs")
                interventions[sec, label] = changed
        row(sec, len(ids[sec]), *n, "yes")
    return data, controls, ids, records, interventions


def audit(sec, zl, gc, keys, raw, seps):
    z = [line for u in zl for line in u["lines"]]
    g = [line for u in gc for line in u["lines"]]
    totals = {k: Counter() for k in ("thirds", "splits", "all", "third-lines")}
    by_page, words = {}, Counter()
    for key, left, right in zip(keys, z, g, strict=True):
        page = key[0]
        first, second = by_page.setdefault(page, (Counter(), Counter()))
        original = prior.map_words(raw[2][key])
        marks = gap.gaps(original, seps[key])
        splits = {i for i, _, _ in prior.events(raw[0][key], raw[2][key])}
        if prior.edit(original, splits, False) != right:
            raise ValueError("original GC split positions differ")
        events = list(gap.triples(left, right))
        totals["all"].update(marks.values())
        if events:
            totals["third-lines"].update(marks.values())
        second.update(marks[k] for k in splits)
        totals["splits"].update(marks[k] for k in splits)
        glyphs = prior.flatten(left)[0]
        for a, x, y, b in events:
            if any(a < cut < b for cut in splits):
                raise ValueError("overlapping split classes")
            pair = marks[x], marks[y]
            first.update(pair)
            totals["thirds"].update(pair)
            status = gap.it_status(raw[0][key], raw[1][key], (a, x, y, b))
            parts = tuple("".join(glyphs[l:r]) for l, r in ((a, x), (x, y), (y, b)))
            words["".join(parts), "·".join(parts), status] += 1
    n = {"A": 10, "B": 65}[sec]
    if (sum(words.values()) != n or sum(totals["thirds"].values()) != n*2
            or sum(totals["splits"].values()) != {"B": 693, "A": 192}[sec]):
        raise ValueError("inner gap inventory differs")
    return totals, by_page, words


def show_words(words):
    statuses = ("same", "other", "intact", "crossing", "different", "unreadable")
    table("IT on the same occurrences", "Section Events Same Other Intact Crossing Different Unreadable")
    for sec, counts in words.items():
        row(sec, sum(counts.values()), *(sum(n for (_, _, s), n in counts.items() if s == k) for k in statuses))
    table("Word inventory", "Section ZL Total GC Events Same Other Intact Crossing Different Unreadable")
    for sec, counts in words.items():
        freq = Counter()
        divided = Counter()
        for (word, parts, _), n in counts.items():
            freq[word] += n
            divided[word, parts] += n
        for w, d in sorted(divided, key=lambda k: (-freq[k[0]], k[0], -divided[k], k[1])):
            row(sec, w, freq[w], d, divided[w, d], *(counts[w, d, s] for s in statuses))


def report(dl, data, controls, ids, records, interventions):
    sources = prev.prev.REPO / "voynich_20261028/data"
    raw = [prev.read(sources / (name+"-n.txt"))[1] for name in ("ZL3b", "IT2a")]
    raw.append(prev.read(dl / "ivtff/GC2a-n.txt", prev.gc.mapping.tables()["GC"])[1])
    print("# T728 · Three-way divisions")
    audits = {s: audit(s, data[s][0], data[s][1], ids[s], raw, records) for s in "BA"}
    table("Ending contrasts", "Section Restored GC−ZL Low High Change Low High")
    for sec, (_, gc, design, split) in data.items():
        reference = controls[sec][0]
        original = old.sample(gc, design, split)
        old.baseline(sec, reference, original)
        row(sec, "none", *fmt(original-reference), *fmt(original-original))
        for label in SUBGROUPS:
            result = old.sample(interventions[sec, label], design, split)
            row(sec, label, *fmt(result-reference), *fmt(result-original))
        sys.stdout.flush()
    table("GC separators", "Section Sample Commas Periods Excluded-breaks Eligible Share")
    for sec, (totals, _, _) in audits.items():
        for label, counts in totals.items():
            row(sec, label, counts[","], counts["."], counts["-"], counts[","]+counts["."],
                f"{gap.fraction(counts):.6f}")
    table("Uncertainty contrasts", "Section Pages Empty-draws Thirds−splits Low High")
    for sec, (totals, pages, _) in audits.items():
        contrast, empty = gap.interval(pages)
        third = gap.fraction(totals["thirds"])
        if contrast[0] != third-gap.fraction(totals["splits"]):
            raise ValueError("page and pooled gaps differ")
        row(sec, len(pages), empty, *(f"{x:+.6f}" for x in contrast))
        if sec == "B":
            result = gap.decide(contrast, third, gap.fraction(totals["all"]))
    print(f"\nExploratory decision in B — {result}.")
    show_words({sec: counts for sec, (_, _, counts) in audits.items()})


def main(dl, args):
    fixture(args.mutate)
    if args.control:
        gate(dl)
        return
    stream = StringIO()
    with redirect_stdout(stream):
        inputs = gate(dl)
    if stream.getvalue().encode() != (ROOT / "control.md").read_bytes():
        raise ValueError("control output changed")
    report(dl, *inputs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--control", action="store_true")
    parser.add_argument("--mutate", choices=("edit", "it", "page", "comma", "edge"))
    main(Path(sys.argv[4]), parser.parse_args(prev.ARGS))
