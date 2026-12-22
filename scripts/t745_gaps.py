"""Agreement in uncertain gap rates across fixed glyph-pair classes."""
import argparse
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from random import Random
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t735_lines as old
from t735_lines import row, table, check
import t745_exchange as stats

ROOT = Path(__file__).resolve().parents[1] / "results/t745"
LEFT = ("y", "n", "l", "r", "o", "s", "m/g", "other")
RIGHT = ("o", "ch/sh", "q", "d", "a", "l/r", "gallows", "other")
GALLOW = "k t p f ckh cth cph cfh".split()
LX = {k: i for i, label in enumerate(LEFT[:-1]) for k in label.split("/")}
RX = {k: i for i, label in enumerate(RIGHT[:-1])
      for k in (GALLOW if label == "gallows" else label.split("/"))}
WEIGHT = tuple(2-(i+j)%2 for i in range(8) for j in range(8))


def slots(words, seps):
    valid = list(map(bool, words))
    for i in range(1, len(words)):
        if seps[i] == ",":
            valid[i] &= valid[i-1]
    for i in range(len(words)-1, 0, -1):
        if seps[i] == ",":
            valid[i-1] &= valid[i]
    pairs, flags = [], []
    for i in range(1, len(words)):
        if valid[i-1] and valid[i] and seps[i] in (".", ","):
            left = old.joins.lines.glyphs(words[i-1])[-1]
            right = old.joins.lines.glyphs(words[i])[0]
            pairs.append(8*LX.get(left, 7)+RX.get(right, 7))
            flags.append(seps[i] == ",")
    check(flags == old.gaps(words, seps), "gap eligibility changed")
    return pairs, flags


def load(repo, dl, group, observed):
    headers, data, inventory = old.read(repo, dl)
    published = (ROOT.parent / "t735/tables.md").read_text()
    result = []
    for name, (path, mapping), counts in zip(old.READERS, (
        (repo / "voynich_20261028/data/ZL3b-n.txt", None),
        (dl / "ivtff/GC2a-n.txt", old.joins.lines.gc.mapping.tables()["GC"])), inventory, strict=True):
        check("| " + " | ".join(map(str, counts)) + " |" in published, "T735 inventory")
        _, words = old.joins.lines.read(path, mapping)
        separators = {(r["page"], r["num"]): r["seps"] for r in old.iv.read(path)[1]
                      if r["ltype"].startswith("P")}
        pairs, sizes, marks = [], [], []
        for page, records in data[name].items():
            if not old.subset(headers, page, group):
                continue
            for k, line in records.items():
                ids, flags = slots(words[k], separators[k])
                check(len(ids) == line.n and sum(flags) == line.marked, "line inventory")
                pairs.extend(ids)
                sizes.append(line.n)
                if observed:
                    marks.extend(flags)
        result.append((np.array(pairs, dtype=np.int32), sizes,
                       np.array(marks, dtype=bool) if observed else counts[-2]))
    return result


def plant(design, rng):
    pairs, sizes, total = design
    scale = total/sum(WEIGHT[k] for k in pairs)
    check(0 < scale < .5, "plant probabilities")
    marks = np.fromiter((rng.random() < scale*WEIGHT[k] for k in pairs), bool, count=len(pairs))
    return pairs, sizes, marks


def decision(hits, p):
    if hits < 16:
        return "untestable"
    return "glyph-driven" if p < .05 else "line only"


def fixture(fault):
    stats.fixture(fault)
    words = ("ody", "ckhy", "ch", None, "l", "s", "o", "n", "q")
    seps = ("", ",", ".", ".", ",", ".", "-", ".", ",")
    if fault == "gap":
        words = ("odn", *words[1:])
    check(slots(words, seps) == ([6, 1, 39, 10], [True, False, False, True]), "atomic glyphs or broken chains")
    check(WEIGHT[0] == WEIGHT[9] == 2*WEIGHT[1] == 2*WEIGHT[8] == 2, "checkerboard")
    check(decision(15, 0) == "untestable" and decision(16, .049) == "glyph-driven"
          and decision(16, .05 if fault != "edge" else .049) == "line only", "decision thresholds")


