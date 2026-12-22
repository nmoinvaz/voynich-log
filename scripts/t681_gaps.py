"""Compare native word boundaries on lines with identical readable glyphs."""
import argparse
from collections import Counter
from math import prod
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t663_lines as lines
from t659_final import gc, glyphs, read

ROOT = Path(__file__).resolve().parents[1] / "results/t681"
NAMES = ("ZL3b", "GC2a", "IT2a")


def stream(path, table):
    meta, tokens = read(path, table)
    _, loci = gc.iv.read(path)
    seps = {(loc["page"], loc["num"]): tuple(loc["seps"])
            for loc in loci if loc["ltype"].startswith("P")}
    return {k: (words, seps[k], meta[k[0]].get("L")) for k, words in tokens.items()}


def eligible(zl, section, blocks, mutation):
    keys = iter(k for k, (_, _, s) in zl.items() if s == section)
    kept, rows = [], []
    for page, block, vocab in blocks:
        flags = [lines.boundary(block, i, vocab) for i in range(len(block))]
        for i, (_, words) in enumerate(block):
            key = next(keys)
            if key[0] != page or zl[key][0] != words:
                raise ValueError("line order changed")
            if flags[i][1]:
                words = words[1:]
            if not words or not words[-1] or i+1 == len(block):
                continue
            after = block[i+1][1]
            if flags[i+1][1] or not after or not after[0]:
                continue
            sizes = tuple(len(glyphs(w)) for w in words if w)
            if len(sizes) >= 4:
                rows.append((page, sizes, bool(words[0]), words[-1].endswith("m")))
                kept.append(key)
    if mutation == "lines":
        rows.pop()
    if (next(keys, None) or rows != lines.collect(blocks, False)[0]
            or len(rows) != {"A": 829, "B": 1432}[section]):
        raise ValueError("T667 eligibility failed")
    return kept


def sequence(line):
    words = line[0]
    if not words or not all(words):
        return None
    return tuple(g for w in words for g in glyphs(w))


def inventory(repo, dl, mutation):
    data = repo / "voynich_20261028/data"
    blocks = lines.voynich(repo, dl)
    groups = dict([next(blocks), next(blocks)])
    table = gc.mapping.tables()["GC"]
    gc.fixture(table)
    zl = stream(data / "ZL3b-n.txt", None)
    others = [stream(dl / "ivtff/GC2a-n.txt", table), stream(data / "IT2a-n.txt", None)]
    matched = {name: [] for name in NAMES[1:]}
    report = ["## Frozen line inventory", "",
              "| ZL section | T667 lines | Other | Paired | Fully readable | Same glyphs |",
              "|---|---:|---|---:|---:|---:|"]
    for section in "AB":
        keys = eligible(zl, section, groups["ZL3b-" + section], mutation)
        for name, other in zip(NAMES[1:], others):
            paired = [k for k in keys if k in other]
            readable = [k for k in paired if sequence(zl[k]) and sequence(other[k])]
            same = [k for k in readable if sequence(zl[k]) == sequence(other[k])]
            matched[name].extend((zl[k], other[k]) for k in same)
            report.append(f"| {section} | {len(keys)} | {name} | {len(paired)} | "
                          f"{len(readable)} | {len(same)} |")
    return "\n".join(report), matched


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--inventory", action="store_true")
    parser.add_argument("--mutate")
    args = parser.parse_args(sys.argv[5:])
    inv, pairs = inventory(Path(sys.argv[1]), Path(sys.argv[4]), args.mutate)
    if args.inventory:
        print(inv)
