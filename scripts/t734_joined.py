"""T646's paired page comparison after joining marked GC divisions."""
import argparse
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from io import StringIO
from itertools import accumulate
from pathlib import Path
from random import Random
import re
import runpy
from statistics import mean
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t728_thirds as thirds
import t711_gaps as chain
from t728_thirds import old, prev, prior, row, table
from t734_rows import joined_file

base = prev.prev
ROOT = Path(__file__).resolve().parents[1] / "results/t734"
ARCHIVE = ROOT.parent / "t646"


def estimate(units, blocks):
    def ratio(sample, seed):
        return base.G.ee(sample, Random(seed))[0]

    values = [ratio(units, s) for s in base.SEEDS]
    jack = [ratio([u for u in units if blocks[u["page"]] != b], 368) for b in range(base.B)]
    return values, jack


def paired(a, b):
    x, y = a
    p, q = b
    d = mean(x)-mean(p)
    se = base.se(d, [j-k for j, k in zip(y, q, strict=True)])
    return d, se, d/se


def decision(gc, diff, se):
    return gc < .062 and abs(diff) <= se


def groups(pieces, cuts):
    words = [p if re.fullmatch("[a-z]+", p) else None for p in pieces]
    seps = ["," if i in cuts else "." for i in range(len(words))]
    return [tuple(g) for g, _ in chain.joined(words, seps) if None not in g]


def spans(zl, gc):
    _, a = prior.flatten(zl)
    _, b = prior.flatten(gc)
    shared = sorted(a & b)
    found = list(thirds.gap.triples(zl, gc))
    for start, end in zip(shared, shared[1:]):
        if not any(start < p < end for p in a):
            inner = sorted(p for p in b if start < p < end)
            if len(inner) == 3:
                found.append((start, *inner, end))
    return found


def chosen(gc, marks, targets):
    positions = list(accumulate(map(len, gc), initial=0))
    if len(gc) != len(marks):
        raise ValueError("separator inventory differs")
    return {i for i, mark in enumerate(marks) if mark == "," and positions[i] in targets}


def fixture(mutation):
    if groups(["s", "h", "y", "?", "r", "ch"], {1, 2, 4} if mutation != "chain" else {1, 4}) != [
            ("s", "h", "y"), ("ch",)]:
        raise ValueError("chain fixture failed")
    triple = prior.map_words(("ch", "a", "r", "d", "a", "i", "n", "o", "l"))
    selected = spans(prior.map_words(("char", "dain", "o", "l")), triple)
    if selected != [(0, 1, 2, 3), (3, 4, 5, 6, 7)]:
        raise ValueError("multiway division fixture failed")
    targets = {p for event in selected for p in event[1:-1]}
    flags = ["", ",", ".", "-", ",", ",", ".", ".", ","]
    if mutation == "mask":
        targets.add(8)
    if chosen(triple, flags, targets) != {1, 4, 5}:
        raise ValueError("selective mask failed")
    p = list(range(20))
    q = [x+(x % 2) for x in p]
    got = paired(([3], p), ([1], q if mutation != "pair" else q[::-1]))
    if got[0] != 2 or abs(got[1]-(19/4)**.5) > 1e-12:
        raise ValueError("paired block calculation failed")
    if (not decision(.061, -.01, .01) or decision(.061 if mutation == "edge" else .062, 0., .01)
            or decision(.05, -.011, .01)):
        raise ValueError("decision boundary failed")