def gate(repo, dl):
    designs = load(repo, dl, "All", False)
    print("# T745 · Planted glyph-pair effects")
    print("\nThe T735 line and gap inventories matched in both readings.")
    table("Expected marking probabilities", "Reader Low High Gaps")
    for name, (pairs, _, total) in zip(old.READERS, designs):
        lo = total/sum(WEIGHT[k] for k in pairs)
        row(name, f"{lo:.6f}", f"{2*lo:.6f}", len(pairs))
    table("Detection trials", "Trial ZL-marks GC-marks Pairs Spearman Null-mean Upper-p Detected")
    rng = Random(1745)
    hits = 0
    for i in range(20):
        trials = [plant(d, rng) for d in designs]
        _, keep, rho, null, p = stats.test(trials)
        hits += int(p < .05)
        row(i+1, *(v.sum() for _, _, v in trials), keep.sum(), f"{rho:+.6f}", f"{null.mean():+.6f}",
            f"{p:.6f}", "yes" if p < .05 else "no")
        sys.stdout.flush()
    outcome = "pass" if hits >= 16 else "untestable"
    print(f"\nGate — {outcome}, {hits}/20 detections.")
    return hits


def labels(pair):
    return LEFT[pair//8], RIGHT[pair%8]


def verify(counts, rho):
    # Independent direct midranks on exact fractions, sharing the counted totals.
    from fractions import Fraction
    from statistics import correlation

    indices = [j for j in range(64) if min(int(n[j]) for _, n in counts) >= 30]
    vectors = []
    for marks, n in counts:
        fractions = [Fraction(int(marks[i]), int(n[i])) for i in indices]
        vectors.append([sum((v < u)+.5*(v == u) for v in fractions) for u in fractions])
    check(abs(correlation(*vectors)-rho) < 1e-12, "direct Spearman differs")


def report(repo, dl, hits):
    print("# T745 · Doubtful rates by adjacent glyph classes")
    table("Rank agreement", "Sample Pairs Spearman Null-mean Null-SD Null-2.5% Null-97.5% At-least Upper-p")
    runs = {}
    for group in ("All", "A", "B"):
        samples = load(repo, dl, group, True)
        counts, keep, rho, null, p = stats.test(samples)
        verify(counts, rho)
        runs[group] = counts, keep
        row(group, keep.sum(), *(f"{v:+.6f}" for v in
            (rho, null.mean(), null.std(), *np.percentile(null, [2.5, 97.5]))),
            np.count_nonzero(null >= rho), f"{p:.6f}")
        if group == "All":
            verdict = decision(hits, p)
    print(f"\nPooled decision — {verdict}.")
    table("Highest and lowest eligible rates", "Sample Reader End Rank Left Right Marked Gaps Rate")
    for group, (counts, keep) in runs.items():
        for reader, (marked, n) in zip(old.READERS, counts):
            for end, direction in (("highest", -1), ("lowest", 1)):
                order = sorted(np.flatnonzero(keep), key=lambda i: (direction*marked[i]/n[i], i))
                for k, i in enumerate(order[:5], 1):
                    row(group, reader, end, k, *labels(i), marked[i], n[i], f"{marked[i]/n[i]:.6f}")
    table("All pairs", "Sample Left Right Kept ZL-marked ZL-gaps ZL-rate GC-marked GC-gaps GC-rate")
    for group, (counts, keep) in runs.items():
        for i in range(stats.PAIRS):
            values = []
            for marked, n in counts:
                values.extend([marked[i], n[i], f"{marked[i]/n[i]:.6f}" if n[i] else "—"])
            row(group, *labels(i), "yes" if keep[i] else "no", *values)


def main(args):
    fixture(args.mutate)
    if args.control:
        gate(args.repo, args.dl)
        return
    with redirect_stdout(StringIO()) as output:
        hits = gate(args.repo, args.dl)
    check((ROOT / "control.md").read_bytes() == output.getvalue().encode(), "gate changed")
    check(hits >= 16, "untestable")
    report(args.repo, args.dl, hits)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("repo", type=Path)
    parser.add_argument("bibles", type=Path)
    parser.add_argument("work", type=Path)
    parser.add_argument("dl", type=Path)
    parser.add_argument("--control", action="store_true")
    parser.add_argument("--mutate", choices=("rank", "line", "tail", "gap", "edge"))
    main(parser.parse_args())
