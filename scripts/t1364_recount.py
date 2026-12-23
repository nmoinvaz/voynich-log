#!/usr/bin/env python3
"""Line-final m in Currier B, paragraph-final vs other lines, by word count and fill."""
import os
import re
import statistics
import sys

DATA = os.path.expanduser("~/Source/voynich-log/dl/ivtff/ZL3b-n.txt")
PAGE = re.compile(r"^<(f\w+)>\s+<!(.*)>")
LOCUS = re.compile(r"^<(f\w+)\.(\w+),(.)(\w+)[^>]*>\s*(.*)$")


def logical_lines(path):
    out = []
    for raw in open(path, encoding="utf-8", errors="replace"):
        raw = raw.rstrip("\r\n")
        if raw.startswith("#"):
            continue
        if out and out[-1].endswith("/") and raw.startswith("/"):
            out[-1] = out[-1][:-1] + raw[1:]
        else:
            out.append(raw)
    return out


def words_of(text):
    text = re.sub(r"<!.*?>", "", text)
    text = re.sub(r"<->|<~>", ".", text)
    text = re.sub(r"<.*?>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = text.replace("{", "").replace("}", "").replace("'", "")
    text = re.sub(r"@\d+;", "*", text)
    return [w for w in re.split(r"[.,\s]+", text) if w]


def b_lines(path):
    lang = {}
    out = []
    for line in logical_lines(path):
        m = PAGE.match(line)
        if m:
            found = re.search(r"\$L=(\w)", m.group(2))
            lang[m.group(1)] = found.group(1) if found else None
            continue
        m = LOCUS.match(line)
        if m and lang.get(m.group(1)) == "B" and m.group(4).startswith("P"):
            words = words_of(m.group(5))
            if words:
                out.append((m.group(1), "<$>" in m.group(5), words))
    return out


def table(lines, band_of, bands):
    for band in bands:
        cells = []
        for final in (True, False):
            group = [l for l in lines if l[1] == final and band_of(l) == band]
            hits = sum(l[2][-1].endswith("m") for l in group)
            cells.append((len(group), hits, hits / len(group)))
        (nf, hf, sf), (no, ho, so) = cells
        yield band, nf, hf, sf, no, ho, so, sf / so


def main():
    lines = b_lines(DATA)
    glyphs = lambda l: sum(map(len, l[2]))
    pages = {}
    for l in lines:
        pages.setdefault(l[0], []).append(glyphs(l))
    median = {p: statistics.median(v) for p, v in pages.items()}

    def by_words(l):
        n = len(l[2])
        return "<=6" if n <= 6 else "7-9" if n <= 9 else "10+"

    def by_fill(l):
        f = glyphs(l) / median[l[0]]
        return "<0.8" if f < 0.8 else "0.8-1.0" if f <= 1.0 else ">1.0"

    print(f"lines {len(lines)} final {sum(l[1] for l in lines)} pages {len(pages)}")
    for task, band_of, bands in (("T131", by_words, ("<=6", "7-9", "10+")),
                                 ("T136", by_fill, ("<0.8", "0.8-1.0", ">1.0"))):
        counted = []
        for band, nf, hf, sf, no, ho, so, ratio in table(lines, band_of, bands):
            print(f"{task} {band} final {nf} m {hf} share {100 * sf:.1f} "
                  f"other {no} m {ho} share {100 * so:.1f} ratio {ratio:.2f}")
            if nf >= 30 and no >= 30:
                counted.append(0.75 <= ratio <= 1.33)
        call = "undecided" if not counted else "explains" if all(counted) else "refuted"
        print(f"{task} call {call}")


if __name__ == "__main__":
    sys.exit(main())