def masks(dl, tmp):
    selected = {}
    audit = old.audit

    def record(sec, i, keys, *args):
        audit(sec, i, keys, *args)
        if i == 0:
            selected[sec] = keys

    with patch.object(old, "audit", record):
        data, _ = old.load(dl, tmp)
    path = dl / "ivtff/GC2a-n.txt"
    seps = {(r["page"], r["num"]): r["seps"] for r in prev.gc.iv.read(path)[1] if r["ltype"].startswith("P")}
    raw_g = prev.read(path, prev.gc.mapping.tables()["GC"])[1]
    raw_z = prev.read(base.REPO / base.W.ZL)[1]
    if sum(v.count(",") for v in seps.values()) != 2242:
        raise ValueError("GC comma inventory differs")
    planned = {}
    for sec, (zl, gc, _, _) in data.items():
        z = [line for u in zl for line in u["lines"]]
        g = [line for u in gc for line in u["lines"]]
        n, counts = Counter(), Counter()
        for key, left, right in zip(selected[sec], z, g, strict=True):
            original = prior.map_words(raw_g[key])
            splits = {cut for cut, _, _ in prior.events(raw_z[key], raw_g[key])}
            if prior.edit(original, splits, False) != right:
                raise ValueError("T713 edits differ")
            n[2] += len(splits)
            mask = chosen(original, seps[key], splits)
            counts[2] += len(mask)
            for event in spans(left, right):
                size = len(event)-1
                n[size] += 1
                add = chosen(original, seps[key], set(event[1:-1]))
                if mask & add:
                    raise ValueError("overlapping joins")
                mask.update(add)
                counts[size] += len(add)
            if mask:
                planned[key] = mask
        if (n[2], counts[2], n[3], counts[3], n[4]) != {
                "A": (192, 143, 10, 16, 1), "B": (693, 515, 65, 115, 2)}[sec]:
            raise ValueError("T728 mask inventory differs")
    return planned


def single369(units):
    # T369 consumes one random stream, including A's controls before B.
    output = StringIO()
    with patch.object(base.Q, "layout_units", lambda repo, layout: units[layout]), redirect_stdout(output):
        runpy.run_path(base.G.__file__, run_name="__main__")
    return output.getvalue()


def single_value(report, sec):
    line = next(line for line in report.splitlines() if line.startswith(f"| Voynich | {sec} |"))
    return line.strip("| ").split(" | ")[-1]


def original(dl, tmp):
    base.mx.setup(sys.argv[1], str(dl))
    if not base.G.PAGE:
        raise ValueError("within-page shuffles required")
    paths = prev.paths(dl, tmp)
    names = ("ZL", "IT2a", "GC2a")
    samples = {n: prev.units(p) for n, p in zip(names, paths)}
    published = (ARCHIVE / "exploratory.md").read_text()
    print("# T734 · Reproduction before joining")
    singles = {}
    for name, folder in (("ZL", "zl"), ("GC2a", "gc")):
        singles[name] = single369(samples[name])
        if singles[name].encode() != (ARCHIVE / folder / "t369.out").read_bytes():
            raise ValueError(f"T369 table differs for {name}")
    table("Original ending link", "Section Reading T369 Mean Min Max SE")
    values, blocks, diffs = {}, {}, {}
    for sec in "AB":
        blocks[sec] = base.blocks(u["page"] for n in names for u in samples[n][sec])
        for name in ("ZL", "GC2a"):
            raw, jack = estimate(samples[name][sec], blocks[sec])
            values[sec, name] = raw, jack
            se = base.se(0, jack)
            head = f"| {sec} | {name} | {mean(raw):.3f} ({min(raw):.3f}-{max(raw):.3f}) | {se:.3f} |"
            if head not in published:
                raise ValueError(f"historical estimates differ for {sec} {name}")
            row(sec, name, single_value(singles[name], sec), *(f"{v:.6f}" for v in (mean(raw), min(raw), max(raw), se)))
            sys.stdout.flush()
        d, s, z = paired(values[sec, "GC2a"], values[sec, "ZL"])
        if f"| {sec} | GC2a - ZL | {d:+.3f} | {s:.3f} | {z:.1f} |" not in published:
            raise ValueError("original paired contrast differs")
        diffs[sec] = d, s, z
    table("Original paired contrasts", "Section GC−ZL SE Distance")
    for sec, diff in diffs.items():
        row(sec, *(f"{v:+.6f}" for v in diff))
    return paths[2], samples["GC2a"], values, blocks


def gate(dl, tmp):
    baseline = original(dl, tmp)
    targets = masks(dl, tmp)
    print("\nOriginal values, T713 divisions and published T728 mark totals reproduced.")
    return *baseline, targets


