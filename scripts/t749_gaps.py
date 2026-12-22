"""Doubtful marks for common versus unseen joined spellings on other pages."""
import argparse
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from io import StringIO
from math import log1p
from pathlib import Path
from random import Random
import sys

# A transitive import appends a flag to sys.argv.
ARGS = sys.argv[1:]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t745_gaps as pairs
from t745_gaps import old, check, row, table
import t749_odds as stats

ROOT = Path(__file__).resolve().parents[1] / "results/t749"


def cuts(words, seps):
    labels, flags = pairs.slots(words, seps)
    usable = []
    for glyphs, marks in old.groups.joined(words, seps):
        usable.extend([None not in glyphs]*(len(marks)+1))
    indices = [j for j in range(1, len(words))
               if usable[j-1] and usable[j] and seps[j] in (",", ".")]
    check([seps[j] == "," for j in indices] == flags, "gap locations")
    return [(label, words[j-1], words[j], mark)
            for j, label, mark in zip(indices, labels, flags, strict=True)]


def dictionary(text):
    total, local = Counter(), defaultdict(Counter)
    for (page, _), words in text.items():
        local[page].update(w for w in words if w)
    for counts in local.values():
        total.update(counts)
    return total, local


def exposure(vocab, page, left, right):
    total, local = vocab

    def elsewhere(word):
        return total[word]-local[page][word]

    count = elsewhere(left+right)
    score = log1p(count)
    category = 1 if count >= 5 else 0 if count == 0 else None
    both = min(elsewhere(left), elsewhere(right)) > 0
    return category, score, both


def material(repo, dl, observed=False, sample="All"):
    headers, data, inventory = old.read(repo, dl)
    refs = (ROOT.parent / "t735/tables.md").read_text()
    sources = [(repo / "voynich_20261028/data/ZL3b-n.txt", None),
               (dl / "ivtff/GC2a-n.txt", old.joins.lines.gc.mapping.tables()["GC"])]
    for name, (path, mapping), counts in zip(old.READERS, sources, inventory, strict=True):
        check("| " + " | ".join(map(str, counts)) + " |" in refs, "T735 inventory")
        _, words = old.joins.lines.read(path, mapping)
        vocab = dictionary(words)
        separators = {(r["page"], r["num"]): r["seps"] for r in old.iv.read(path)[1]
                      if r["ltype"].startswith("P")}
        frame, audit = {}, Counter()
        for page, records in data[name].items():
            if sample in ("A", "B") and not old.subset(headers, page, sample):
                continue
            for key, line in records.items():
                gaps = cuts(words[key], separators[key])
                check(len(gaps) == line.n and sum(g[-1] for g in gaps) == line.marked, "T735 line")
                for pair, left, right, mark in gaps:
                    if sample == "Gallows" and pairs.labels(pair) != ("o", "gallows"):
                        continue
                    high, score, both = exposure(vocab, page, left, right)
                    if sample == "Pieces" and not both:
                        continue
                    audit[high] += 1
                    audit["score"] += score
                    if high is None:
                        continue
                    if observed:
                        cell = frame.setdefault((page, pair), [0]*4)
                        cell[2*(1-high)+int(not mark)] += 1
                    else:
                        # Keep margins only. No exposed mark count enters the gate.
                        cell = frame.setdefault((page, pair), [0]*3)
                        cell[0] += 1
                        cell[1] += high
                        cell[2] += mark
        if sample == "All":
            check(audit[0]+audit[1]+audit[None] == counts[-1], "T735 total")
        yield name, frame, audit


def fixture(fault):
    stats.fixture(fault)
    words = ("o", "k", "y", "a", None, "n", "q", "r")
    seps = ("", ",", ",", ".", ",", ".", "-", ".")
    if fault == "chain":
        seps = (*seps[:6], ".", ".")
    check(cuts(words, seps) == [(38, "o", "k", True), (63, "k", "y", True), (61, "q", "r", False)],
          "chain and drawing")
    text = {("p", 1): ("ok", "oy", "aq"), ("p", 2): ("oy", "aq"),
            ("q", 1): ("ok",)*5+("oy",)*4+("o", "k", None)}
    vocab = dictionary(text)
    if fault == "local":
        vocab[1]["p"].clear()
    check(exposure(vocab, "p", "o", "k") == (1, log1p(5), True)
          and exposure(vocab, "p", "o", "y") == (None, log1p(4), False)
          and exposure(vocab, "p", "a", "q") == (0, 0., False), "off-page counts")


