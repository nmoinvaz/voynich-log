"""T667's paragraph-final lines with the room each had, and the top-minus-bottom tercile contrast.

argv: REPO BIBLES SCRIPTS DL
"""
from collections import defaultdict
from pathlib import Path
from random import Random
from statistics import fmean, median, pstdev
import re
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t667_length as t667

lines = t667.old.lines
T667 = {"ZL3b-A": .46484, "ZL3b-B": .26525, "IT2a-A": .46909, "IT2a-B": .15595}
INVENTORY = (Path(__file__).resolve().parents[1] / "results/t667/tables.md").read_text().split("## Rerun")[0]


def word_glyphs(units):
    w = "".join(u if re.fullmatch("[a-z]", u) else "" if u == "'" else " ? " for u in units)
    return sum(len(lines.glyphs(part)) if part != "?" else 1 for part in w.split())


def line_count(lengths):
    return sum(lengths) + len(lengths) - 1


def voynich_counts(repo, name, section):
    meta = lines.read(repo / f"voynich_20261028/data/{name}-n.txt")[0]
    loci = lines.gc.iv.read(repo / f"voynich_20261028/data/{name}-n.txt")[1]
    blocks, previous = [], None
    for loc in loci:
        page = loc["page"]
        if meta[page].get("L") != section or not loc["ltype"].startswith("P"):
            continue
        if previous != page or loc["pstart"]:
            blocks.append((page, []))
        blocks[-1][1].append([word_glyphs(t) for t in loc["toks"]])
        previous = None if loc["pend"] else page
    return blocks


def paragraph_ends(block, vocab, manuscript):
    """(start, end, record or None) per paragraph, the record built as t663_lines.collect builds it."""
    flags = [lines.boundary(block, i, vocab) for i in range(len(block))]
    start = 0
    for i, (s, words, *marks) in enumerate(block):
        if i + 1 != len(block) and not flags[i + 1][0]:
            continue
        if flags[i][1]:
            words = words[1:]
        record = None
        if words and words[-1] and not ((marks and marks[-1]) or (not marks and s.endswith(lines.MARKS))):
            sizes = tuple(len(w) if manuscript else len(lines.glyphs(w)) for w in words if w)
            if len(sizes) >= 4:
                record = block_page, sizes, bool(words[0]), words[-1].endswith("m")
        yield start, i, record
        start = i + 1


def text(key, blocks, counts, manuscript):
    global block_page
    main, terminal, _ = lines.collect(blocks, manuscript)
    sd = pstdev(x for r in main for x in r[1])
    rows, found, left, pool = [], [], 0, defaultdict(list)
    for (block_page, block, vocab), physical in zip(blocks, counts, strict=True):
        assert len(block) == len(physical)
        for line in block:
            pool[block_page] += [len(w) if manuscript else len(lines.glyphs(w)) for w in line[1] if w]
        for start, end, record in paragraph_ends(block, vocab, manuscript):
            if record is None:
                continue
            found.append(record)
            if end - start < 2:
                left += 1
                continue
            width = median(line_count(physical[i]) for i in range(start, end))
            sizes = record[1]
            rows.append(dict(page=block_page, sizes=sizes, count=line_count(physical[end]), width=width,
                             d=(sizes[-1] - fmean(sizes[:-1])) / sd))
    assert found == terminal, f"{key}: final lines differ from T667's"
    final = fmean((r[1][-1] - fmean(r[1][:-1])) / sd for r in terminal)
    if key in T667:
        assert abs(final - T667[key]) < 5e-6, (key, final)
    cells = [c.strip() for c in next(x for x in INVENTORY.splitlines() if x.startswith(f"| {key} |")).split("|")]
    assert int(cells[7]) == len(terminal), (key, len(terminal))
    return dict(key=key, sd=sd, rows=rows, final=len(terminal), left=left, pool=pool, all_final_d=final)


def voynich(repo, dl, readings=("ZL3b", "IT2a")):
    for key, blocks in lines.voynich(repo, dl):
        name, section = key.rsplit("-", 1)
        if name not in readings:
            continue
        counted = voynich_counts(repo, name, section)
        assert [(p, len(b)) for p, b, _ in blocks] == [(p, len(b)) for p, b in counted]
        yield text(key, blocks, [b for _, b in counted], False)


def manuscripts(dl):
    for key, blocks in lines.manuscripts(dl, lines.frozen(dl, "")):
        counts = [[[len(w) for w in line[1] if w] for line in block] for _, block, _ in blocks]
        yield text(key, blocks, counts, True)


def room(rows, before=False):
    return np.array([1 - (r["count"] - (r["sizes"][-1] + 1 if before else 0)) / r["width"] for r in rows])


def terciles(values):
    low, high = np.quantile(values, [1 / 3, 2 / 3])
    return values <= low, values >= high


def contrast(d, values):
    bottom, top = terciles(values)
    return d[top].mean() - d[bottom].mean()


def interval(pages, d, values):
    bottom, top = terciles(values)
    ids = {}
    group = [ids.setdefault(p, len(ids)) for p in pages]
    sums = [np.bincount(group, weights=w, minlength=len(ids)).tolist()
            for w in (d * top, top * 1., d * bottom, bottom * 1.)]
    rng, out, empty = Random(716), [], 0
    members = range(len(ids))
    for _ in range(2000):
        take = rng.choices(members, k=len(ids))
        st, nt, sb, nb = (sum(map(column.__getitem__, take)) for column in sums)
        if nt and nb:
            out.append(st / nt - sb / nb)
        else:
            empty += 1
    return (*np.quantile(out, [.025, .975]), empty)


def spearman(x, y):
    def ranks(v):
        _, inverse, counts = np.unique(v, return_inverse=True, return_counts=True)
        return (np.cumsum(counts) - (counts - 1) / 2)[inverse]
    return float(np.corrcoef(ranks(x), ranks(y))[0, 1])


def fixture():
    assert word_glyphs(("c", "h", "o", "l")) == 3
    assert word_glyphs(("d", "?", "y")) == 3 and word_glyphs(("c", "'", "y")) == 2
    assert line_count([3, 1, 2]) == 8
    v = np.arange(9.)
    bottom, top = terciles(v)
    assert bottom.sum() == 3 and top.sum() == 3 and contrast(v, v) == 6
    assert np.allclose(interval(list("aaabbbccc"), v, np.tile([0., 1, 2], 3))[:2], [2, 2])
    assert np.isclose(spearman(v, v ** 3), 1) and np.isclose(spearman(v, -v), -1)
    rows = [dict(count=20, width=40, sizes=(3, 3, 3, 8))]
    assert room(rows)[0] == .5 and room(rows, True)[0] == .725