def parse_gc(path, targets=None, variant="original"):
    language, sections = {}, {}
    lines, counts = [], defaultdict(Counter)
    used = set()
    for raw in path.read_text().splitlines():
        header = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if header:
            language[header[1]] = header[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m or m[1] not in language:
            continue
        sec, key = language[m[1]], (m[1], int(m[2]))
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".")
        start, end = "<%>" in t or m[3] == "@", "<$>" in t
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t))
        pieces = re.split(r"[.,]", t)
        possible = {i for i, sep in enumerate(re.findall(r"[.,]", t), 1) if sep == ","}
        cuts = set()
        if variant == "all":
            cuts = possible
        elif variant == "only" and key in targets:
            used.add(key)
            cuts = targets[key]
            if not cuts <= possible:
                raise ValueError("rendered separator differs")
        words = groups(pieces, cuts)
        stats = counts[sec]
        stats["cuts"] += len(cuts)
        stats["retokenized"] += sum(tuple(prev.glyphs("".join(w))) != w for w in words)
        stats["lines"] += bool(words)
        stats["groups"] += len(words)
        stats["glyphs"] += sum(map(len, words))
        if words:
            lines.append((sec, m[1], words, start, end))
    if variant == "only" and used != targets.keys():
        raise ValueError("unseen marked cut")
    headers = prev.gc.iv.read(path)[0]
    for sec in "AB":
        sections[sec] = base.Q.T.build(lines, sec, headers)
    return sections, counts


def report(tmp, path, samples, values, blocks, targets):
    readings, inventories = {}, {}
    for variant in ("original", "all", "only"):
        readings[variant], inventories[variant] = parse_gc(path, targets, variant)
    if readings["original"] != samples:
        raise ValueError("original GC scoring stream differs")
    serialized = tmp / "joined.txt"
    joined_file(path, serialized)
    actual = prev.units(serialized)
    for sec in "AB":
        parsed = [line for u in readings["all"][sec] for line in u["lines"]]
        expected = [[tuple(prev.glyphs("".join(word))) for word in line] for line in parsed]
        if expected != [line for u in actual[sec] for line in u["lines"]]:
            raise ValueError("serialized GC groups differ")
    print("# T734 · GC ending link after joining comma groups")
    table("T369 samples", "Section Reading Joins Lines Words Glyphs Retokenized")
    for sec in "AB":
        for variant, counts in inventories.items():
            row(sec, variant, *(counts[sec][name] for name in ("cuts", "lines", "groups", "glyphs", "retokenized")))
    singles = {variant: single369(units) for variant, units in readings.items()}
    table("Paired jackknife", "Section Reading T369 Mean SE Difference Paired-SE Distance")
    for sec in "AB":
        reference = values[sec, "ZL"]
        for variant, units in readings.items():
            measured = values[sec, "GC2a"] if variant == "original" else estimate(units[sec], blocks[sec])
            raw, jack = measured
            diff, se, z = paired(measured, reference)
            row(sec, variant, single_value(singles[variant], sec), f"{mean(raw):.6f}", f"{base.se(0, jack):.6f}",
                f"{diff:+.6f}", f"{se:.6f}", f"{z:+.4f}")
            if sec == "A" and variant == "all":
                verdict = decision(mean(raw), diff, se)
            sys.stdout.flush()
    print("\nExploratory rule in A — " + ("spacing explains 7b." if verdict else "spacing does not explain 7b."))



def main(args):
    fixture(args.mutate)
    dl = Path(sys.argv[4])
    with TemporaryDirectory(dir=ROOT) as folder:
        tmp = Path(folder)
        if args.control:
            gate(dl, tmp)
            return
        output = StringIO()
        with redirect_stdout(output):
            bundle = gate(dl, tmp)
        if output.getvalue().encode() != (ROOT / "control.md").read_bytes():
            raise ValueError("control output changed")
        report(tmp, *bundle)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--control", action="store_true")
    parser.add_argument("--mutate", choices=("chain", "mask", "pair", "edge"))
    main(parser.parse_args(prev.ARGS))
