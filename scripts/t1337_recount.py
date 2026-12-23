#!/usr/bin/env python3
"""Recount of T357: line-to-line tests with a null free of self-matches."""
import csv
import math
import random
import re
import sys
from collections import Counter, defaultdict
from operator import eq
from pathlib import Path

DATA = Path.home() / "Source/voynich-log/dl/ivtff"
PERMS = 1000
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|@\d+;|.")
LOCUS = re.compile(r"^<(f\w+)\.(\w+),(.)(\w\w)[^>]*>\s+(.*)$")


def parse(name):
    """Paragraph lines: dicts with page, paragraph id, index on page, words."""
    lines, page, para, index = [], None, 0, 0
    for raw in (DATA / name).read_text(encoding="latin-1").splitlines():
        m = LOCUS.match(raw)
        if not m or not m[4].startswith("P"):
            continue
        folio, text = m[1], m[5]
        if folio != page:
            page, index = folio, 0
            para += 1
        elif "<%>" in text:
            para += 1
        ended = "<$>" in text
        text = re.sub(r"<->|<~>", "|", text)
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        text = re.sub(r"[{}\s]", "", text)
        words, column, gap, ngap = [], 0, False, 0
        for piece in re.split(r"([.,|])", text):
            if piece in (".", ",", "|"):
                gap = gap or piece == "|"
                continue
            if not piece:
                continue
            glyphs = GLYPH.findall(piece)
            if words:
                column += 1
            words.append({"text": piece, "first": None if glyphs[0] == "?" else glyphs[0],
                          "whole": None if "?" in piece else piece,
                          "center": column + len(glyphs) / 2, "gap": gap})
            column += len(glyphs)
            gap = False
        if words:
            lines.append({"page": page, "para": para, "index": index,
                          "words": words, "width": column})
            index += 1
        if ended:
            para += 1
    return lines


def nearest(line, x):
    words = line["words"]
    return min(range(len(words)), key=lambda i: (abs(words[i]["center"] - x), i))


def fifth(line, word):
    return min(4, int(5 * word["center"] / line["width"]))


def pairs(lines, kind, seed=0):
    """Yield (page, class, fifth, lower word, upper word)."""
    pick = random.Random(seed)
    pages = defaultdict(list)
    for line in lines:
        pages[line["page"]].append(line)
    for n, low in enumerate(lines):
        step = 2 if kind == "two" else 1
        up = None
        if n >= step and lines[n - step]["para"] == low["para"]:
            up = lines[n - step]
        cls = low["index"] % 2 if kind != "two" else (low["index"] // 2) % 2
        if kind == "other":
            choices = [l for l in pages[low["page"]]
                       if abs(l["index"] - low["index"]) > 1 and (l["index"] - low["index"]) % 2]
            up = pick.choice(choices) if choices else None
        if up is None:
            continue
        lw, uw = low["words"], up["words"]
        if kind == "open":
            found = [(lw[0], uw[0])]
        elif kind == "gap":
            found = list(zip([w for w in lw if w["gap"]], [w for w in uw if w["gap"]]))
        elif kind == "index":
            found = list(zip(lw, uw))
        elif kind == "half":
            found = [(w, uw[nearest(up, (w["center"] + up["width"] / 2) % up["width"])]) for w in lw]
        else:
            d = kind if isinstance(kind, int) else 0
            found = []
            for w in lw:
                j = nearest(up, w["center"]) + d
                if 0 <= j < len(uw):
                    found.append((w, uw[j]))
        for a, b in found:
            yield low["page"], cls, fifth(low, a), a, b


def cells_of(found, field, by_fifth):
    cells = defaultdict(lambda: ([], []))
    for page, cls, part, low, up in found:
        a, b = low[field], up[field]
        if field == "first" and (a is None or b is None):
            continue
        a = a if a is not None else ("?low", len(cells))
        key = (page, part, cls) if by_fifth else (page, cls)
        cells[key][0].append(a)
        cells[key][1].append(b)
    return list(cells.values())


def mean_sd(values):
    mean = sum(values) / len(values)
    return mean, math.sqrt(sum((v - mean) ** 2 for v in values) / (len(values) - 1))


def test(found, field="first", by_fifth=False, mi=False, seed=0):
    rnd = random.Random(seed).random
    cells = cells_of(found, field, by_fifth)
    n = sum(len(a) for a, _ in cells)
    table = [0.0] + [c * math.log(c) for c in range(1, n + 1)]
    upper = [b for _, b in cells]
    flat_up = [v for b in upper for v in b]

    def information(flat_low):
        # marginals do not change under the permutation
        return sum(map(table.__getitem__, Counter(zip(flat_up, flat_low)).values())) / n

    observed = sum(sum(map(eq, a, b)) for a, b in cells)
    lows = [list(a) for a, _ in cells]
    sums, infos = [], []
    for _ in range(PERMS):
        for low in lows:
            low.sort(key=lambda _: rnd())
        sums.append(sum(sum(map(eq, a, b)) for a, b in zip(lows, upper)))
        if mi:
            infos.append(information([v for a in lows for v in a]))
    mean, sd = mean_sd(sums)
    out = {"n": n, "O": observed, "E": mean, "sd": sd,
           "OE": observed / mean, "z": (observed - mean) / sd}
    if mi:
        m, s = mean_sd(infos)
        out["MIz"] = (information([v for a, _ in cells for v in a]) - m) / s
    return out


def halves(lines, seed):
    names = sorted({l["page"] for l in lines}, key=lambda p: list(l["page"] for l in lines).index(p))
    random.Random(seed).shuffle(names)
    first = set(names[: len(names) // 2])
    return first, set(names) - first


# name, pair kind, field, stratum by fifth, MI, half seed
ROWS = [
    ("open", "open", "first", False, True, 348),
    ("gap", "gap", "first", False, True, 348),
    ("above", 0, "first", False, False, 355),
    ("index", "index", "first", False, False, 355),
    ("half", "half", "first", False, False, 355),
    *[(f"d{d:+d}", d, "first", True, False, 355) for d in (-2, -1, 0, 1, 2)],
    ("whole", 0, "whole", False, False, 356),
    ("whole_right", 1, "whole", False, False, 356),
    ("whole_two", "two", "whole", False, False, 356),
    ("whole_other", "other", "whole", False, False, 356),
]


def main(out):
    with open(out, "w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["source", "row", "part", "n", "O", "E", "sd", "OE", "z", "MIz"])
        for source in ("ZL3b-n", "IT2a-n"):
            lines = parse(source + ".txt")
            for name, kind, field, by_fifth, mi, seed in ROWS:
                found = list(pairs(lines, kind, seed))
                parts = [("all", found)] + [
                    (f"half{k + 1}", [p for p in found if p[0] in half])
                    for k, half in enumerate(halves(lines, seed))]
                for part, subset in parts:
                    r = test(subset, field, by_fifth, mi and part == "all", seed)
                    writer.writerow([source, name, part, r["n"], r["O"],
                                     f"{r['E']:.4f}", f"{r['sd']:.4f}", f"{r['OE']:.4f}",
                                     f"{r['z']:.4f}", f"{r['MIz']:.4f}" if "MIz" in r else ""])
                    f.flush()


if __name__ == "__main__":
    main(sys.argv[1])