def gate(repo, dl):
    print("# T749 · Conditional odds gate")
    print("\nOnly synthetic estimates appear here. Counts describe fixed margins.")
    inputs = list(material(repo, dl))
    table("Support", "Reader Gaps Never Intermediate Common Pages Strata Both-counts Informative Marks")
    for name, frame, audit in inputs:
        both = sum(0 < h < n for n, h, m in frame.values())
        varied = sum(0 < h < n and 0 < m < n for n, h, m in frame.values())
        row(name, audit[0]+audit[None]+audit[1], audit[0], audit[None], audit[1],
            len({p for p, k in frame}), len(frame), both, varied, sum(m for n, h, m in frame.values()))
    table("Planted odds of 1.5", "Reader Trial Common-marks Null-expected MH Low High Empty Detected")
    hits = []
    rng = Random(1749)
    for name, frame, _ in inputs:
        detected = 0
        for trial in range(20):
            synthetic = stats.plant(frame, rng)
            mean = stats.null_counts(synthetic)
            ratio = stats.estimate(synthetic)
            ok = ratio[1] > 1
            detected += int(ok)
            row(name, trial+1, sum(c[0] for c in synthetic.values()), old.fmt(mean),
                *old.show(ratio), "yes" if ok else "no")
        hits.append(detected)
    table("Gate decision", "Reader Detections Required Status")
    for name, count in zip(old.READERS, hits):
        row(name, count, 16, "pass" if count >= 16 else "fail")
    print("\nGate — " + ("passed." if min(hits) >= 16 else "untestable."))
    return hits


def report(repo, dl, hits):
    print("# T749 · Doubtful marks and off-page word counts")
    table("Doubtful marks", "Sample Reader Common-marks Common-gaps Common-rate Never-marks Never-gaps Never-rate MH Low High Empty")
    details = []
    for sample in ("All", "A", "B", "Gallows", "Pieces"):
        ratios = []
        for name, frame, audit in material(repo, dl, True, sample):
            a, b, c, d = map(sum, zip(*frame.values()))
            check((a+b, c+d) == (audit[1], audit[0]), "comparison counts")
            margins = {key: stats.margins(cell) for key, cell in frame.items()}
            both = sum(0 < h < n for n, h, m in margins.values())
            info = {k for k, (n, h, m) in margins.items() if 0 < h < n and 0 < m < n}
            total = audit[0]+audit[1]+audit[None]
            details.append((sample, name, total, audit[None], old.fmt(audit["score"]/total),
                            len({k[0] for k in frame}), len(frame), both, len(info),
                            len({k[0] for k in info}), old.fmt(stats.null_counts(frame))))
            ratio = stats.estimate(frame)
            ratios.append(ratio)
            row(sample, name, *old.shares(frame.values())[:6], *old.show(ratio))
        if sample == "All":
            verdict = stats.call(hits, ratios)
    print(f"\nPooled decision — {verdict}.")
    table("Support", "Sample Reader Gaps Omitted Mean-score Pages Strata Both-counts Informative Info-pages Null-expected")
    for values in details:
        row(*values)
    print("\nGallows is o before gallows. Pieces requires both separate pieces on other pages.")
    print("Omitted counts joined spellings seen one through four times elsewhere.")
    print("Mean-score includes those omitted gaps. Null-expected counts marks among common joins under unit odds.")
    print("Both-counts requires both comparison groups. Informative also requires both mark states.")
    print("Info-pages counts pages with an informative stratum. Empty counts undefined bootstrap ratios.")


def main(args):
    fixture(args.mutate)
    if args.control:
        gate(args.repo, args.dl)
        return
    with redirect_stdout(StringIO()) as output:
        hits = gate(args.repo, args.dl)
    check((ROOT / "control.md").read_bytes() == output.getvalue().encode(), "gate changed")
    check(min(hits) >= 16, "untestable")
    report(args.repo, args.dl, hits)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("repo", type=Path)
    parser.add_argument("bibles", type=Path)
    parser.add_argument("work", type=Path)
    parser.add_argument("dl", type=Path)
    parser.add_argument("--control", action="store_true")
    parser.add_argument("--mutate", choices=("mass", "odds", "page", "edge", "chain", "local"))
    main(parser.parse_args(ARGS))
